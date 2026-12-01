import argparse

from serverlink.data_loader import data_loader

def main():
    parser = argparse.ArgumentParser()
    
    # Required
    parser.add_argument("--data", required= True)
    parser.add_argument("--user", required= True)
    
    #Put the Other Args here.
    
    # Compile Args
    args = parser.parse_args()
    lists = data_loader(args.data)
    for row in lists:
        print(row, ":")
        for user in lists[row]:
            print(user)
    
if __name__ == "__main__":
    main()