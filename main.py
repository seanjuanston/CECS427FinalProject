import argparse # Import Command Line Reader

from serverlink.data_loader import data_loader
from serverlink.graph_builder import (build_bipartite_graph, graph_summary, project_users)
from serverlink.communities import(detect_communities, community_of)
from serverlink.visualize import(plot_ego_network, plot_rankings)
from pathlib import Path


def arg_parse():
    parser = argparse.ArgumentParser()
        
    # Required
    parser.add_argument("--data", required= True)
    parser.add_argument("--user", required= True)
    
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--metric", choices=["shared", "jaccard", "both"], default="both")
    
    parser.add_argument("--plot", action="store_true") # Implemented
    parser.add_argument("--communities", action="store_true") #implemented 
    parser.add_argument("--list_users", action="store_true")
    parser.add_argument("--out-dir", default="output/output.png") # Implemented

    args = parser.parse_args()
    
    return args


def main():
    
    # Parse Arguments
    args = arg_parse()
    
    # ARGS VALIDITY CHECK HERE
    
    # Load Data
    memberships = data_loader(args.data)
    
    # Handle List Users
    if args.list_users:
        pass
    
    # Build Graph
    graph = build_bipartite_graph(memberships)
    
    # Summary of Network
    summary = graph_summary(graph)
    print(f"Network Summary:")
    print(f"{summary["num_users"]} users", end =', ')
    print(f"{summary["num_servers"]} servers", end =', ')
    print(f"{summary["num_edges"]} memberships", end =' | ')
    print(f"density: {float(summary["density"]):.3f}", end =' | ')
    print(f"biparate: {summary["is_bipartite"]}")
    
    
    # User Servers/ Server Filter (STILL NEEDED)
    
    # Shared Server
    if args.metric == "shared" or args.metric =="both":
        print("SHARED HERE")
    # Jaccard
    if args.metric == "jaccard" or args.metric =="both":
        print("JACCARD HERE")
    
    # Compare Rankings: Handles Metric Arg Parse (May already be handled by above)
    
    # Display Selected Metric (May already be handled by above)
    
    # Communities ARG
    if args.communities:
        user_graph = project_users(graph)
        communities = detect_communities(user_graph)
        # Find the Community for the User
        try:
            group = community_of(communities, args.user)
            print(f"\nSuggested study group for {args.user}:")
            for member in sorted(group):
                print(member)
        except KeyError:
            print(f"User '{args.user}' was not found in the data.")
        
    # Plot ARG
    # [User12, 15] is a placeholder
    if args.plot:
        output_path = Path(args.out_dir)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        plot_ego_network(graph,args.user, ["User12", "User15"], str(output_path))
        # plot_rankings(_, output/alice_rankings.png) Needs the output from similarity and a file path
    
    
if __name__ == "__main__":
    main()