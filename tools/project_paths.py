"""Paths for the archived Episode 001 rebuild."""
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CASE = REPO / "episodes" / "001-solo-creator"
BUILD = REPO / ".build"
BUILD.mkdir(exist_ok=True)
