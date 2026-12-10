"""Pytest configuration ensuring headless Matplotlib rendering."""

from __future__ import annotations

import os

os.environ.setdefault("MPLBACKEND", "Agg")
