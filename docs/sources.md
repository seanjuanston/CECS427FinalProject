# Sources Log

Maintained by Alexander. Every library, paper, tutorial, forum answer, and AI tool used by
any team member, with what it was used for. **Teammates: send Alexander anything you used
that isn't listed here.**

## Libraries

| Source | Version | Used by | Used for |
|---|---|---|---|
| Python | 3.10+ (3.9 also works) | Everyone | Language for the whole app |
| NetworkX (Hagberg, Schult & Swart, 2008) | ≥ 3.0 | Jason, Jesse, Alexander | Bipartite graph, `is_bipartite`, `density`, weighted projection, greedy modularity communities |
| Matplotlib (Hunter, 2007) | ≥ 3.7 | Sean | Ego-network and ranking PNGs |
| pytest | ≥ 7.0 | Everyone | Unit and integration tests |
| Python standard library (`csv`, `argparse`, `random`, `pathlib`) | built in | Steven, Jesus | CSV loading, CLI flags, seeded data generator |

## Papers and course material

| Source | Used by | Used for |
|---|---|---|
| Easley & Kleinberg (2010), *Networks, Crowds, and Markets* / CECS 427 lecture notes | Everyone | Affiliation networks, neighborhood overlap, tie strength, focal closure, homophily |
| Clauset, Newman & Moore (2004) | Jason | Greedy modularity community detection (`greedy_modularity_communities`) |
| Jaccard (1901) | Alexander | Jaccard similarity, \|A ∩ B\| / \|A ∪ B\| |

## Documentation, tutorials, and forum answers

| Source | Used by | Used for |
|---|---|---|
| NetworkX documentation, https://networkx.org/documentation/stable/ | Jason, Alexander | Bipartite algorithms and graph API |
| pytest documentation, https://docs.pytest.org/ | Everyone | Fixtures, `pytest.approx`, `pytest.raises`, `tmp_path` |
| _(add any tutorials or Stack Overflow answers here: link, who, what for)_ | | |
| argparse documentation, https://docs.python.org/3/library/argparse.html | Steven | Command-line flags in `main.py` |
| csv documentation, https://docs.python.org/3/library/csv.html | Steven | Reading the membership CSV in `data_loader.py` |
| GeeksforGeeks, "Reading CSV files in Python", https://www.geeksforgeeks.org/pandas/reading-csv-files-in-python/ | Steven | CSV reading tutorial |
| _(add any other tutorials or Stack Overflow answers here: link, who, what for)_ | | |

## AI tools

| Tool | Used by | Used for |
|---|---|---|
| Claude (Anthropic) | Alexander | Only used in helping to draft and contruct the full team member instructions and used for documenting work, such as through this sources.md file|
| _(add other members' AI use here: tool, who, what for)_ | | |

## Data

The datasets in `data/` are **synthetic**, created by the team (Jesus) with a seeded
generator. They contain no real student data.