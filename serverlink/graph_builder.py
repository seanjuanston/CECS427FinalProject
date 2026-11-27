"""Build the ServerLink bipartite (affiliation) network and its user projection.

Owner: Jason

The membership data is ``servers: dict[str, set[str]]`` (server name -> set of
member names), as returned by ``data_loader.load_memberships``.

Graph model
-----------
* User nodes are named ``"u:<name>"`` and carry ``bipartite=0, kind="user"``.
* Server nodes are named ``"s:<name>"`` and carry ``bipartite=1, kind="server"``.
* Every node has ``label=<plain name>`` for printing and plotting.
* An undirected edge (u:A, s:X) means "user A is a member of server X".
  Edges only join users to servers, so the graph is bipartite.

The prefixes guarantee that a user and a server with the same text
(for example a user called "CECS427") never collide.
"""

from __future__ import annotations

import networkx as nx
from networkx.algorithms import bipartite

USER_PREFIX = "u:"
SERVER_PREFIX = "s:"


def user_node(name: str) -> str:
    """Return the graph node id for a user, e.g. ``user_node("alice") -> "u:alice"``."""
    return USER_PREFIX + name


def server_node(name: str) -> str:
    """Return the graph node id for a server, e.g. ``server_node("CECS427") -> "s:CECS427"``."""
    return SERVER_PREFIX + name


def _user_nodes(G: nx.Graph) -> list[str]:
    """Return the user node ids of ``G`` in sorted order."""
    return sorted(n for n, d in G.nodes(data=True) if d.get("bipartite") == 0)


def _server_nodes(G: nx.Graph) -> list[str]:
    """Return the server node ids of ``G`` in sorted order."""
    return sorted(n for n, d in G.nodes(data=True) if d.get("bipartite") == 1)


def build_bipartite_graph(servers: dict[str, set[str]]) -> nx.Graph:
    """Build the undirected user-server affiliation graph.

    Args:
        servers: server name -> set of member user names.

    Returns:
        An ``nx.Graph`` with one node per user and per server and one edge per
        membership. Node attributes: ``bipartite`` (0 user, 1 server),
        ``kind`` ("user" or "server") and ``label`` (plain name).
        A server with no members is still added as an isolated server node.
    """
    G = nx.Graph()
    # Sorted insertion keeps node order, layouts and printed output deterministic.
    for server in sorted(servers):
        s = server_node(server)
        G.add_node(s, bipartite=1, kind="server", label=server)
        for user in sorted(servers[server]):
            u = user_node(user)
            if u not in G:
                G.add_node(u, bipartite=0, kind="user", label=user)
            G.add_edge(u, s)
    return G


def graph_summary(G: nx.Graph) -> dict:
    """Summarize the bipartite graph.

    Returns:
        dict with keys ``num_users``, ``num_servers``, ``num_edges``,
        ``density``, ``avg_user_degree``, ``avg_server_degree``, ``is_bipartite``.
        ``density`` is ``nx.density(G)`` = 2m / (n(n-1)) over all nodes, which is
        the value printed by the CLI (0.154 for SMALL).
    """
    users = _user_nodes(G)
    srvs = _server_nodes(G)
    m = G.number_of_edges()
    return {
        "num_users": len(users),
        "num_servers": len(srvs),
        "num_edges": m,
        "density": nx.density(G),
        "avg_user_degree": (sum(G.degree(u) for u in users) / len(users)) if users else 0.0,
        "avg_server_degree": (sum(G.degree(s) for s in srvs) / len(srvs)) if srvs else 0.0,
        "is_bipartite": bipartite.is_bipartite(G),
    }


def project_users(G: nx.Graph) -> nx.Graph:
    """Project the bipartite graph onto its users.

    Two users are linked if they share at least one server; the edge attribute
    ``weight`` is the number of servers they share, |N(A) ∩ N(B)|.
    Nodes are relabeled to plain user names ("alice", not "u:alice").
    Users who share no server with anyone (e.g. ivan) stay in the projection
    as isolated nodes with degree 0.
    """
    users = _user_nodes(G)
    P = bipartite.weighted_projected_graph(G, users)
    mapping = {n: G.nodes[n]["label"] for n in P.nodes}
    return nx.relabel_nodes(P, mapping, copy=True)
