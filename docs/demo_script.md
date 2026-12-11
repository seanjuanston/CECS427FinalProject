> Reads in the csv and lists the available users: about 20 seconds

python3 main.py --data data/sample_small.csv --list-users

> Alice is selected for generation of the network summary: about 55 seconds

python3 main.py --data data/sample_small.csv --user alice --top-k 10 --metric both --plot --communities

> Open generated PNGs and discuss: about 35 seconds

> Open the medium dataset: about 35 seconds

python3 main.py --data data/sample_medium.csv --user user001 --top-k 5 --plot --communities

> Show unknown user response: about 20 seconds

python3 main.py --data data/sample_small.csv --user zoe

> Run automated tests: 35 seconds

pytest -q