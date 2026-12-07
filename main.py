import argparse # Import Command Line Reader

from serverlink.data_loader import data_loader
from serverlink.graph_builder import (build_bipartite_graph, graph_summary, project_users)
from serverlink.communities import(detect_communities, community_of)
from serverlink.visualize import(plot_ego_network, plot_rankings)

def main():
    parser = argparse.ArgumentParser()
    
    # Required
    parser.add_argument("--data", required= True)
    parser.add_argument("--user", required= True)
    
    #Put the Other Args here.
    
    # Compile Args
    args = parser.parse_args()
    
    # Load Data
    memberships = data_loader(args.data)
    
    # Data Loader Test
    '''for row in memberships:
        print(row, ":")
        for user in memberships[row]:
            print(user)
    '''
    
    # Build Graph of all the servers
    graph = build_bipartite_graph(memberships)
    summary = graph_summary(graph)
    
    # Graph Testing
    print("Graph Summary")
    for key, value in summary.items():
        print(f"{key}: {value}")
        
    # Detect User Communities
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
    
    # Visualize
    # [User12, 15] is a placeholder
    plot_ego_network(graph, args.user, ["User12", "User15"], "output/alice_ego.png" )
    # plot_rankings(_, output/alice_rankings.png) Needs the output from similarity and a file path
    
    
    
if __name__ == "__main__":
    main()