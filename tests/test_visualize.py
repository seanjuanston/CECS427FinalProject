import pytest
from serverlink.visualize import plot_ego_network, plot_rankings
from serverlink.graph_builder import build_bipartite_graph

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

def test_ego_network_writes_png(tmp_path, small):
    G = build_bipartite_graph(small)
    out_file = plot_ego_network(G, "u:alice", ["u:bob", "u:carol"], tmp_path)
    assert out_file.endswith(".png")
    assert tmp_path.joinpath(out_file).is_file()
    assert tmp_path.joinpath(out_file).stat().st_size > 0

def test_ego_network_empty_highlight(tmp_path, small):
    G = build_bipartite_graph(small)
    out_file = plot_ego_network(G, "u:alice", [], tmp_path)
    assert out_file.endswith(".png")
    assert tmp_path.joinpath(out_file).is_file()
    assert tmp_path.joinpath(out_file).stat().st_size > 0