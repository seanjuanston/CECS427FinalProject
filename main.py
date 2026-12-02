import argparse # Import Command Line Reader

from serverlink.data_loader import data_loader
from serverlink.graph_builder import (build_bipartite_graph, graph_summary, project_users)
from serverlink.communities import(detect_communities, community_of)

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
    
    # Build Graphs
    graph = build_bipartite_graph(memberships)
    summary = graph_summary(graph)
    
    
    # Graph Testing
    print("Graph Summary")
    for key, value in summary.items():
        print(f"{key}: {value}")
    
if __name__ == "__main__":
    main()