# CECS 427 Final Project: Shared Server Network

## Network Concept
A user's class-server relationship is modeled on a bipartite graph, where users and server make up separate node sets and their memberships are the edges. The program measures neighborhood overlap between a user's server-neighbor set with all the other sets and reports shared server count and Jaccard similarity.

## Program Requirements
- Python 3.10 or newer
- Additional libraries: networkx, pandas

## Installation Instructions

1. Clone the Repository and Navigate to the Project Folder

    git clone <repo-url>

    cd CECS427FinalProject

2. Create a Virtual Environment

    python -m venv .venv

3. Activate it in PowerShell. If unable to activate, go to 4b.

    .\\.venv\Scripts\Activate.ps1

4. Install the Required Packages

    If able to Activate venv: python -m pip install -r requirements.txt
    
    Otherwise: .\\.venv\Scripts\python.exe -m pip install -r requirements.txt

## Execution Instructions

Command (Placeholder): python main.py --data ../data/user_server_info.csv --user Alice


## Input
Input data stored in user_server_info.csv, users 1-20 randomly matched up to servers A-G.
