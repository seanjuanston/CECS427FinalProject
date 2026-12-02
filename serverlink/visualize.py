"""Matplotlib figures for visualizing server membership data.

Owner: Sean

"""

from __future__ import annotations
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
from pathlib import Path
from serverlink.graph_builder import user_node


def plot_ego_network(graph: nx.Graph, user: str, highlight: list[str], out_path: str) -> str:
    """Plot the ego network of a user in the graph.

    Args:
        graph (nx.Graph): The graph containing the server membership data.
        user (str): The user whose ego network to plot.
        highlight (list[str]): List of users to highlight in the plot.
        out_path (str): Path to save the output plot.

    Returns:
        str: Path to the saved plot image.
    """

    center = user_node(user)
    server_nodes = [n for n in graph.neighbors(center) if graph.nodes[n].get("type") == "server"]
    highlight_str = ", ".join(highlight) if highlight else "None"
    nodes = [user_node(user)] + [user_node(h) for h in highlight]
    ego_net = nx.ego_graph(graph, center)

    pos = nx.spring_layout(ego_net)
    fig, ax = plt.subplots(figsize=(8, 8))
    nx.draw_networkx_edges(ego_net, pos, ax=ax, alpha=0.5)

    user_nodes = [n for n in ego_net.nodes if ego_net.nodes[n].get("type") == "user"]
    visible_servers = [n for n in server_nodes if n in ego_net.nodes]

    nx.draw_networkx_nodes(ego_net, pos, nodelist=user_nodes, node_color="lightblue", node_size=500, ax=ax)
    nx.draw_networkx_nodes(ego_net, pos, nodelist=visible_servers, node_color="lightgreen", node_size=500, ax=ax)
    nx.draw_networkx_nodes(ego_net, pos, nodelist=[user_node(h) for h in highlight], node_color="orange", node_size=700, ax=ax)
    nx.draw_networkx_labels(ego_net, pos, font_size=10, ax=ax)

    ax.set_title(f"Ego Network of {user}\nHighlighted: {highlight_str}")
    ax.axis("off")

    out_path = Path(out_path)
    out_path.mkdir(parents=True, exist_ok=True)
    output_file = out_path / f"ego_network_{user}.png"
    plt.savefig(output_file)
    plt.close(fig)

    return str(output_file)


def plot_rankings(rows: list[dict], out_path: str) -> str:
    """Plot the rankings of users based on their scores.

    Args:
        rows (list[dict]): List of dictionaries containing user data with 'user' and 'score' keys.
        out_path (str): Path to save the output plot.

    Returns:
        str: Path to the saved plot image.
    """

    users = [row["user"] for row in rows]
    shared_scores = [row["shared"] for row in rows]
    jaccard_scores = [row["jaccard"] for row in rows]

    positions = range(len(users))
    bar_width = 0.35

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar([p - bar_width/2 for p in positions], shared_scores, width=bar_width, label='Shared', color='blue')
    ax.bar([p + bar_width/2 for p in positions], jaccard_scores, width=bar_width, label='Jaccard', color='lightgreen')

    ax.set_xlabel('Users')
    ax.set_ylabel('Scores')
    ax.set_title('Shared Server Scores vs Jaccard Scores')
    ax.set_xticks([p for p in positions])
    ax.set_xticklabels(users, rotation=45)
    ax.legend()

    out_path = Path(out_path)
    out_path.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    output_file = out_path / "user_rankings.png"
    plt.savefig(output_file)
    plt.close(fig)

    return str(output_file)