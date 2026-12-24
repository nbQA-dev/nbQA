"""Check --nbqa-diff flag."""

import json
import os
from pathlib import Path
from typing import TYPE_CHECKING

from nbqa.__main__ import main

if TYPE_CHECKING:
    from _pytest.capture import CaptureFixture


SPARKLES = "\N{SPARKLES}"
SHORTCAKE = "\N{SHORTCAKE}"
COLLISION = "\N{COLLISION SYMBOL}"
BROKEN_HEART = "\N{BROKEN HEART}"
TESTS_DIR = Path("tests")
TEST_DATA_DIR = TESTS_DIR / "data"

DIRTY_NOTEBOOK = TEST_DATA_DIR / "notebook_for_testing.ipynb"
CLEAN_NOTEBOOK = TEST_DATA_DIR / "clean_notebook.ipynb"


def test_diff_present(capsys: "CaptureFixture") -> None:
    """Test the results on --nbqa-diff on a dirty notebook."""
    main(["black", str(DIRTY_NOTEBOOK), "--nbqa-diff"])
    out, err = capsys.readouterr()
    expected_out = (
        "\x1b[1mCell 2\x1b[0m\n"
        "------\n"
        f"\x1b[1;37m--- {str(DIRTY_NOTEBOOK)}\n"
        f"\x1b[0m\x1b[1;37m+++ {str(DIRTY_NOTEBOOK)}\n"
        "\x1b[0m\x1b[36m@@ -12,8 +12,8 @@\n"
        "\x1b[0m\x1b[31m-    return 'hello {}'.format(name)\n"
        '\x1b[0m\x1b[32m+    return "hello {}".format(name)\n'
        "\x1b[0m\x1b[31m-hello(3)   \n"
        "\x1b[0m\x1b[32m+hello(3)\n"
        "\x1b[0m\n"
        "To apply these changes, remove the `--nbqa-diff` flag\n"
    )
    assert out == expected_out
    assert "1 file reformatted" in err


def test_invalid_syntax_with_nbqa_diff(capsys: "CaptureFixture") -> None:
    """
    Check that using nbqa-diff when there's invalid syntax doesn't have empty output.

    Parameters
    ----------
    capsys
        Pytest fixture to capture stdout and stderr.
    """
    path = os.path.join("tests", "invalid_data", "assignment_to_literal.ipynb")

    main(["black", os.path.abspath(path), "--nbqa-diff", "--nbqa-dont-skip-bad-cells"])

    out, err = capsys.readouterr()
    expected_out = "Notebook(s) would be left unchanged\n"
    assert expected_out == out
    assert "1 file failed to reformat" in err


def test_diff_string_source(tmp_path: Path, capsys: "CaptureFixture") -> None:
    """String and list sources should produce the same diff without rewriting the file."""
    path = tmp_path / "example.ipynb"
    notebook = json.loads(DIRTY_NOTEBOOK.read_text(encoding="utf-8"))
    diffs = []
    for as_string in (False, True):
        if as_string:
            for cell in notebook["cells"]:
                cell["source"] = "".join(cell["source"])
        original = json.dumps(notebook)
        path.write_text(original, encoding="utf-8")
        main(["black", str(path), "--nbqa-diff"])
        diffs.append(capsys.readouterr().out)
        assert path.read_text(encoding="utf-8") == original

    assert "+hello(3)" in diffs[0]
    assert diffs[0] == diffs[1]
