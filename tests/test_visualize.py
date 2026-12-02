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
def graph():
    """Return a small bipartite graph for testing."""
    return build_bipartite_graph(SMALL)

def test_ego_network_writes_png(tmp_path, graph):
    output = tmp_path / "ego_network.png"
    result_path = plot_ego_network(graph, "u:alice", ["u:bob", "u:carol"], str(output))
    assert result_path.endswith(".png")
    assert output.is_file()
    assert output.stat().st_size > 0

def test_ego_network_empty_highlight(tmp_path, graph):
    output = tmp_path / "ego_network_empty.png"
    result_path = plot_ego_network(graph, "u:alice", [], str(output))
    assert result_path.endswith(".png")
    assert output.is_file()
    assert output.stat().st_size > 0

def test_rankings_plot_writes_png(tmp_path):
    rows = [
        {"user": "u:alice", "shared": 5, "jaccard": 0.5},
        {"user": "u:bob", "shared": 3, "jaccard": 0.3},
        {"user": "u:carol", "shared": 2, "jaccard": 0.2},
    ]
    output = tmp_path / "rankings.png"
    result_path = plot_rankings(rows, str(output))
    assert result_path.endswith(".png")
    assert output.is_file()
    assert output.stat().st_size > 0

def test_ego_network_with_nonexistent_user(tmp_path, graph):
    output = tmp_path / "ego_network_nonexistent.png"
    with pytest.raises(ValueError):
        plot_ego_network(graph, "u:nonexistent", ["u:bob"], str(output))