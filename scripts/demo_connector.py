"""Run from the project root: python -m scripts.demo_connector --user User1."""

import argparse
from pathlib import Path

from serverlink.connector import rank_users, shared_server_counts
from serverlink.data_loader import data_loader


def main():
    parser = argparse.ArgumentParser(description="Find users who share the most servers.")
    parser.add_argument("--data", default="data/user_server_info.csv")
    parser.add_argument("--user", required=True)
    parser.add_argument("--top-k", type=int, default=5)
    args = parser.parse_args()

    if args.top_k < 0:
        parser.error("--top-k must be nonnegative")

    # The loader resolves relative paths from serverlink, so pass an absolute path.
    servers = data_loader(str(Path(args.data).resolve()))
    try:
        counts = shared_server_counts(servers, args.user)
    except KeyError:
        parser.error(f"User '{args.user}' was not found in the data.")

    print(f"Shared servers with {args.user}:")
    if not counts:
        print("No other users share a server with this user.")
    for user, count in rank_users(counts, args.top_k):
        print(f"{user}: {count}")


if __name__ == "__main__":
    main()
