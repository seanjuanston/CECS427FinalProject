import networkx as nx
import pytest

from serverlink.communities import community_of, detect_communities
from serverlink.graph_builder import build_bipartite_graph, project_users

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
def comms(small):
    return detect_communities(project_users(build_bipartite_graph(small)))


def test_expected_communities(comms):
    assert comms == [
        {"alice", "bob", "carol", "grace"},
        {"dave", "eve", "frank", "henry"},
        {"ivan"},
    ]


def test_each_user_in_exactly_one_community(comms, small):
    users = set().union(*small.values())
    for u in users:
        assert sum(u in c for c in comms) == 1


def test_isolated_user_is_own_community(comms):
    assert {"ivan"} in comms


def test_largest_first(comms):
    sizes = [len(c) for c in comms]
    assert sizes == sorted(sizes, reverse=True)


def test_deterministic(small):
    P = project_users(build_bipartite_graph(small))
    assert detect_communities(P) == detect_communities(P)


def test_community_of(comms):
    assert community_of(comms, "alice") == {"alice", "bob", "carol", "grace"}
    assert community_of(comms, "ivan") == {"ivan"}


def test_community_of_unknown_raises(comms):
    with pytest.raises(KeyError):
        community_of(comms, "zoe")


def test_edge_cases():
    assert detect_communities(nx.Graph()) == []
    P = nx.Graph()
    P.add_nodes_from(["b", "a"])
    assert detect_communities(P) == [{"a"}, {"b"}]
