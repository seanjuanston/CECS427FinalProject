"""Matplotlib figures for visualizing server membership data.

Owner: Sean

"""

from __future__ import annotations
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
from pathlib import Path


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
    # Create ego network
    ego_net = nx.ego_graph(graph, user)

    # Set node colors
    node_colors = []
    for node in ego_net.nodes():
        if node == user:
            node_colors.append('red')  # Highlight the central user
        elif node in highlight:
            node_colors.append('orange')  # Highlight specified users
        else:
            node_colors.append('lightblue')  # Default color for other nodes

    # Draw the ego network
    plt.figure(figsize=(8, 8))
    pos = nx.spring_layout(ego_net)
    nx.draw(ego_net, pos, with_labels=True, node_color=node_colors, edge_color='gray', node_size=500, font_size=10)
    
    # Save the plot
    output_file = Path(out_path) / f"{user}_ego_network.png"
    plt.savefig(output_file)
    plt.close()

    return str(output_file)

def plot_rankings(rows: list[dict], out_path: str) -> str:
    """Plot the rankings of users based on their scores.

    Args:
        rows (list[dict]): List of dictionaries containing user data with 'user' and 'score' keys.
        out_path (str): Path to save the output plot.

    Returns:
        str: Path to the saved plot image.
    """
    # Sort rows by score
    sorted_rows = sorted(rows, key=lambda x: x['score'], reverse=True)
    users = [row['user'] for row in sorted_rows]
    scores = [row['score'] for row in sorted_rows]

    # Create bar plot
    plt.figure(figsize=(10, 6))
    plt.bar(users, scores, color='skyblue')
    plt.xlabel('Users')
    plt.ylabel('Scores')
    plt.title('User Rankings')
    plt.xticks(rotation=45)
    
    # Save the plot
    output_file = Path(out_path) / "user_rankings.png"
    plt.tight_layout()
    plt.savefig(output_file)
    plt.close()

    return str(output_file)