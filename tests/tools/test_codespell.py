"""Check spelling in notebook code with codespell."""

import json
from pathlib import Path

import pytest
from _pytest.capture import CaptureFixture

from nbqa.__main__ import main


@pytest.mark.parametrize("misspelled_source", [False, True])
def test_codespell_checks_only_code_cells(
    tmp_path: Path, capsys: CaptureFixture[str], *, misspelled_source: bool
) -> None:
    """Check a spelling mistake in code while ignoring saved output."""
    source_typo = "rec" + "ieve"
    output_typo = "t" + "eh"
    word = source_typo if misspelled_source else "receive"
    notebook = {
        "cells": [
            {
                "cell_type": "code",
                "execution_count": 1,
                "id": "spell-check",
                "metadata": {},
                "outputs": [
                    {"name": "stdout", "output_type": "stream", "text": [output_typo]}
                ],
                "source": [f"{word} = 42\n"],
            }
        ],
        "metadata": {"language_info": {"name": "python"}},
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    path = tmp_path / "spelling.ipynb"
    original = json.dumps(notebook)
    path.write_text(original, encoding="utf-8")

    assert main(["codespell", str(path)]) == (65 if misspelled_source else 0)
    out, err = capsys.readouterr()
    assert err == ""
    if misspelled_source:
        assert f"spelling.ipynb:cell_1:1: {source_typo} ==> receive" in out
    else:
        assert out == ""
    assert path.read_text(encoding="utf-8") == original
