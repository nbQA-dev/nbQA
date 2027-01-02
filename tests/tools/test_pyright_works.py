"""Check :code:`pyright` works as intended."""

import os
from typing import TYPE_CHECKING

from nbqa.__main__ import main

if TYPE_CHECKING:
    from _pytest.capture import CaptureFixture


def test_pyright_works(capsys: "CaptureFixture") -> None:
    """
    Check pyright works and maps output lines to notebook cells.

    Parameters
    ----------
    capsys
        Pytest fixture to capture stdout and stderr.
    """
    notebook = os.path.join("tests", "data", "notebook_for_testing.ipynb")
    result = main(["pyright", notebook])

    out, _ = capsys.readouterr()
    normalized_out = out.replace("\\", "/")
    normalized_notebook = notebook.replace("\\", "/")
    assert result == 1
    assert f"{normalized_notebook}:cell_2:19:7 - error:" in normalized_out
    assert f"{normalized_notebook}:cell_5:9:1 - error:" in normalized_out
    assert f"{normalized_notebook}:28:7" not in normalized_out
    assert f"{normalized_notebook}:47:1" not in normalized_out


def test_pyright_clean_notebook(capsys: "CaptureFixture") -> None:
    """
    Check pyright returns 0 on a clean notebook.

    Parameters
    ----------
    capsys
        Pytest fixture to capture stdout and stderr.
    """
    notebook = os.path.join("tests", "data", "clean_notebook.ipynb")
    result = main(["pyright", notebook])

    out, _ = capsys.readouterr()
    assert result == 0
    assert "0 errors" in out
