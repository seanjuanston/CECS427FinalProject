"""Run from the project root: python -m scripts.demo_connector --user User1."""

from __future__ import annotations

import argparse

from serverlink.connector import rank_users, shared_server_counts
from serverlink.data_loader import load_memberships
from serverlink.graph_builder import build_bipartite_graph


def main():
    parser = argparse.ArgumentParser(description="Find users who share the most servers.")
    parser.add_argument("--data", default="data/user_server_info.csv")
    parser.add_argument("--user", required=True)
    parser.add_argument("--top-k", type=int, default=5)
    args = parser.parse_args()

    if args.top_k < 1:
        parser.error("--top-k must be at least 1")

    G = build_bipartite_graph(load_memberships(args.data))
    try:
        counts = shared_server_counts(G, args.user)
    except KeyError:
        parser.error(f"User '{args.user}' was not found in the data.")

    print(f"Shared servers with {args.user}:")
    if not counts:
        print("No other users share a server with this user.")
    for user, count in rank_users(counts, args.top_k):
        print(f"{user}: {count}")


if __name__ == "__main__":
    main()