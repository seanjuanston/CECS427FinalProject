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
        Value: Array of Users in the Server
    '''
    
    # Init Values
    file_path = Path(__file__).parent / path
    server_lists = {}
    with open(file_path, mode='r',newline='', encoding='utf-8') as file:
        reader=csv.reader(file)
        header = next(reader)
        for row in reader:
            if row[1] not in server_lists:
                server_set = set()
                server_set.add(row[0])
                server_lists[row[1]] = server_set 
            else:
                server_lists[row[1]].add(row[0])
    return server_lists

'''
if __name__=="__main__":
    lists = data_loader("../data/user_server_info.csv")
    for row in lists:
        print(row, ":")
        for user in lists[row]:
            print(user)
'''