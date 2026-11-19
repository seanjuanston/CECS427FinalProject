#CECS 427 Final Project

""" This module contains the shared server network class. This class is used to read 
in the user_server_info.csv file, create a bipartite graph of the user-server relationship,
and calculate neighborhood overlap and Jaccard similarity between users. """

from pathlib import Path
import pandas as pd
import networkx as nx

class SharedServerNetwork:
    def __init__(self, csv_file):
        """ Initializes the SharedServerNetwork class by reading in the user_server_info.csv file
        and creating a bipartite graph of the user-server relationship.

        Args:
            csv_file (str): The path to the user_server_info.csv file.
        """
        self.df = pd.read_csv(csv_file)
        self.graph = nx.Graph()
        self.graph.add_nodes_from(self.df['user_id'], bipartite=0)
        self.graph.add_nodes_from(self.df['server_id'], bipartite=1)
        self.graph.add_edges_from(self.df[['user_id', 'server_id']].values)

def main():
    # Example usage of the SharedServerNetwork class
    csv_file = Path(__file__).parent / 'user_server_info.csv'
    network = SharedServerNetwork(csv_file)
    print(network.df.to_string(index=False))
    print("Bipartite graph created with nodes:", network.graph.nodes())
    print("Edges in the graph:", network.graph.edges())