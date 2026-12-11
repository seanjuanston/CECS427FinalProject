"""End-to-end pipeline tests across every module (owner: Jesse).

load_memberships -> build_bipartite_graph -> shared_server_counts ->
jaccard_scores -> compare_rankings, plus communities, checked against the
hand-verified Section 5 / Section 8 results.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from serverlink.communities import community_of, detect_communities
from serverlink.connector import shared_server_counts
from serverlink.data_loader import load_memberships
from serverlink.graph_builder import build_bipartite_graph, graph_summary, project_users
from serverlink.server_finder import filter_servers
from serverlink.similarity import compare_rankings, jaccard_scores

DATA = Path(__file__).resolve().parents[1] / "data"

# Section 5 table: (user, shared, jaccard, jaccard rank, change), in shared-rank order.
SECTION_5 = [
    ("bob", 3, 1.0, 1, 0),
    ("carol", 2, 0.5, 2, 0),
    ("grace", 2, 1 / 3, 3, 0),
    ("dave", 1, 0.25, 5, -1),
    ("eve", 1, 0.25, 6, -1),
    ("henry", 1, 1 / 3, 4, 2),
]


def pipeline(csv_name: str, user: str):
    """Run the full pipeline and return (servers, graph, comparison rows)."""
    servers = load_memberships(str(DATA / csv_name))
    G = build_bipartite_graph(servers)
    rows = compare_rankings(shared_server_counts(G, user), jaccard_scores(G, user))
    return servers, G, rows


def check_section_5(rows):
    assert len(rows) == len(SECTION_5)
    for rank, (row, (user, shared, jac, jrank, change)) in enumerate(zip(rows, SECTION_5), 1):
        assert row["user"] == user
        assert row["shared"] == shared
        assert row["jaccard"] == pytest.approx(jac)
        assert row["rank_shared"] == rank
        assert row["rank_jaccard"] == jrank
        assert row["rank_change"] == change


def test_small_csv_matches_section_5_table():
    servers, G, rows = pipeline("sample_small.csv", "alice")
    assert filter_servers(servers, "alice") == ["CECS427", "CECS491", "MATH380"]
    check_section_5(rows)


def test_small_csv_summary_matches_section_8():
    _, G, _ = pipeline("sample_small.csv", "alice")
    summary = graph_summary(G)
    assert (summary["num_users"], summary["num_servers"], summary["num_edges"]) == (9, 8, 21)
    assert summary["density"] == pytest.approx(0.154, abs=1e-3)
    assert summary["is_bipartite"] is True
    assert G.number_of_nodes() == 17
    assert project_users(G).number_of_edges() == 20


def test_small_csv_communities():
    _, G, _ = pipeline("sample_small.csv", "alice")
    communities = detect_communities(project_users(G))
    assert communities == [{"alice", "bob", "carol", "grace"},
                           {"dave", "eve", "frank", "henry"},
                           {"ivan"}]
    assert community_of(communities, "alice") == {"alice", "bob", "carol", "grace"}


def test_malformed_csv_gives_same_result_as_small():
    small, _, small_rows = pipeline("sample_small.csv", "alice")
    messy, _, messy_rows = pipeline("sample_malformed.csv", "alice")
    assert messy == small
    assert messy_rows == small_rows


def test_medium_csv_gives_valid_results():
    _, G, rows = pipeline("sample_medium.csv", "user001")
    assert rows
    assert all(0 < row["jaccard"] <= 1 for row in rows)
    assert all(row["shared"] >= 1 for row in rows)