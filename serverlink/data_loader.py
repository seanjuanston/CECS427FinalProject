import csv
from pathlib import Path

def data_loader(path: str) -> dict[str, set[str]]:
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
            #print(row)
            #print(row[1])
    return server_lists

'''
if __name__=="__main__":
    lists = data_loader("../data/user_server_info.csv")
    for row in lists:
        print(row, ":")
        for user in lists[row]:
            print(user)
'''