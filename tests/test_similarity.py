"""
test_similarity.py  (owner: Alexander)

Unit tests for serverlink/similarity.py against the hand-checked SMALL dataset
(Section 8 of the team instructions).

graph_builder.py and connector.py are owned by teammates and may not be merged
yet, so this file builds its own small graph and uses the hand-checked shared
counts. That way these tests run without waiting on anyone else.
"""

import networkx as nx
import pytest

from serverlink.similarity import compare_rankings, jaccard_scores

# Same data as the SMALL fixture in Section 5: server -> set of members.
SMALL = {
    "CECS427": {"alice", "bob", "carol", "dave", "grace"},
    "CECS491": {"alice", "bob", "carol", "grace"},
    "MATH380": {"alice", "bob", "eve", "henry"},
    "GAMING": {"carol", "dave", "eve", "frank"},
    "CLUB_ACM": {"grace"},
    "CLUB_CHESS": {"grace"},
    "CLUB_ESPORTS": {"grace"},
    "CLUB_ROBOTICS": {"ivan"},
}

# alice's shared-server counts, verified by hand in Section 8.
ALICE_COUNTS = {"bob": 3, "carol": 2, "grace": 2, "dave": 1, "eve": 1, "henry": 1}


def build_test_graph(servers):
    """Build the bipartite graph the same way graph_builder does:
    users are "u:<name>" (bipartite=0), servers are "s:<name>" (bipartite=1)."""
    G = nx.Graph()
    for server, members in servers.items():
        G.add_node("s:" + server, bipartite=1, kind="server", label=server)
        for user in members:
            G.add_node("u:" + user, bipartite=0, kind="user", label=user)
            G.add_edge("u:" + user, "s:" + server)
    return G


@pytest.fixture
def G():
    """A fresh SMALL graph for each test."""
    return build_test_graph(SMALL)

# ---------- jaccard_scores ----------

def test_alice_jaccard_values(G):
    """Every Jaccard score for alice matches the hand-checked table."""
    scores = jaccard_scores(G, "alice")
    assert scores["bob"] == pytest.approx(1.0)     # 3 / 3
    assert scores["carol"] == pytest.approx(0.5)   # 2 / 4
    assert scores["grace"] == pytest.approx(1 / 3)  # 2 / 6
    assert scores["henry"] == pytest.approx(1 / 3)  # 1 / 3
    assert scores["dave"] == pytest.approx(0.25)   # 1 / 4
    assert scores["eve"] == pytest.approx(0.25)    # 1 / 4


def test_only_overlapping_users_listed(G):
    """alice herself, frank, and ivan share no servers with alice -> not listed."""
    scores = jaccard_scores(G, "alice")
    assert set(scores) == set(ALICE_COUNTS)
    assert "alice" not in scores
    assert "frank" not in scores
    assert "ivan" not in scores


def test_user_with_no_overlap_gets_empty_dict(G):
    """ivan is alone in CLUB_ROBOTICS, so nobody overlaps with him."""
    assert jaccard_scores(G, "ivan") == {}


def test_unknown_user_raises_keyerror(G):
    with pytest.raises(KeyError):
        jaccard_scores(G, "zoe")


def test_scores_between_zero_and_one(G):
    """Jaccard is always in (0, 1] for users who share at least one server."""
    for user in ["alice", "bob", "carol", "grace", "eve"]:
        for score in jaccard_scores(G, user).values():
            assert 0 < score <= 1


def test_jaccard_is_symmetric(G):
    """Jaccard(A, B) == Jaccard(B, A)."""
    assert jaccard_scores(G, "alice")["grace"] == pytest.approx(
        jaccard_scores(G, "grace")["alice"]
    )


def test_normalization_grace_vs_henry(G):
    """Why normalization matters: grace shares MORE servers with alice than
    henry does (2 vs 1), but grace is also in 3 unrelated clubs. Jaccard
    divides by the union, so the two end up with the same score."""
    scores = jaccard_scores(G, "alice")
    assert ALICE_COUNTS["grace"] > ALICE_COUNTS["henry"]       # raw count: grace wins
    assert scores["grace"] == pytest.approx(scores["henry"])  # Jaccard: tied at 1/3

# ---------- compare_rankings ----------

def test_compare_rankings_matches_section5_table(G):
    """Full table for alice from Section 5: order, ranks, and changes."""
    rows = compare_rankings(ALICE_COUNTS, jaccard_scores(G, "alice"))
    assert [r["user"] for r in rows] == ["bob", "carol", "grace", "dave", "eve", "henry"]
    assert [r["rank_shared"] for r in rows] == [1, 2, 3, 4, 5, 6]
    assert [r["rank_jaccard"] for r in rows] == [1, 2, 3, 5, 6, 4]
    assert [r["rank_change"] for r in rows] == [0, 0, 0, -1, -1, 2]


def test_jaccard_reranks_henry_up_dave_down(G):
    """Scenario 2: henry moves up 2, dave and eve each move down 1."""
    rows = {r["user"]: r for r in compare_rankings(ALICE_COUNTS, jaccard_scores(G, "alice"))}
    assert rows["henry"]["rank_change"] == 2
    assert rows["dave"]["rank_change"] == -1
    assert rows["eve"]["rank_change"] == -1


def test_compare_rankings_row_keys(G):
    """Each row has exactly the keys the CLI and visualize.py expect."""
    rows = compare_rankings(ALICE_COUNTS, jaccard_scores(G, "alice"))
    expected = {"user", "shared", "jaccard", "rank_shared", "rank_jaccard", "rank_change"}
    for row in rows:
        assert set(row) == expected


def test_compare_rankings_top_k(G):
    """top_k cuts the list but keeps the real rank numbers."""
    rows = compare_rankings(ALICE_COUNTS, jaccard_scores(G, "alice"), top_k=2)
    assert [r["user"] for r in rows] == ["bob", "carol"]


def test_compare_rankings_bad_top_k(G):
    with pytest.raises(ValueError):
        compare_rankings(ALICE_COUNTS, jaccard_scores(G, "alice"), top_k=0)


def test_compare_rankings_empty():
    """A user with no overlaps produces an empty table, not an error."""
    assert compare_rankings({}, {}) == []
