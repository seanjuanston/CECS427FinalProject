"""ServerLink command-line app.

Owner: Steven
Fixes: Alexander

Pipeline (Section 7): load -> graph -> summary -> filter servers -> counts ->
Jaccard -> compare -> print table -> optional communities and plots.

Usage:
    python main.py --data FILE --user NAME [--top-k 5] [--metric shared|jaccard|both]
                   [--plot] [--communities] [--list-users] [--out-dir output]

Exit 0 on success. Exit 1 with a one-line message for a missing file, a bad
CSV, an unknown user, or --top-k below 1. A user with no overlaps gets a clear
message and exit 0.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from serverlink.communities import community_of, detect_communities
from serverlink.connector import rank_users, shared_server_counts
from serverlink.data_loader import load_memberships
from serverlink.graph_builder import build_bipartite_graph, graph_summary, project_users
from serverlink.server_finder import all_users, filter_servers
from serverlink.similarity import compare_rankings, jaccard_scores
from serverlink.visualize import plot_ego_network, plot_rankings


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Read the command-line flags."""
    parser = argparse.ArgumentParser(
        description="ServerLink: rank the classmates who share the most servers with a user."
    )
    parser.add_argument("--data", required=True, help="membership CSV with columns user,server")
    parser.add_argument("--user", help="selected user to rank against")
    parser.add_argument("--top-k", type=int, default=None,
                        help="number of results to show (at least 1; default: all)")
    parser.add_argument("--metric", choices=["shared", "jaccard", "both"], default="both",
                        help="ranking to show (default: both)")
    parser.add_argument("--plot", action="store_true", help="save ego-network and ranking PNGs")
    parser.add_argument("--communities", action="store_true", help="print the suggested study group")
    parser.add_argument("--list-users", action="store_true", help="print every user and exit")
    parser.add_argument("--out-dir", default="output", help="folder for PNGs (default: output)")
    return parser.parse_args(argv)


def error(message: str) -> int:
    """Print a one-line error message and return exit code 1."""
    print(f"Error: {message}", file=sys.stderr)
    return 1


def format_change(change: int) -> str:
    """Show rank changes as +2, 0, -1."""
    return f"+{change}" if change > 0 else str(change)


def print_table(rows: list[dict], metric: str) -> None:
    """Print the ranking table in the Section 5 format."""
    name_width = max([8] + [len(r["user"]) + 1 for r in rows])
    if metric == "both":
        print(f"{'Rank':<5}{'User':<{name_width + 1}}Shared Jaccard Jaccard rank Change")
        for r in rows:
            print(f"{r['rank_shared']:<6}{r['user']:<{name_width}}{r['shared']:<8}"
                  f"{r['jaccard']:<9.3f}{r['rank_jaccard']:<14}{format_change(r['rank_change'])}")
    elif metric == "shared":
        print(f"{'Rank':<5}{'User':<{name_width + 1}}Shared")
        for r in rows:
            print(f"{r['rank']:<6}{r['user']:<{name_width}}{r['shared']}")
    else:
        print(f"{'Rank':<5}{'User':<{name_width + 1}}Jaccard")
        for r in rows:
            print(f"{r['rank']:<6}{r['user']:<{name_width}}{r['jaccard']:.3f}")


def main(argv: list[str] | None = None) -> int:
    """Run ServerLink and return the exit code."""
    args = parse_args(argv)

    # Check flags before doing any work.
    if args.top_k is not None and args.top_k < 1:
        return error("--top-k must be at least 1.")
    if not args.list_users and not args.user:
        return error("--user is required (use --list-users to see valid names).")

    # Load the CSV.
    try:
        servers = load_memberships(args.data)
    except FileNotFoundError:
        return error(f"file not found: {args.data}")
    except (ValueError, OSError, UnicodeDecodeError) as exc:
        return error(f"could not read CSV {args.data}: {exc}")

    # --list-users: print every user and stop.
    if args.list_users:
        for name in all_users(servers):
            print(name)
        return 0

    # Build the bipartite graph and summarize it.
    G = build_bipartite_graph(servers)
    summary = graph_summary(G)
    print(f"Network: {summary['num_users']} users, {summary['num_servers']} servers, "
          f"{summary['num_edges']} memberships | density {summary['density']:.3f} | "
          f"bipartite: {summary['is_bipartite']}")

    # The selected user's servers.
    try:
        user_servers = filter_servers(servers, args.user)
    except KeyError:
        return error(f"unknown user '{args.user}'. Run with --list-users to see valid names.")
    print(f"{args.user} is in {len(user_servers)} servers: {', '.join(user_servers)}")

    # Main algorithm (2-hop walk on the graph) and Jaccard.
    counts = shared_server_counts(G, args.user)
    if not counts:
        print(f"\n{args.user} shares no servers with any other user.")
        return 0
    jaccard = jaccard_scores(G, args.user)
    rows = compare_rankings(counts, jaccard, args.top_k)

    # Print the ranking table for the chosen metric.
    print()
    if args.metric == "both":
        print_table(rows, "both")
        shown = [r["user"] for r in rows]
    elif args.metric == "shared":
        ranked = rank_users(counts, args.top_k)
        print_table([{"rank": i, "user": u, "shared": s} for i, (u, s) in enumerate(ranked, 1)], "shared")
        shown = [u for u, _ in ranked]
    else:
        ranked = rank_users(jaccard, args.top_k)
        print_table([{"rank": i, "user": u, "jaccard": s} for i, (u, s) in enumerate(ranked, 1)], "jaccard")
        shown = [u for u, _ in ranked]

    # Optional: suggested study group from community detection.
    if args.communities:
        group = community_of(detect_communities(project_users(G)), args.user)
        members = [args.user] + sorted(group - {args.user})
        print(f"Suggested study group: {', '.join(members)}")

    # Optional: plots.
    if args.plot:
        out_dir = Path(args.out_dir)
        ego = plot_ego_network(G, args.user, shown, str(out_dir / f"{args.user}_ego.png"))
        bars = plot_rankings(rows, str(out_dir / f"{args.user}_rankings.png"))
        print(f"Saved: {Path(ego).as_posix()}, {Path(bars).as_posix()}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
