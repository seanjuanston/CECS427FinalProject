"""Command-line tests for main.py, run as a real subprocess (owner: Steven)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SMALL_CSV = "data/sample_small.csv"

EXPECTED_ALICE = """\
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
"""


def run(*args: str) -> subprocess.CompletedProcess:
    """Run main.py from the project root and capture its output."""
    return subprocess.run(
        [sys.executable, "main.py", *args],
        cwd=ROOT, capture_output=True, text=True, timeout=120,
    )


def test_alice_exits_0_and_prints_bob():
    result = run("--data", SMALL_CSV, "--user", "alice")
    assert result.returncode == 0
    assert "bob" in result.stdout


def test_alice_output_matches_section_5():
    result = run("--data", SMALL_CSV, "--user", "alice", "--communities")
    assert result.returncode == 0
    assert result.stdout == EXPECTED_ALICE


def test_plot_saves_both_pngs(tmp_path):
    result = run("--data", SMALL_CSV, "--user", "alice", "--plot", "--out-dir", str(tmp_path))
    assert result.returncode == 0
    for name in ("alice_ego.png", "alice_rankings.png"):
        assert (tmp_path / name).stat().st_size > 0
    assert "Saved:" in result.stdout


def test_unknown_user_exits_1_and_suggests_list_users():
    result = run("--data", SMALL_CSV, "--user", "zoe")
    assert result.returncode == 1
    assert "--list-users" in result.stderr


def test_missing_file_exits_1():
    result = run("--data", "data/does_not_exist.csv", "--user", "alice")
    assert result.returncode == 1
    assert "not found" in result.stderr
    assert "Traceback" not in result.stderr


def test_bad_csv_exits_1(tmp_path):
    bad = tmp_path / "bad.csv"
    bad.write_text("name,channel\nalice,CECS427\n")
    result = run("--data", str(bad), "--user", "alice")
    assert result.returncode == 1
    assert "Traceback" not in result.stderr


def test_top_k_0_exits_1():
    result = run("--data", SMALL_CSV, "--user", "alice", "--top-k", "0")
    assert result.returncode == 1


def test_no_overlap_user_exits_0_with_message():
    result = run("--data", SMALL_CSV, "--user", "ivan")
    assert result.returncode == 0
    assert "shares no servers" in result.stdout


def test_list_users_without_user():
    result = run("--data", SMALL_CSV, "--list-users")
    assert result.returncode == 0
    assert result.stdout.split() == ["alice", "bob", "carol", "dave", "eve",
                                     "frank", "grace", "henry", "ivan"]


def test_top_k_limits_rows():
    result = run("--data", SMALL_CSV, "--user", "alice", "--top-k", "2")
    assert result.returncode == 0
    assert "carol" in result.stdout
    assert "grace" not in result.stdout


def test_metric_jaccard_ranks_henry_fourth():
    result = run("--data", SMALL_CSV, "--user", "alice", "--metric", "jaccard")
    assert result.returncode == 0
    lines = [line.split() for line in result.stdout.splitlines() if line[:1].isdigit()]
    assert [line[1] for line in lines] == ["bob", "carol", "grace", "henry", "dave", "eve"]


def test_metric_shared():
    result = run("--data", SMALL_CSV, "--user", "alice", "--metric", "shared", "--top-k", "3")
    assert result.returncode == 0
    lines = [line.split() for line in result.stdout.splitlines() if line[:1].isdigit()]
    assert lines == [["1", "bob", "3"], ["2", "carol", "2"], ["3", "grace", "2"]]