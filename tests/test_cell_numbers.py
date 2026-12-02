"""Test the cell numbers nbQA displays in tool diagnostics."""

import json
import re
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest

from nbqa.__main__ import main

if TYPE_CHECKING:
    from _pytest.capture import CaptureFixture


@pytest.fixture(name="mixed_notebook")
def fixture_mixed_notebook(tmp_path: Path) -> Path:
    """Write a notebook with different cell types and a skipped code cell."""
    loop = "# Iterate through the dictionary.\nfor key in data:\n    value = data[key]"
    cells: list[dict[str, Any]] = [
        {"cell_type": "code", "source": ['data = {"key": 1}'], "metadata": {}},
        {"cell_type": "code", "source": loop.splitlines(keepends=True), "metadata": {}},
        {"cell_type": "markdown", "source": ["Notes"], "metadata": {}},
        {"cell_type": "raw", "source": ["Raw text"], "metadata": {}},
        {
            "cell_type": "code",
            "source": loop.splitlines(keepends=True),
            "metadata": {"tags": ["skip-lint"]},
        },
        {
            "cell_type": "markdown",
            "source": ["Example\n", ">>> 1 + 1\n", "3\n"],
            "metadata": {},
        },
        {"cell_type": "code", "source": loop.splitlines(keepends=True), "metadata": {}},
    ]
    for cell in cells:
        if cell["cell_type"] == "code":
            cell.update(execution_count=None, outputs=[])
    notebook_dir = tmp_path / "notebooks"
    notebook_dir.mkdir()
    notebook = notebook_dir / "mixed.ipynb"
    notebook.write_text(
        json.dumps(
            {"cells": cells, "metadata": {}, "nbformat": 4, "nbformat_minor": 4}
        ),
        encoding="utf-8",
    )
    return notebook


@pytest.mark.parametrize(
    ("setting", "last_cell"), [("default", "4"), ("flag", "7"), ("pyproject", "7")]
)
def test_pylint_cell_numbers(
    mixed_notebook: Path, capsys: "CaptureFixture[str]", setting: str, last_cell: str
) -> None:
    """Report notebook positions when enabled and code cell numbers by default."""
    args = [
        "pylint",
        str(mixed_notebook),
        "--disable=all",
        "--enable=C0206",
        "--score=n",
        "--persistent=n",
        "--nbqa-skip-celltags=skip-lint",
    ]
    if setting == "flag":
        args.append("--nbqa-count-all-cells")
    elif setting == "pyproject":
        mixed_notebook.with_name("pyproject.toml").write_text(
            "[tool.nbqa.count_all_cells]\npylint = true\n", encoding="utf-8"
        )

    original = mixed_notebook.read_bytes()
    assert main(args) == 16
    out, err = capsys.readouterr()
    assert re.findall(r":cell_(\d+):(\d+):\d+: C0206:", out) == [
        ("2", "2"),
        (last_cell, "2"),
    ]
    assert not err
    assert mixed_notebook.read_bytes() == original


@pytest.mark.parametrize(
    ("options", "cell"), [([], 2), (["--nbqa-count-all-cells"], 6)]
)
def test_markdown_cell_numbers(
    mixed_notebook: Path, capsys: "CaptureFixture[str]", options: list[str], cell: int
) -> None:
    """Use the same notebook positions for diagnostics from Markdown tools."""
    assert main(["doctest", str(mixed_notebook), "--nbqa-md", *options]) == 1
    out, err = capsys.readouterr()
    assert f'File "{mixed_notebook}", cell_{cell}:2, in' in out
    assert not err
