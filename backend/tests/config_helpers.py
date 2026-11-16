"""Helpers for the config tests (W1-S0-06). Temporary folders are left for the OS to clear."""

import json
import shutil
import uuid
from collections.abc import Callable
from pathlib import Path
from typing import Any

REAL_CONFIG_DIR = Path(__file__).resolve().parents[2] / "config"


def copy_config(tmp_path: Path) -> Path:
    """A fresh copy of the real config/ inside a pytest temporary folder."""
    target = tmp_path / "config"
    shutil.copytree(REAL_CONFIG_DIR, target)
    return target


def edit(config_dir: Path, file: str, change: Callable[[Any], None]) -> None:
    path = config_dir / file
    data = json.loads(path.read_text(encoding="utf-8"))
    change(data)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def neutral_name() -> str:
    """A neutral value created at run time, so no product name is ever written in a test."""
    return "Name" + uuid.uuid4().hex[:8]
