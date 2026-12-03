from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # must come before pyplot so it works without a display
import matplotlib.pyplot as plt
import networkx as nx

from serverlink.graph_builder import user_node


def _prepare(out_path: str) -> Path:
    """Create the parent folder of out_path and return it as a Path."""
    path = Path(out_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def plot_ego_network(G: nx.Graph, user: str, highlight: list[str], out_path: str) -> str:
    """Draw the selected user, their servers, and the highlighted users.

    Args:
        G: bipartite graph from graph_builder.build_bipartite_graph.
        user: plain user name, e.g. "alice".
        highlight: plain user names to show, e.g. the top-k results.
        out_path: full file path for the PNG, e.g. "output/alice_ego.png".

    Returns:
        out_path as a string.

    Raises:
        KeyError: if user is not in the graph.
    """
    center = user_node(user)
    if center not in G:
        raise KeyError(user)

    servers = set(G.neighbors(center))
    others = {user_node(h) for h in highlight if user_node(h) in G} - {center}
    # Keep only the highlighted users' links to the selected user's servers.
    H = G.subgraph({center} | servers | others).copy()
    H.remove_edges_from([(a, b) for a, b in H.edges if a in others and b not in servers
                         or b in others and a not in servers])

    pos = nx.spring_layout(H, seed=427)
    fig, ax = plt.subplots(figsize=(8, 8))
    nx.draw_networkx_edges(H, pos, ax=ax, edge_color="gray", alpha=0.6)
    nx.draw_networkx_nodes(H, pos, nodelist=sorted(servers), node_shape="s",
                           node_color="lightgreen", node_size=900, ax=ax, label="server")
    nx.draw_networkx_nodes(H, pos, nodelist=sorted(others), node_shape="o",
                           node_color="lightblue", node_size=700, ax=ax, label="user")
    nx.draw_networkx_nodes(H, pos, nodelist=[center], node_shape="o",
                           node_color="orange", node_size=1400, ax=ax, label=user)
    nx.draw_networkx_labels(H, pos, labels={n: H.nodes[n]["label"] for n in H}, font_size=9, ax=ax)
    ax.set_title(f"Shared-server neighborhood of {user}")
    ax.legend(loc="best", markerscale=0.5)
    ax.axis("off")

    path = _prepare(out_path)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return str(path)


def plot_rankings(rows: list[dict], out_path: str) -> str:
    """Grouped bars of shared-server count and Jaccard score per user.

    Args:
        rows: output of similarity.compare_rankings (keys user, shared, jaccard, ...).
        out_path: full file path for the PNG, e.g. "output/alice_rankings.png".

    Returns:
        out_path as a string.
    """
    users = [r["user"] for r in rows]
    shared = [r["shared"] for r in rows]
    jaccard = [r["jaccard"] for r in rows]
    x = range(len(users))
    width = 0.4

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar([i - width / 2 for i in x], shared, width, label="Shared servers", color="tab:blue")
    ax2 = ax.twinx()  # Jaccard is 0 to 1, so it gets its own axis
    ax2.bar([i + width / 2 for i in x], jaccard, width, label="Jaccard", color="tab:green")
    ax2.set_ylim(0, 1)

    ax.set_xticks(list(x))
    ax.set_xticklabels(users, rotation=45, ha="right")
    ax.set_xlabel("User")
    ax.set_ylabel("Shared servers")
    ax2.set_ylabel("Jaccard similarity")
    ax.set_title("Shared servers vs Jaccard similarity")
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper right")

    path = _prepare(out_path)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return str(path)