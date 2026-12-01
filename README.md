# ServerLink

Finding your closest classmates through shared class servers. CECS 427 Dynamic Networks group project.

> **Assembly status, Jason.** Sections follow the Section 9 order. Sections marked **DRAFT** were pre-filled from the team guide so nothing is missing; each owner should replace or confirm their text in their own PR to `docs/readme`. Run every command below against `main` before the final merge.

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

*Owner: Jesse. **DRAFT**, replace with final text.*

Students join many class and club servers. The classmates who share the most servers with you are your strongest academic ties and the most likely study partners. ServerLink reads server membership data, takes a selected user, and ranks the users who overlap with that user the most. It ranks by raw shared server count and by Jaccard similarity, shows how the two rankings differ, suggests a study group through community detection, and saves pictures of the user's network neighborhood.

---

## Network Model

*Owner: Jason.*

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

*Owner: Steven. **DRAFT**, replace with final text.*

Requires Python 3.10 or newer.

```bash
git clone https://github.com/<team>/serverlink.git
cd serverlink
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Dependencies, from `requirements.txt`:

```
networkx>=3.0
matplotlib>=3.7
pytest>=7.0
```

---

## Running the App

*Owner: Steven. **DRAFT**, replace with final text.*

```bash
python main.py --data FILE --user NAME [--top-k 5] [--metric shared|jaccard|both]
               [--plot] [--communities] [--list-users] [--out-dir output]
```

| Flag | Meaning | Example |
|------|---------|---------|
| `--data` | Membership CSV to load | `--data data/sample_small.csv` |
| `--user` | Selected user to rank against | `--user alice` |
| `--top-k` | Number of results, at least 1, default 5 | `--top-k 3` |
| `--metric` | `shared`, `jaccard`, or `both` | `--metric both` |
| `--plot` | Save ego network and ranking PNGs | `--plot` |
| `--communities` | Print the suggested study group | `--communities` |
| `--list-users` | Print every user in the data | `--list-users` |
| `--out-dir` | Folder for PNGs, default `output` | `--out-dir output` |

Exit code 0 on success. Exit code 1 with a one line message for a missing file, a bad CSV, an unknown user, or `--top-k` below 1. A user with no overlaps gets a clear message and exit code 0.

---

## Sample Data

*Owner: Jesus. **DRAFT**, replace with final text.*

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

*Owner: Sean. **DRAFT**, replace with final text and images.*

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

*Owner: Alex. **DRAFT**, replace with final text.*

```bash
pytest -q                          # all unit and integration tests
python scripts/run_scenarios.py    # 7 scenarios, writes output/scenario_results.md
```

| # | Scenario | Input | Expected |
|---|----------|-------|----------|
| 1 | Typical user | `--data data/sample_small.csv --user alice` | Matches the Example Output table |
| 2 | Jaccard re-ranks | same, `--metric both` | henry +2; dave and eve −1 |
| 3 | Realistic data | `--data data/sample_medium.csv --user user001 --plot --communities` | Mostly same major users; PNGs saved; group printed |
| 4 | No overlap | `--user ivan` | Clear "shares no servers" message; exit 0 |
| 5 | Unknown user | `--user zoe` | Friendly error suggesting `--list-users`; exit 1 |
| 6 | Messy input | `--data data/sample_malformed.csv --user alice` | Same result as scenario 1 |
| 7 | Scale | Generator: 1000 users, 100 servers, seed 1 | Completes in under 5 seconds |

---

## Project Structure

*Owner: Jason.*

```
serverlink/                      repo root
├── README.md                    this file
├── requirements.txt             networkx, matplotlib, pytest
├── .gitignore                   venv, __pycache__, output/*.png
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
│   └── sample_malformed.csv     messy copy of SMALL for loader tests
├── scripts/
│   └── run_scenarios.py         runs the 7 test scenarios
├── tests/
│   ├── conftest.py              SMALL fixture
│   └── test_*.py                one test file per module, plus test_cli and test_integration
├── output/                      generated PNGs and scenario_results.md
└── docs/
    ├── report.pdf               2 page report
    ├── slides.pdf               presentation deck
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

*Each member confirms their own line.*

| Member | Contribution | Files owned |
|--------|--------------|-------------|
| Steven | CSV loader, command line app, repository setup, integration lead | `data_loader.py`, `main.py`, `requirements.txt`, `.gitignore`, `test_data_loader.py`, `test_cli.py` |
| Jesus | Server filter, data generator, sample datasets, scenario runner | `server_finder.py`, `data_generator.py`, `data/*.csv`, `scripts/run_scenarios.py`, `test_server_finder.py`, `test_data_generator.py` |
| Jason | Bipartite graph builder, user projection, community detection, README assembly, concept glossary | `graph_builder.py`, `communities.py`, `test_graph_builder.py`, `test_communities.py`, `README.md` |
| Sean | Visualizations, live demo, slide deck, backup video | `visualize.py`, `test_visualize.py`, `docs/slides.pdf`, `docs/demo_script.md` |
| Jesse | Shared server ranking main algorithm, integration test, report assembly | `connector.py`, `test_connector.py`, `test_integration.py`, `docs/report.pdf` |
| Alex | Jaccard similarity, citations, clean machine check, final checklist | `similarity.py`, `test_similarity.py`, `docs/sources.md` |

---

## Citations & AI Disclosure

*Owner: Alex. **DRAFT**, replace with final text from `docs/sources.md`.*

- Hagberg, A. A., Schult, D. A., & Swart, P. J. (2008). Exploring network structure, dynamics, and function using NetworkX. *Proceedings of the 7th Python in Science Conference*, 11–15.
- Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering, 9*(3), 90–95.
- pytest documentation. https://docs.pytest.org/
- Clauset, A., Newman, M. E. J., & Moore, C. (2004). Finding community structure in very large networks. *Physical Review E, 70*(6), 066111.
- Course textbook and CECS 427 lecture notes on affiliation networks and neighborhood overlap.

All datasets are synthetic and were created by the team. AI tools used by any member are listed with their purpose in `docs/sources.md`.
