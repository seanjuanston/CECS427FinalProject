"""Tests for serverlink/connector.py (owner: Jesse)."""

from __future__ import annotations

from pathlib import Path

import pytest

from serverlink.connector import rank_users, shared_server_counts
from serverlink.data_loader import load_memberships
from serverlink.graph_builder import build_bipartite_graph, project_users

ALICE_COUNTS = {"bob": 3, "carol": 2, "grace": 2, "dave": 1, "eve": 1, "henry": 1}


@pytest.fixture
def G(small_servers):
    return build_bipartite_graph(small_servers)


def test_alice_counts(G):
    assert shared_server_counts(G, "alice") == ALICE_COUNTS


def test_alice_ranking_and_ties(G):
    assert rank_users(shared_server_counts(G, "alice")) == [
        ("bob", 3), ("carol", 2), ("grace", 2),
        ("dave", 1), ("eve", 1), ("henry", 1),
    ]


def test_carol_before_grace(G):
    names = [name for name, _ in rank_users(shared_server_counts(G, "alice"))]
    assert names.index("carol") < names.index("grace")


def test_excludes_self_and_nonoverlapping_users(G):
    counts = shared_server_counts(G, "alice")
    assert not {"alice", "frank", "ivan"}.intersection(counts)


def test_isolated_user(G):
    assert shared_server_counts(G, "ivan") == {}


def test_unknown_user(G):
    with pytest.raises(KeyError):
        shared_server_counts(G, "zoe")


def test_server_name_is_not_a_user(G):
    with pytest.raises(KeyError):
        shared_server_counts(G, "CECS427")


@pytest.mark.parametrize("top_k, expected", [
    (None, [("bob", 3), ("carol", 2), ("grace", 2)]),
    (2, [("bob", 3), ("carol", 2)]),
    (10, [("bob", 3), ("carol", 2), ("grace", 2)]),
])
def test_top_k(top_k, expected):
    assert rank_users({"grace": 2, "bob": 3, "carol": 2}, top_k) == expected


@pytest.mark.parametrize("bad", [0, -1])
def test_top_k_below_one_raises(bad):
    with pytest.raises(ValueError):
        rank_users({"bob": 3}, bad)


def test_empty_ranking():
    assert rank_users({}) == []


def test_input_not_modified(G):
    counts = shared_server_counts(G, "alice")
    before = dict(counts)
    rank_users(counts, 2)
    assert counts == before


def test_two_servers_with_identical_members_count_separately():
    G = build_bipartite_graph({"A": {"alice", "bob"}, "B": {"alice", "bob"}})
    assert shared_server_counts(G, "alice") == {"bob": 2}


def test_counts_match_graph_projection_for_every_user(G):
    projected = project_users(G)
    for user in projected:
        expected = {other: edge["weight"] for other, edge in projected[user].items()}
        assert shared_server_counts(G, user) == expected


def test_duplicate_csv_rows_do_not_inflate_counts(tmp_path):
    csv = tmp_path / "members.csv"
    csv.write_text("user,server\nalice,A\nbob,A\nbob,A\nalice,B\nbob,B\n")
    G = build_bipartite_graph(load_memberships(str(csv)))
    assert shared_server_counts(G, "alice") == {"bob": 2}


def test_project_csv_user1():
    csv = Path(__file__).resolve().parents[1] / "data" / "user_server_info.csv"
    G = build_bipartite_graph(load_memberships(str(csv)))
    assert rank_users(shared_server_counts(G, "User1"), 5) == [
        ("User12", 2), ("User6", 2), ("User11", 1), ("User14", 1), ("User15", 1),
    ]


def test_case_sensitive_names():
    G = build_bipartite_graph({"A": {"alice", "Bob", "bob"}})
    assert rank_users(shared_server_counts(G, "alice")) == [("Bob", 1), ("bob", 1)]
    with pytest.raises(KeyError):
        shared_server_counts(G, "Alice")