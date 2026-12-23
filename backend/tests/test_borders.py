"""An import across a module border fails the check (D-066). Tried on a copy, with one wrong import added."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parent.parent


def check_borders(folder: Path, file: str = "", line: str = "") -> tuple[int, str]:
    shutil.copy(BACKEND / "pyproject.toml", folder)
    shutil.copytree(BACKEND / "src", folder / "src", ignore=shutil.ignore_patterns("__pycache__"))
    if file:
        path = folder / "src/opsagent" / file
        path.write_text((path.read_text() if path.exists() else "") + f"\n{line}\n")
    # PYTHONPATH comes before the installed package, so the copy is what gets checked.
    done = subprocess.run(
        [sys.executable, "-c", "from importlinter.cli import lint_imports_command as run; run()", "--no-cache"],
        cwd=folder,
        env=os.environ | {"PYTHONPATH": str(folder / "src"), "PYTHONIOENCODING": "utf-8"},
        capture_output=True,
        encoding="utf-8",
    )
    return done.returncode, done.stdout + done.stderr


def test_the_code_as_it_is_passes(tmp_path: Path):
    code, output = check_borders(tmp_path)
    assert code == 0, output


@pytest.mark.parametrize(
    ("file", "line", "broken"),
    [
        ("records/__init__.py", "import opsagent.api", "opsagent.records -> opsagent.api"),
        ("settings.py", "import httpx", "opsagent.settings -> httpx"),
        ("new_module.py", "", "new_module"),
    ],
)
def test_an_import_across_a_border_fails(tmp_path: Path, file: str, line: str, broken: str):
    code, output = check_borders(tmp_path, file, line)
    assert code == 1
    assert broken in output
