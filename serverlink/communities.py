"""Community detection on the weighted user projection.

Owner: Jason

Uses greedy modularity maximization (Clauset, Newman & Moore, 2004) as
implemented in NetworkX. The community containing the selected user is the
"suggested study group" printed by the CLI.
"""

from __future__ import annotations

import networkx as nx


def _order_key(community: set[str]) -> tuple[int, str]:
    """Largest community first; ties broken by the alphabetically first member."""
    return (-len(community), min(community))


def detect_communities(P: nx.Graph) -> list[set[str]]:
    """Detect communities in the user projection ``P``.

    Args:
        P: weighted user-user graph from ``graph_builder.project_users``.

    Returns:
        A list of disjoint sets of user names covering every node in ``P``,
        ordered largest first (ties by alphabetically first member) so the
        output is deterministic. Isolated users are their own one-person
        community. An empty graph returns ``[]``.
    """
    if P.number_of_nodes() == 0:
        return []

    connected = P.subgraph(n for n in P.nodes if P.degree(n) > 0)
    communities: list[set[str]] = []
    if connected.number_of_edges() > 0:
        found = nx.community.greedy_modularity_communities(connected, weight="weight")
        communities.extend(set(c) for c in found)

    # Isolated users (no shared servers) each form their own community.
    communities.extend({n} for n in P.nodes if P.degree(n) == 0)

    return sorted(communities, key=_order_key)


def community_of(communities: list[set[str]], user: str) -> set[str]:
    """Return the community that contains ``user``.

    Raises:
        KeyError: if ``user`` is not in any community.
    """
    for community in communities:
        if user in community:
            return community
    raise KeyError(user)
