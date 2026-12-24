"""Put the project package and vendor on sys.path, so tests run with plain
``python -m pytest tests`` from the project folder (nothing is pip-installed)."""

import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(PROJECT / "vendor"))
