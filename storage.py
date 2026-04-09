"""Persistence helpers for autosaving by student name."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict


DATA_DIR = Path(__file__).resolve().parent / "data"


def _safe_name(name: str) -> str:
    trimmed = name.strip().lower()
    safe = re.sub(r"[^a-z0-9]+", "_", trimmed).strip("_")
    return safe or "student"


def profile_path(student_name: str) -> Path:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    return DATA_DIR / f"{_safe_name(student_name)}.json"


def load_profile(student_name: str) -> Dict[str, Any]:
    path = profile_path(student_name)
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_profile(student_name: str, payload: Dict[str, Any]) -> None:
    path = profile_path(student_name)
    with path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
