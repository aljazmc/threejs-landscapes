"""scripts/common.py, imported for the test_* files about it: it needs no
numpy, as long as the project it loads needs none."""
import importlib
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
sys.path.insert(0, str(SCRIPTS))
common = importlib.import_module("common")
