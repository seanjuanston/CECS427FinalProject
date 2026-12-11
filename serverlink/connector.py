"""Count and rank users by shared server membership (main algorithm).

Owner: Jesse

Neighborhood overlap on the bipartite user-server graph: the number of servers
two users share is |N(A) ∩ N(B)|, found with a 2-hop walk
user -> each of the user's servers -> every other member of that server.

Complexity: O(total size of the user's servers) to count, plus O(m log m)
to sort the m candidates in rank_users.
"""

from __future__ import annotations

import networkx as nx

from serverlink.graph_builder import user_node


def shared_server_counts(G: nx.Graph, user: str) -> dict[str, int]:
    """Count how many servers every other user shares with ``user``.

    Args:
        G: bipartite graph from graph_builder.build_bipartite_graph
           (user nodes "u:<name>", server nodes "s:<name>").
        user: plain user name, e.g. "alice".

    Returns:
        dict of plain user name -> number of shared servers. The selected
        user is excluded, and only users sharing at least one server appear.
        A user who shares no servers gets an empty dict.

    Raises:
        KeyError: if ``user`` is not a user node in the graph.
    """
    node = user_node(user)
    if node not in G or G.nodes[node].get("bipartite") != 0:
        raise KeyError(user)

    counts: dict[str, int] = {}
    # Hop 1: user -> each of the user's servers.
    for server in G.neighbors(node):
        # Hop 2: server -> every other member of that server.
        for member in G.neighbors(server):
            if member == node:
                continue
            name = G.nodes[member].get("label", member)
            counts[name] = counts.get(name, 0) + 1
    return counts


def rank_users(scores: dict[str, float], top_k: int | None = None) -> list[tuple[str, float]]:
    """Sort users by score (highest first), breaking ties by name (A to Z).

    Args:
        scores: user -> score (shared-server count or Jaccard score).
        top_k: keep only the first top_k results; None keeps all.

    Returns:
        list of (user, score) tuples in rank order.

    Raises:
        ValueError: if top_k is less than 1.
    """
    if top_k is not None and top_k < 1:
        raise ValueError("top_k must be at least 1")

    ranked = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
    return ranked if top_k is None else ranked[:top_k]