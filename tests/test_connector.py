from pathlib import Path

import pytest

from serverlink.connector import rank_users, shared_server_counts
from serverlink.data_loader import data_loader
from serverlink.graph_builder import build_bipartite_graph, project_users


@pytest.fixture
def small():
    # Same network used by the existing graph and community tests.
    return {
        "CECS427": {"alice", "bob", "carol", "dave", "grace"},
        "CECS491": {"alice", "bob", "carol", "grace"},
        "MATH380": {"alice", "bob", "eve", "henry"},
        "GAMING": {"carol", "dave", "eve", "frank"},
        "CLUB_ACM": {"grace"},
        "CLUB_CHESS": {"grace"},
        "CLUB_ESPORTS": {"grace"},
        "CLUB_ROBOTICS": {"ivan"},
    }


def test_alice_counts(small):
    assert shared_server_counts(small, "alice") == {
        "bob": 3, "carol": 2, "grace": 2,
        "dave": 1, "eve": 1, "henry": 1,
    }


def test_alice_ranking_and_ties(small):
    assert rank_users(shared_server_counts(small, "alice")) == [
        ("bob", 3), ("carol", 2), ("grace", 2),
        ("dave", 1), ("eve", 1), ("henry", 1),
    ]


def test_excludes_self_and_nonoverlapping_users(small):
    counts = shared_server_counts(small, "alice")
    assert not {"alice", "frank", "ivan"}.intersection(counts)


def test_isolated_user(small):
    assert shared_server_counts(small, "ivan") == {}


def test_unknown_user(small):
    with pytest.raises(KeyError, match="zoe"):
        shared_server_counts(small, "zoe")


def test_empty_input():
    with pytest.raises(KeyError):
        shared_server_counts({}, "alice")


def test_empty_server():
    assert shared_server_counts({"EMPTY": set(), "A": {"alice"}}, "alice") == {}


@pytest.mark.parametrize("top_k, expected", [
    (None, [("bob", 3), ("carol", 2), ("grace", 2)]),
    (2, [("bob", 3), ("carol", 2)]),
    (0, []),
    (10, [("bob", 3), ("carol", 2), ("grace", 2)]),
])
def test_top_k(top_k, expected):
    assert rank_users({"grace": 2, "bob": 3, "carol": 2}, top_k) == expected


def test_negative_top_k():
    with pytest.raises(ValueError):
        rank_users({"bob": 3}, -1)


def test_empty_ranking():
    assert rank_users({}) == []


def test_inputs_not_modified(small):
    original = {server: members.copy() for server, members in small.items()}
    counts = shared_server_counts(small, "alice")
    original_counts = counts.copy()
    rank_users(counts, 2)
    assert small == original
    assert counts == original_counts


def test_two_servers_with_identical_members_count_separately():
    servers = {"A": {"alice", "bob"}, "B": {"alice", "bob"}}
    assert shared_server_counts(servers, "alice") == {"bob": 2}


def test_filtered_servers_give_same_counts(small):
    filtered = {server: members for server, members in small.items() if "alice" in members}
    assert shared_server_counts(filtered, "alice") == shared_server_counts(small, "alice")


def test_counts_match_graph_projection_for_every_user(small):
    projected = project_users(build_bipartite_graph(small))
    for user in projected:
        expected = {other: edge["weight"] for other, edge in projected[user].items()}
        assert shared_server_counts(small, user) == expected


def test_duplicate_csv_rows_do_not_inflate_counts(tmp_path):
    csv = tmp_path / "members.csv"
    csv.write_text("user,server\nalice,A\nbob,A\nbob,A\nalice,B\nbob,B\n")
    assert shared_server_counts(data_loader(str(csv)), "alice") == {"bob": 2}


def test_project_csv_user1():
    csv = Path(__file__).resolve().parents[1] / "data" / "user_server_info.csv"
    counts = shared_server_counts(data_loader(str(csv)), "User1")
    assert rank_users(counts, 5) == [
        ("User12", 2), ("User6", 2), ("User11", 1),
        ("User14", 1), ("User15", 1),
    ]


def test_case_sensitive_names():
    servers = {"A": {"alice", "Bob", "bob"}}
    assert rank_users(shared_server_counts(servers, "alice")) == [("Bob", 1), ("bob", 1)]
    with pytest.raises(KeyError):
        shared_server_counts(servers, "Alice")
