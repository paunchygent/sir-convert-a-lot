"""Tests for the sudo environment-passing script contract.

Purpose:
    Fail when a repository script passes `--preserve-env=` to sudo again,
    because sudo 1.9.15p5 writes the named variable values to its log.
"""

from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPTS_DIR = REPO_ROOT / "scripts"


def test_no_script_uses_sudo_preserve_env() -> None:
    offending = sorted(
        path.relative_to(REPO_ROOT).as_posix()
        for path in SCRIPTS_DIR.rglob("*")
        if path.is_file()
        and "__pycache__" not in path.parts
        and "--preserve-env=" in path.read_text(encoding="utf-8", errors="ignore")
    )

    assert offending == []
