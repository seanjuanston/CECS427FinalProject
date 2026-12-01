import pytest

from serverlink.graph_builder import (
    build_bipartite_graph,
    graph_summary,
    project_users,
    server_node,
    user_node,
)

# Same data as the SMALL fixture in Section 5: server -> set of members.
# Defined here so these tests run without waiting on tests/conftest.py.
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


@pytest.fixture
def small():
    """A fresh copy of SMALL for each test."""
    return {k: set(v) for k, v in SMALL.items()}


@pytest.fixture
def G(small):
    return build_bipartite_graph(small)


def test_node_prefixes():
    assert user_node("alice") == "u:alice"
    assert server_node("CECS427") == "s:CECS427"


def test_node_and_edge_counts(G):
    assert G.number_of_nodes() == 17
    assert G.number_of_edges() == 21


def test_node_attributes(G):
    assert G.nodes["u:alice"] == {"bipartite": 0, "kind": "user", "label": "alice"}
    assert G.nodes["s:CECS427"] == {"bipartite": 1, "kind": "server", "label": "CECS427"}


def test_edges_only_join_users_to_servers(G):
    for a, b in G.edges:
        assert {G.nodes[a]["kind"], G.nodes[b]["kind"]} == {"user", "server"}


def test_degrees(G):
    assert G.degree("u:alice") == 3
    assert G.degree("u:grace") == 5
    assert G.degree("s:CECS427") == 5


def test_summary_matches_small(G):
    s = graph_summary(G)
    assert s["num_users"] == 9
    assert s["num_servers"] == 8
    assert s["num_edges"] == 21
    assert s["density"] == pytest.approx(0.154, abs=1e-3)
    assert s["avg_user_degree"] == pytest.approx(21 / 9)
    assert s["avg_server_degree"] == pytest.approx(21 / 8)
    assert s["is_bipartite"] is True


def test_projection_edges_and_weights(G):
    P = project_users(G)
    assert P.number_of_edges() == 20
    assert P["alice"]["bob"]["weight"] == 3
    assert P["alice"]["carol"]["weight"] == 2
    assert P["alice"]["henry"]["weight"] == 1
    assert not P.has_edge("alice", "frank")


def test_projection_uses_plain_names_and_keeps_isolated(G):
    P = project_users(G)
    assert set(P.nodes) == {"alice", "bob", "carol", "dave", "eve",
                            "frank", "grace", "henry", "ivan"}
    assert P.degree("ivan") == 0


def test_user_and_server_with_same_name_do_not_collide():
    G = build_bipartite_graph({"CECS427": {"CECS427", "alice"}})
    assert G.number_of_nodes() == 3
    assert G.has_edge("u:CECS427", "s:CECS427")


def test_empty_server_and_empty_input():
    G = build_bipartite_graph({"EMPTY": set()})
    assert graph_summary(G)["num_servers"] == 1
    assert graph_summary(G)["num_users"] == 0
    E = build_bipartite_graph({})
    assert graph_summary(E)["num_edges"] == 0
