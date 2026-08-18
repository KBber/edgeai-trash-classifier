"""Tests for src/utils/dataset_split.py — the deterministic split helper
used during the original 245-class data preparation.

Only the pure-Python helpers are tested; no file I/O happens.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import importlib
utils_spec = importlib.util.find_spec("utils.dataset_split")
assert utils_spec is not None, "expected utils.dataset_split to be importable"
