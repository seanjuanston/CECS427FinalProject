# Jesse's Connector contribution

Alex has completed the similarity module according to his update. Your piece is to count shared servers, rank the results, and provide those counts to the integration team. His message also asks you (@agua) to review his pull request. That review is separate from writing your Connector.

Use this package instead of the earlier standalone Connector ZIP. This version uses the actual dictionary returned by the project's CSV loader.

## 1. Copy these files into your current project

Open the project folder that contains `main.py`, `serverlink`, and `tests`. Copy the three files below into the matching folders. If you use a Git clone, create your working branch before copying the files.

| File | Action | Purpose |
| --- | --- | --- |
| `serverlink/connector.py` | Replace the empty file from the uploaded ZIP | Count shared servers and rank users |
| `tests/test_connector.py` | Add | 20 test cases for your portion |
| `scripts/demo_connector.py` | Add | Run your portion before main.py integration is finished |

If a teammate has added code to `connector.py` since this ZIP was downloaded, compare the files before replacing it. This package leaves `main.py`, `similarity.py`, `server_finder.py`, and the other teammates' modules unchanged.

## 2. Run it

Open a terminal in the project folder. Use Python 3.10 or newer:

```powershell
python -m pip install -r requirements.txt
python -m pytest -q tests/test_connector.py
python -m scripts.demo_connector --user User1 --top-k 5
```

Expected demo output for the CSV in the uploaded project:

```text
Shared servers with User1:
User12: 2
User6: 2
User11: 1
User14: 1
User15: 1
```

You can select another username from the CSV by changing `User1`. Names are case-sensitive. Ties use normal alphabetical/string order, so `User12` comes before `User6` when their counts match.

For all project tests, run:

```powershell
python -m pytest -q
```

Validation on the uploaded version: 50 passed (30 existing tests and 20 new Connector cases), using Python 3.12. Alex's 13 similarity tests were not in the ZIP, so they are not included in this total. A pytest plugin emitted a deprecation warning; there were no test failures.

## 3. Know what your functions do

```python
from serverlink.connector import shared_server_counts, rank_users

servers = {
    "ServerA": {"Jesse", "Alex", "Sean"},
    "ServerB": {"Jesse", "Alex"},
    "ServerC": {"Sean", "Steven"},
}

counts = shared_server_counts(servers, "Jesse")
# Dictionary contents: {"Alex": 2, "Sean": 1}

ranked = rank_users(counts, top_k=5)
# [("Alex", 2), ("Sean", 1)]
```

`shared_server_counts(servers, user)` accepts the server-to-member-set dictionary from `data_loader`. It visits servers containing the selected user and adds one for each other member. It excludes the selected user and users with zero shared servers. The returned dictionary is not ranked; use `rank_users` for ordered output.

An existing user who shares no servers with others gets `{}`. An unknown user raises `KeyError`, matching the behavior Alex described for his similarity function. The CSV loader already removes duplicate memberships using sets.

`rank_users(counts, top_k=None)` returns `(username, count)` pairs sorted by descending count and then ascending username. `None` returns all results, `0` returns an empty list, and a negative limit raises `ValueError`.

The counter accepts either the complete dictionary or one already filtered to the selected user's servers. It does not depend on the unfinished Server Filter.

## 4. Integration calls for Steven and Sean

For shared-server output, use the existing `memberships`, `args.user`, and `args.top_k` variables:

```python
from serverlink.connector import shared_server_counts, rank_users

counts = shared_server_counts(memberships, args.user)
for user, count in rank_users(counts, args.top_k):
    print(f"{user}: {count}")
```

After Alex's similarity module is available, his announced interface can consume the counts directly:

```python
from serverlink.similarity import jaccard_scores, compare_rankings

jaccard = jaccard_scores(graph, args.user)
rows = compare_rankings(counts, jaccard, top_k=args.top_k)
```

Pass the complete counts dictionary to `compare_rankings`, not only the top shared-count results. Otherwise users who rank better under Jaccard could be excluded. These calls follow Alex's message; his branch source was inaccessible and the uploaded `similarity.py` is empty, so integration with his implementation has not been tested.

## 5. Review Alex's PR

Open the team's PR from `feature/similarity` into `main` and read its changes. Confirm that its tie-break is descending score then ascending username, and check whether it imports `rank_users` with a particular parameter name or return format. This package defines `rank_users(counts, top_k=None)` returning a list of tuples; the exact signature was not included in Alex's message.

On a local copy of that branch with your Connector added, run:

```powershell
python -m pytest -q tests/test_connector.py tests/test_similarity.py
python -m pytest -q
```

His reported example is consistent with the uploaded graph tests: alice's shared-count ranking is bob, carol, grace, dave, eve, henry. Sorting the Jaccard values from his update with alphabetical ties gives bob, carol, grace, henry, dave, eve. Henry moves up two places; dave and eve each move down one. This checks the example, not the unseen implementation. The PR has not been approved or merged here.

## 6. Put your work on GitHub

If you have a Git clone, start from an up-to-date main branch with your current work saved, then create a branch before copying in these files:

```powershell
git switch main
git pull --ff-only
git switch -c feature/connector
```

After copying the files and running the tests:

```powershell
git add serverlink/connector.py tests/test_connector.py scripts/demo_connector.py
git commit -m "Add shared server counts and user ranking"
git push -u origin feature/connector
```

Open a pull request from `feature/connector` into `main`. These commands are for a Git clone; a folder extracted from a ZIP does not contain Git history. If you only have the ZIP, give the three files to the person integrating the project or copy them into your own clone first.

Suggested PR title: **Add shared-server Connector and ranking tests**

Suggested description:

> Adds shared_server_counts to count other users in the selected user's servers and rank_users to order the results by count, with alphabetical ties. Includes a demo script and 20 test cases. All 50 tests in the provided project version pass. Similarity integration still needs checking against Alex's branch.

## Explaining your work

The program treats users and servers as two different node types. Two users are connected through the servers they have in common. Your function counts those shared neighbors, which equals the weight of the edge between those users in the projected user graph. A test verifies that your counts match the existing graph builder's projected weights for every user in the small example.

With S servers, M membership entries across the selected user's servers, and U matching users, counting takes expected O(S + M) time with set membership checks. Ranking takes O(U log U), and the counts use O(U) extra space.
