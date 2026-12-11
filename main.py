import argparse # Import Command Line Reader

from serverlink.data_loader import data_loader
from serverlink.server_finder import all_users, filter_servers
from serverlink.graph_builder import (build_bipartite_graph, graph_summary, project_users)
from serverlink.communities import(detect_communities, community_of)
from serverlink.visualize import(plot_ego_network, plot_rankings)
from serverlink.connector import shared_server_counts, rank_users
from serverlink.similarity import jaccard_scores, compare_rankings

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
    parser.add_argument("--list-users", action="store_true")
    parser.add_argument("--out-dir", default="output") # Implemented

    args = parser.parse_args()
    
    return args


def main():
    
    # Parse Arguments
    args = arg_parse()
    
    # ARGS VALIDITY CHECK HERE
    if args.top_k <= 0:
        return 1
    top_k = args.top_k 
    
    # Load Data
    try:
        memberships = data_loader(args.data)
    except ValueError as e:
        print("Invalid CSV File: ", e)
        return 1   
         
    # Handle List Users
    if args.list_users:
        users = all_users(memberships)
        print("\nAll Available Users:")
        for user in users:
            print(user)
            
    # Build Graph
    graph = build_bipartite_graph(memberships)
    
    # Summary of Network
    summary = graph_summary(graph)
    print(f"Network Summary:", end= " ")
    print(f"{summary["num_users"]} users", end =', ')
    print(f"{summary["num_servers"]} servers", end =', ')
    print(f"{summary["num_edges"]} memberships", end =' | ')
    print(f"density: {float(summary["density"]):.3f}", end =' | ')
    print(f"biparate: {summary["is_bipartite"]}")
    
    # User Servers/ Server Filter
    try:
        user_servers = filter_servers(memberships, args.user)
        filtered_memberships = {server:memberships[server] for server in user_servers}
        print(f"\n{args.user} is in {len(user_servers)} servers: {', '.join(user_servers)}")
    except KeyError:
        print(f"User '{args.user}' was not found in the data.")
        return 1

    # TOP K Users
    top_users = []
    comparison = []

    # Shared Server
    if args.metric == "shared" or args.metric =="both":
        # Define Shared Rankings
        shared_counts = shared_server_counts(filtered_memberships, args.user)
        shared_rankings = rank_users(shared_counts, top_k)
        
        # Handle Shared Only
        if args.metric == "shared":
            print(f"\nTop {top_k} users by shared servers:")
            for user, count in shared_rankings:
                print(f"{user}: {count} shared servers")

        top_users = [user for user, count in shared_rankings]
    
    # Jaccard
    if args.metric == "jaccard" or args.metric =="both":
        jaccard = jaccard_scores(graph, args.user)

        # Handle Jaccard Only
        if args.metric == "jaccard":
            # -item[1] gets the highest score first. item[0] is used to get the user and used to break ties
            jaccard_rankings = sorted(jaccard.items(), key=lambda item: (-item[1], item[0]))[:top_k]            
            print(f"\nTop {top_k} users by Jaccard similarity:")
            for user, score in jaccard_rankings:
                print(f"{user}: {score:.3f}")

            top_users = [user for user, score in jaccard_rankings]
        else:
        # Compare both ranking methods
            comparison = compare_rankings(shared_counts, jaccard, top_k)
            print()
            for row in comparison:
                print(f"{row['user']}: Shared = {row['shared']}, Jaccard = {row['jaccard']:.3f}, Rank Change = {row['rank_change']}")

            top_users = [row["user"] for row in comparison]
    
    # Communities ARG
    rec_study_group = []
    
    if args.communities:
        user_graph = project_users(graph)
        # Find the Communities
        communities = detect_communities(user_graph)
        
        # Error Handling for Communities
        try:
            # Find Community of the USer
            group = community_of(communities, args.user)
            print(f"\nSuggested study group for {args.user}:")
            for member in sorted(group):
                rec_study_group.append(member)
                    
            # Print Study Group
            for member in rec_study_group:
                print(member)
        except KeyError:
            print(f"User '{args.user}' was not found in the data.")
        
    # Plot ARG
    if args.plot:
        output_path = Path(args.out_dir)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        # Error Handling for Plot
        try:
            ego_path = output_path / f"{args.user}_ego.png"
            plot_ego_network(graph, args.user, rec_study_group, str(ego_path))
            
            # Handles Both Metric
            if args.metric == "both":
                ranking_path = output_path/f"{args.user}_rankings.png"
                plot_rankings(comparison, str(ranking_path))
                print(f"\nSaved: {ego_path}, {ranking_path}")
            else:
                print(f"\nSaved: {ego_path}")        
        except KeyError:
            print(f"User '{args.user}' was not found in the data.")
            
if __name__ == "__main__":
    main()