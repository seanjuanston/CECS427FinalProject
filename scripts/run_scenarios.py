"""Run the 7 test scenarios from Section 8 and record the results.

Owner: Jesus

Usage (from the project root):
    python scripts/run_scenarios.py

Writes output/scenario_results.md with each scenario's input, top results,
and PASS/FAIL. Exits 0 if every scenario passes, 1 otherwise.
"""

from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))  # so "import main" and "import serverlink" work

import main as cli  # noqa: E402
from serverlink.communities import detect_communities  # noqa: E402
from serverlink.data_generator import generate_memberships, write_csv  # noqa: E402
from serverlink.data_loader import load_memberships  # noqa: E402
from serverlink.graph_builder import build_bipartite_graph, project_users  # noqa: E402
from serverlink.server_finder import servers_by_user  # noqa: E402

SMALL = "data/sample_small.csv"
MEDIUM = "data/sample_medium.csv"
MALFORMED = "data/sample_malformed.csv"

EXPECTED_TABLE = [
    "1     bob     3       1.000    1             0",
    "2     carol   2       0.500    2             0",
    "3     grace   2       0.333    3             0",
    "4     dave    1       0.250    5             -1",
    "5     eve     1       0.250    6             -1",
    "6     henry   1       0.333    4             +2",
]


def run_cli(*args: str) -> tuple[int, str, str]:
    """Run main.main() in-process and capture its exit code, stdout, and stderr."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main(list(args))
    return code, out.getvalue(), err.getvalue()


def table_rows(stdout: str) -> list[str]:
    """Lines of the ranking table (they start with the rank number)."""
    return [line for line in stdout.splitlines() if line[:1].isdigit()]


def changes(stdout: str) -> dict[str, str]:
    """user -> rank change, read from a --metric both table."""
    return {line.split()[1]: line.split()[-1] for line in table_rows(stdout)}


def major(user_servers: set[str]) -> str:
    """A user's major is the prefix of most of their course servers (e.g. CS)."""
    prefixes = Counter(s.split("_")[0] for s in user_servers if not s.startswith("CLUB"))
    return prefixes.most_common(1)[0][0] if prefixes else ""


def scenario_1():
    code, out, _ = run_cli("--data", SMALL, "--user", "alice")
    ok = code == 0 and table_rows(out) == EXPECTED_TABLE
    return "--data data/sample_small.csv --user alice", "Matches Section 5 table", \
        ", ".join(line.split()[1] for line in table_rows(out)), ok


def scenario_2():
    code, out, _ = run_cli("--data", SMALL, "--user", "alice", "--metric", "both")
    c = changes(out)
    ok = code == 0 and c.get("henry") == "+2" and c.get("dave") == "-1" and c.get("eve") == "-1"
    return "--data data/sample_small.csv --user alice --metric both", \
        "henry +2; dave and eve -1", \
        f"henry {c.get('henry')}, dave {c.get('dave')}, eve {c.get('eve')}", ok


def scenario_3():
    with tempfile.TemporaryDirectory() as tmp:
        code, out, _ = run_cli("--data", MEDIUM, "--user", "user001", "--plot",
                               "--communities", "--out-dir", tmp)
        pngs = all((Path(tmp) / f"user001_{n}.png").stat().st_size > 0 for n in ("ego", "rankings"))
    by_user = servers_by_user(load_memberships(str(ROOT / MEDIUM)))
    top = [line.split()[1] for line in table_rows(out)][:5]
    same = sum(major(by_user[u]) == major(by_user["user001"]) for u in top)
    ok = code == 0 and pngs and "Suggested study group:" in out and same > len(top) / 2
    return "--data data/sample_medium.csv --user user001 --plot --communities", \
        "Mostly same-major users; PNGs saved; group printed", \
        f"top 5: {', '.join(top)} ({same}/5 same major); PNGs saved: {pngs}", ok


def scenario_4():
    code, out, _ = run_cli("--data", SMALL, "--user", "ivan")
    ok = code == 0 and "shares no servers" in out
    return "--data data/sample_small.csv --user ivan", "Clear 'shares no servers' message; exit 0", \
        f"exit {code}: {out.strip().splitlines()[-1]}", ok


def scenario_5():
    code, _, err = run_cli("--data", SMALL, "--user", "zoe")
    ok = code == 1 and "--list-users" in err
    return "--data data/sample_small.csv --user zoe", "Friendly error suggesting --list-users; exit 1", \
        f"exit {code}: {err.strip()}", ok


def scenario_6():
    code, out, _ = run_cli("--data", MALFORMED, "--user", "alice")
    ok = code == 0 and table_rows(out) == EXPECTED_TABLE
    return "--data data/sample_malformed.csv --user alice", "Same result as scenario 1", \
        ", ".join(line.split()[1] for line in table_rows(out)), ok


def scenario_7():
    with tempfile.TemporaryDirectory() as tmp:
        csv_path = str(Path(tmp) / "scale.csv")
        write_csv(generate_memberships(1000, 100, seed=1), csv_path)
        start = time.perf_counter()
        code, out, _ = run_cli("--data", csv_path, "--user", "user001")
        ranking_time = time.perf_counter() - start

        # Community detection is timed separately (it is the slowest step).
        start = time.perf_counter()
        detect_communities(project_users(build_bipartite_graph(load_memberships(csv_path))))
        community_time = time.perf_counter() - start
    ok = code == 0 and bool(table_rows(out)) and ranking_time < 5
    return "Generator: 1000 users, 100 servers, seed 1; --user user001", "Completes in under 5 seconds", \
        f"ranking run {ranking_time:.2f} s; community detection {community_time:.2f} s", ok


SCENARIOS = [
    ("Typical user", scenario_1),
    ("Jaccard re-ranks", scenario_2),
    ("Realistic data", scenario_3),
    ("No overlap", scenario_4),
    ("Unknown user", scenario_5),
    ("Messy input", scenario_6),
    ("Scale", scenario_7),
]


def main() -> int:
    lines = [
        "# Scenario results",
        "",
        "Generated by `python scripts/run_scenarios.py`.",
        "",
        "| # | Scenario | Input | Expected | Result | Status |",
        "|---|---|---|---|---|---|",
    ]
    passed = 0
    for number, (name, scenario) in enumerate(SCENARIOS, start=1):
        try:
            given, expected, result, ok = scenario()
        except Exception as exc:  # report the crash instead of stopping the run
            given, expected, result, ok = "-", "-", f"crashed: {exc!r}", False
        passed += ok
        status = "PASS" if ok else "FAIL"
        print(f"{number}. {name}: {status} ({result})")
        lines.append(f"| {number} | {name} | `{given}` | {expected} | {result} | {status} |")

    lines += ["", f"**{passed}/{len(SCENARIOS)} scenarios passed.**", ""]
    out_path = ROOT / "output" / "scenario_results.md"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n{passed}/{len(SCENARIOS)} scenarios passed. Saved: output/scenario_results.md")
    return 0 if passed == len(SCENARIOS) else 1


if __name__ == "__main__":
    sys.exit(main())