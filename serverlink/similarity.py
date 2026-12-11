"""
similarity.py  (owner: Alex)

Jaccard similarity for ServerLink.

The main algorithm (connector.py) ranks users by the RAW number of servers they
share with the selected user: |N(A) ∩ N(B)|.

Raw counts favor "joiners" -- someone in many servers overlaps with everyone a
little. Jaccard similarity fixes that by dividing by the size of the union:

        Jaccard(A, B) = |N(A) ∩ N(B)| / |N(A) ∪ N(B)|

where N(X) is the set of servers user X belongs to (X's neighbors in the
bipartite graph). The score is between 0 and 1; 1.0 means identical server sets.

Example from SMALL (selected user alice, servers {CECS427, CECS491, MATH380}):
    grace shares 2 servers but is in 5 total  -> 2 / 6 = 0.333
    henry shares 1 server  and is in 1 total  -> 1 / 3 = 0.333
grace beats henry on raw count, but Jaccard ties them, because most of grace's
servers have nothing to do with alice.
"""

# Lets the type hints below (like "int | None") work on Python 3.9 as well as 3.10+.
from __future__ import annotations

import networkx as nx


def _user_node(name: str) -> str:
    """Return the graph node id for a user name.

    Must match graph_builder.user_node(), which prefixes users with "u:" so a
    user and a server with the same name can never collide.
    """
    return "u:" + name


def _plain_name(node: str) -> str:
    """Turn a node id like "u:bob" back into the plain name "bob"."""
    return node.removeprefix("u:")


def jaccard_scores(G: nx.Graph, user: str) -> dict[str, float]:
    """Compute the Jaccard similarity between `user` and every user who shares
    at least one server with them.

    Args:
        G: bipartite graph from graph_builder.build_bipartite_graph
           (user nodes "u:<name>", server nodes "s:<name>").
        user: plain user name, e.g. "alice".

    Returns:
        dict of plain user name -> Jaccard score in (0, 1].
        The selected user is not included. Users who share no servers are not
        included. A user with no overlaps gets an empty dict.

    Raises:
        KeyError: if `user` is not in the graph.
    """
    node = _user_node(user)

    # Unknown user: fail loudly, same as connector.shared_server_counts.
    if node not in G:
        raise KeyError(f"Unknown user: {user}")

    # A = the selected user's servers (their neighbors in the bipartite graph).
    servers_a = set(G.neighbors(node))

    # Find candidates with the same 2-hop walk as the main algorithm:
    # user -> each of their servers -> every other member of that server.
    # This gives exactly the users that shared_server_counts returns.
    candidates = set()
    for server in servers_a:
        for member in G.neighbors(server):
            if member != node:  # don't compare the user with themselves
                candidates.add(member)

    scores = {}
    for other in candidates:
        # B = the candidate's servers.
        servers_b = set(G.neighbors(other))

        shared = len(servers_a & servers_b)  # |A ∩ B|  (always >= 1 here)
        union = len(servers_a | servers_b)   # |A ∪ B|  (never 0 here)

        scores[_plain_name(other)] = shared / union

    return scores


def _rank_positions(scores: dict[str, float]) -> dict[str, int]:
    """Give each user a rank number (1 = best).

    Uses the same ordering rule as connector.rank_users: highest score first,
    ties broken alphabetically by name. Using the same rule keeps both ranking
    columns consistent.
    """
    ordered = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
    return {name: position for position, (name, _) in enumerate(ordered, start=1)}


def compare_rankings(
    counts: dict[str, int],
    jaccard: dict[str, float],
    top_k: int | None = None,
) -> list[dict]:
    """Rank users two ways (shared count and Jaccard) and show how they differ.

    Args:
        counts: user -> shared-server count (from connector.shared_server_counts).
        jaccard: user -> Jaccard score (from jaccard_scores).
        top_k: keep only the first top_k rows (None keeps all).

    Returns:
        A list of dicts in shared-count rank order, one per user, with keys:
            user, shared, jaccard, rank_shared, rank_jaccard, rank_change
        rank_change = rank_shared - rank_jaccard, so a POSITIVE number means
        the user moves UP when we switch to Jaccard (e.g. henry: 6 - 4 = +2).

    Raises:
        ValueError: if top_k is less than 1.
    """
    if top_k is not None and top_k < 1:
        raise ValueError("top_k must be at least 1")

    # Rank positions under each metric.
    rank_shared = _rank_positions(counts)
    rank_jaccard = _rank_positions(jaccard)

    # Build rows in shared-count order (the order the CLI table prints).
    rows = []
    for user in sorted(counts, key=lambda name: rank_shared[name]):
        rows.append({
            "user": user,
            "shared": counts[user],
            "jaccard": jaccard[user],
            "rank_shared": rank_shared[user],
            "rank_jaccard": rank_jaccard[user],
            "rank_change": rank_shared[user] - rank_jaccard[user],
        })

    # Cut to top_k AFTER ranking, so rank numbers still reflect all users.
    if top_k is not None:
        rows = rows[:top_k]

    return rows