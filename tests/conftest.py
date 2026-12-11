"""Shared test data (owner: Steven).

SMALL is the hand-checked dataset from Section 5 of the team instructions and
matches data/sample_small.csv. Fixtures return fresh copies so a test can
never change the data another test sees.
"""

from __future__ import annotations

import copy
from pathlib import Path

import pytest

from serverlink.graph_builder import build_bipartite_graph

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

SMALL = {
    "CECS427": {"alice", "bob", "carol", "dave", "grace"},
    "CECS491": {"alice", "bob", "carol", "grace"},
    "MATH380": {"alice", "bob", "eve", "henry"},
    "GAMING": {"carol", "dave", "eve", "frank"},
    "CLUB_ACM": {"grace"},
    "CLUB_CHESS": {"grace"},
    "CLUB_ESPORTS": {"grace"},
    "CLUB_ROBOTICS": {"ivan"},
}


@pytest.fixture
def small_servers():
    """A fresh copy of SMALL (server -> set of members)."""
    return copy.deepcopy(SMALL)


@pytest.fixture
def small_graph():
    """The bipartite graph built from SMALL."""
    return build_bipartite_graph(copy.deepcopy(SMALL))