"""
test_similarity.py  (owner: Alex)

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
