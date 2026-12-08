'''
Owner: Steven
Description: Loads the File containing the Server Lists and returns a Dictionary 
where the Keys are the servers and the Value is the User List
'''

import csv
from pathlib import Path

def data_loader(path: str) -> dict[str, set[str]]:
    '''
    Input: File Path (List Location)
    Output: Dictionary:
        Key: Server Name
        Value: Set of Strings that Containg the Users in the Server
    '''
    
    # Init Values
    file_path = Path(__file__).parent / path
    server_lists:dict[str, set[str]] = {}
    
    with open(file_path, mode='r',newline='', encoding='utf-8') as file:
        reader=csv.DictReader(file)
        # Handle Empty:
        if reader.fieldnames is None:
            raise ValueError("CSV file is empty")
    
        # Handle Header
        headers = {name.strip().lower():name
            for name in reader.fieldnames
            if name is not None}
        
        # Handles Missing Columns
        if "user" not in headers or "server" not in headers:
            raise ValueError("CSV Must contain User and Server Columns")
        
        user_column = headers["user"] # Get the User Column
        server_column = headers["server"] # Get the Server Column
        valid_rows = 0
        
        for row in reader:
            # Used to check for blank spots
            user = (row.get(user_column) or "").strip()
            server = (row.get(server_column) or "").strip()
            
            if not user or not server:
                continue
            
            # Sets automatically remove duplicate memberships.
            server_lists.setdefault(server, set()).add(user)
            valid_rows += 1
            
        if valid_rows == 0:
            raise ValueError("CSV contains no valid membership rows")
    return server_lists