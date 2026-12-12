# ServerLink

Finding your closest classmates through shared class servers. CECS 427 Dynamic Networks group project.

## Contents

1. [Project Overview](#project-overview)
2. [Network Model](#network-model)
3. [Installation](#installation)
4. [Running the App](#running-the-app)
5. [Sample Data](#sample-data)
6. [Example Output](#example-output)
7. [Testing](#testing)
8. [Project Structure](#project-structure)
9. [Team Contributions](#team-contributions)
10. [Citations & AI Disclosure](#citations--ai-disclosure)

---

## Project Overview

Students join many class and club servers. The classmates who share the most servers with you are your strongest academic ties and the most likely study partners. ServerLink reads server membership data, takes a selected user, and ranks the users who overlap with that user the most. It ranks by raw shared server count and by Jaccard similarity, shows how the two rankings differ, suggests a study group through community detection, and saves pictures of the user's network neighborhood.

---

## Network Model

ServerLink models membership data as a **bipartite affiliation network** and then projects it onto users.

### Nodes

| Type | Node id | Attributes | Example |
|------|---------|------------|---------|
| User | `u:<name>` | `bipartite=0`, `kind="user"`, `label=<name>` | `u:alice` |
| Server | `s:<name>` | `bipartite=1`, `kind="server"`, `label=<name>` | `s:CECS427` |

The `u:` and `s:` prefixes keep the two node sets separate, so a user and a server that happen to share a name never collide.

### Edges

An undirected edge `u:A — s:X` means *user A is a member of server X*. There is one edge per membership row in the CSV. Edges only ever join a user to a server, so the graph is bipartite. `graph_summary` confirms this with `networkx.algorithms.bipartite.is_bipartite`.

### Basic measures

| Measure | Formula | SMALL dataset |
|---------|---------|---------------|
| Nodes *n* | users + servers | 9 + 8 = 17 |
| Edges *m* | memberships | 21 |
| Density | 2*m* / *n*(*n* − 1) | 42 / 272 ≈ **0.154** |
| User degree | number of servers a user is in | alice = 3, grace = 5 |
| Server degree | number of members | CECS427 = 5 |
| Average user degree | *m* / users | 21 / 9 ≈ 2.33 |
| Average server degree | *m* / servers | 21 / 8 ≈ 2.63 |

Density is computed by `nx.density` over all 17 nodes, which is the value the CLI prints.

### User projection

`project_users` collapses the bipartite graph into a **weighted user–user graph** with `bipartite.weighted_projected_graph`:

- Two users are linked if they share at least one server.
- Edge weight = number of shared servers = |N(A) ∩ N(B)|, where N(X) is the set of servers user X belongs to.
- Nodes are relabeled to plain names such as `alice`.
- Users who share no server with anyone stay in the graph with degree 0. In SMALL, `ivan` is the only such user.

For SMALL the projection has 9 nodes and 20 edges, and weight(alice, bob) = 3.

**What the projection loses:** it keeps how many servers two users share but not which ones, and a large server turns into a dense clique of weight 1 edges. That is why the ranking algorithm walks the bipartite graph directly.

### Overlap measures used by the app

| Measure | Formula | Computed in |
|---------|---------|-------------|
| Shared servers, i.e. neighborhood overlap | \|N(A) ∩ N(B)\| via a 2 hop walk user → server → user | `connector.py` |
| Jaccard similarity | \|N(A) ∩ N(B)\| / \|N(A) ∪ N(B)\| | `similarity.py` |

### Communities

`detect_communities` runs greedy modularity maximization (Clauset, Newman & Moore, 2004) on the weighted projection with `weight="weight"`. Modularity *Q* compares the weight inside communities to what a random graph with the same degrees would have; a higher *Q* means tighter groups. Communities are returned largest first, ties broken alphabetically, and each isolated user is a community of one. The community containing the selected user is the **suggested study group**.

For SMALL: `{alice, bob, carol, grace}`, `{dave, eve, frank, henry}`, `{ivan}`.

### CECS 427 concepts

Bipartite and affiliation networks, projection, degree and density, neighborhood overlap, Jaccard similarity, tie strength, focal closure, homophily, and modularity based community detection.

---

## Installation

Requires Python 3.10 or newer.

1. Clone the repository and go to the project folder:

```bash
git clone https://github.com/seanjuanston/CECS427FinalProject.git
cd CECS427FinalProject
```

2. Create a virtual environment:

```bash
# macOS / Linux
python3 -m venv .venv
# Windows
python -m venv .venv
```

3. Activate it:

```bash
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate
```

4. Install the required packages:

```bash
python -m pip install -r requirements.txt
```

If PowerShell will not activate the venv, skip step 3 and run the venv's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Dependencies, from `requirements.txt`:

```
networkx>=3.0
matplotlib>=3.7
pytest>=7.0
```

---

## Running the App

```text
python main.py --data FILE --user NAME [--top-k K] [--metric shared|jaccard|both]
               [--plot] [--communities] [--list-users] [--out-dir output]
```

Example (replace `FILE` and `NAME`; options in `[ ]` are optional):

```bash
python main.py --data data/sample_small.csv --user alice --plot --communities
```

`--plot` saves the images to `output/` (it does not open them). To view them:

macOS:
```bash
open output/alice_ego.png output/alice_rankings.png
```

Windows (PowerShell):
```bash
start output/alice_ego.png; start output/alice_rankings.png
```

Linux:
```bash
xdg-open output/alice_ego.png; xdg-open output/alice_rankings.png
```

Or open the `output/` folder and double-click the files.

| Flag | Meaning | Example |
|------|---------|---------|
| `--data` | Membership CSV to load | `--data data/sample_small.csv` |
| `--user` | Selected user to rank against | `--user alice` |
| `--top-k` | Number of results, at least 1 (default: all) | `--top-k 3` |
| `--metric` | `shared`, `jaccard`, or `both` | `--metric both` |
| `--plot` | Save ego network and ranking PNGs | `--plot` |
| `--communities` | Print the suggested study group | `--communities` |
| `--list-users` | Print every user in the data (no `--user` needed) | `--list-users` |
| `--out-dir` | Folder for PNGs, default `output` | `--out-dir output` |

Exit code 0 on success. Exit code 1 with a one line message for a missing file, a bad CSV, an unknown user, or `--top-k` below 1. A user with no overlaps gets a clear message and exit code 0.

---

## Sample Data

All data is synthetic and created by the team. Format: CSV with header `user,server`, one row per membership.

| File | Contents |
|------|----------|
| `data/sample_small.csv` | The 21 hand checked memberships of the SMALL fixture: 9 users, 8 servers |
| `data/sample_medium.csv` | 60 users, 15 servers, generated with seed 427 |
| `data/sample_malformed.csv` | SMALL plus blank lines, duplicates, padded names, and a row with an empty server |

Regenerate the medium file:

```bash
python -m serverlink.data_generator --users 60 --servers 15 --seed 427 --out data/sample_medium.csv
```

---

## Example Output

```bash
python main.py --data data/sample_small.csv --user alice --plot --communities
```

```
Network: 9 users, 8 servers, 21 memberships | density 0.154 | bipartite: True
alice is in 3 servers: CECS427, CECS491, MATH380

Rank User     Shared Jaccard Jaccard rank Change
1     bob     3       1.000    1             0
2     carol   2       0.500    2             0
3     grace   2       0.333    3             0
4     dave    1       0.250    5             -1
5     eve     1       0.250    6             -1
6     henry   1       0.333    4             +2
Suggested study group: alice, bob, carol, grace
Saved: output/alice_ego.png, output/alice_rankings.png
```

![Ego network of alice](output/alice_ego.png)
![Rankings for alice](output/alice_rankings.png)

---

## Testing

All tests use pytest. Most use the hand-checked SMALL dataset (the same data as `data/sample_small.csv`); the rest use the other sample files or small temporary files.

Run every test from the project root with the virtual environment active:

```bash
python -m pytest -q
```

Run one module's tests, for example:

```bash
python -m pytest -q tests/test_similarity.py
```

Run the seven end-to-end scenarios (typical user, Jaccard re-ranking, realistic data, no overlap, unknown user, messy input, scale). Results are written to `output/scenario_results.md`:

```bash
python scripts/run_scenarios.py
```

There is one test file per module in `tests/`. Expected values (for example alice's shared counts and Jaccard scores) were worked out by hand first, then checked by the tests.
There are 93 tests across 10 test files in `tests/`, one per module plus `test_cli.py` and `test_integration.py`. Expected values (for example alice's shared counts and Jaccard scores) were worked out by hand first, then checked by the tests.

---

## Project Structure

```
CECS427FinalProject/             repo root
├── README.md                    this file
├── requirements.txt             networkx, matplotlib, pytest
├── .gitignore                   venv, __pycache__, output/*.png
├── pytest.ini                   pytest settings
├── main.py                      CLI entry point: parses flags and runs the pipeline
├── serverlink/
│   ├── __init__.py
│   ├── data_loader.py           load_memberships: CSV → {server: set(users)}
│   ├── server_finder.py         all_users, filter_servers, servers_by_user
│   ├── data_generator.py        seeded synthetic membership generator and CLI
│   ├── graph_builder.py         bipartite graph, graph_summary, user projection
│   ├── communities.py           greedy modularity communities, community_of
│   ├── connector.py             main algorithm: 2 hop shared server counts, rank_users
│   ├── similarity.py            Jaccard scores, shared vs Jaccard rank comparison
│   └── visualize.py             ego network and ranking bar chart PNGs
├── data/
│   ├── sample_small.csv         hand checked SMALL dataset
│   ├── sample_medium.csv        60 users, 15 servers, seed 427
│   ├── sample_malformed.csv     messy copy of SMALL for loader tests
│   └── user_server_info.csv     extra sample data used by connector tests
├── scripts/
│   ├── run_scenarios.py         runs the 7 test scenarios
│   └── demo_connector.py        small demo of the connector functions
├── tests/
│   ├── conftest.py              SMALL fixture
│   └── test_*.py                one test file per module, plus test_cli and test_integration
├── output/                      generated PNGs and scenario_results.md
└── docs/
    ├── demo_script.md           live demo steps
    └── sources.md               sources and AI use log
```

### Data flow

```
CSV ──load_memberships──▶ servers {server: set(users)}
                              │
         ┌────────────────────┼──────────────────────┐
         ▼                    ▼                      ▼
 filter_servers      build_bipartite_graph ──▶ G (users + servers)
 (user's servers)             │
                              ├── graph_summary ──▶ nodes, edges, density, bipartite check
                              ├── shared_server_counts(G, user) ──▶ counts ──rank_users──▶ top k
                              ├── jaccard_scores(G, user) ──▶ compare_rankings ──▶ table rows
                              ├── project_users ──▶ P ──detect_communities──▶ study group
                              └── plot_ego_network / plot_rankings ──▶ output/*.png
```

Every module works from the same `servers` dictionary or from the graph `G` built from it, so modules can be built and tested independently against the SMALL fixture.

---

## Team Contributions

| Member | Contribution | Files owned |
|--------|--------------|-------------|
| Steven | CSV loader, command line app, repository setup, integration lead | `data_loader.py`, `main.py`, `requirements.txt`, `.gitignore`, `test_data_loader.py`, `test_cli.py` |
| Jesus | Server filter, data generator, sample datasets, scenario runner | `server_finder.py`, `data_generator.py`, `data/*.csv`, `scripts/run_scenarios.py`, `test_server_finder.py`, `test_data_generator.py` |
| Jason | Bipartite graph builder, user projection, community detection, README assembly, concept glossary | `graph_builder.py`, `communities.py`, `test_graph_builder.py`, `test_communities.py`, `README.md` |
| Sean | Visualizations, live demo, slide deck, backup video | `visualize.py`, `test_visualize.py`, `docs/demo_script.md`, slide deck |
| Jesse | Shared server ranking main algorithm, integration test, report assembly | `connector.py`, `test_connector.py`, `test_integration.py` |
| Alexander | Jaccard similarity and rank comparison; repository cleanup to match the planned layout; integration fixes so all modules work together (Section 5 CLI output and exit codes, graph-based connector, `load_memberships`, Python 3.9 compatibility); added the shared test fixture, CLI tests, integration tests, and scenario runner; clean-machine check; citations and references; README fixes; final checklist and submission | `similarity.py`, `test_similarity.py`, `docs/sources.md`, `pytest.ini`; integration changes to `main.py`, `connector.py`, `data_loader.py`, `conftest.py`, `test_cli.py`, `test_integration.py`, `run_scenarios.py`, project report |

---

## Citations & AI Disclosure

**Libraries:** NetworkX (Hagberg, Schult & Swart, 2008) for the bipartite graph, projection, and community detection; Matplotlib (Hunter, 2007) for plots; pytest for testing.

**Algorithms and concepts:** neighborhood overlap and affiliation networks from Easley & Kleinberg (2010) and CECS 427 lecture notes; Jaccard similarity (Jaccard, 1901); greedy modularity communities (Clauset, Newman & Moore, 2004).

**Data:** all datasets in `data/` are synthetic and were created by the team with a seeded generator. They contain no real student data.

**AI disclosure:** Claude (Anthropic) was used to help draft and construct the full team member instructions and used for documenting work, such as through the sources.md file. The full list of tools and what each member used them for is in `docs/sources.md`. Everything else is the team's own work. Commit history shows each member's contribution.
