import pytest

from serverlink.graph_builder import build_bipartite_graph
from serverlink.visualize import plot_ego_network, plot_rankings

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

# alice's rows as compare_rankings returns them (Section 5 table).
ALICE_ROWS = [
    {"user": "bob", "shared": 3, "jaccard": 1.0, "rank_shared": 1, "rank_jaccard": 1, "rank_change": 0},
    {"user": "carol", "shared": 2, "jaccard": 0.5, "rank_shared": 2, "rank_jaccard": 2, "rank_change": 0},
    {"user": "grace", "shared": 2, "jaccard": 1 / 3, "rank_shared": 3, "rank_jaccard": 3, "rank_change": 0},
    {"user": "henry", "shared": 1, "jaccard": 1 / 3, "rank_shared": 6, "rank_jaccard": 4, "rank_change": 2},
]


@pytest.fixture
def G():
    return build_bipartite_graph(SMALL)


def _is_png(path):
    return path.is_file() and path.stat().st_size > 0 and path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_ego_network_writes_png(tmp_path, G):
    out = tmp_path / "alice_ego.png"
    assert plot_ego_network(G, "alice", ["bob", "carol", "grace"], str(out)) == str(out)
    assert _is_png(out)


def test_ego_network_empty_highlight(tmp_path, G):
    out = tmp_path / "alice_ego.png"
    plot_ego_network(G, "alice", [], str(out))
    assert _is_png(out)


def test_ego_network_creates_missing_folder(tmp_path, G):
    out = tmp_path / "new" / "dir" / "alice_ego.png"
    plot_ego_network(G, "alice", ["bob"], str(out))
    assert _is_png(out)


def test_ego_network_unknown_user_raises_keyerror(tmp_path, G):
    with pytest.raises(KeyError):
        plot_ego_network(G, "zoe", [], str(tmp_path / "zoe.png"))


def test_rankings_writes_png(tmp_path):
    out = tmp_path / "alice_rankings.png"
    assert plot_rankings(ALICE_ROWS, str(out)) == str(out)
    assert _is_png(out)


def test_rankings_empty_rows(tmp_path):
    out = tmp_path / "empty.png"
    plot_rankings([], str(out))
    assert _is_png(out)