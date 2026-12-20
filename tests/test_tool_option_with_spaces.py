"""Check tool options written as ``--option=value`` with spaces in the value."""

import os
from typing import TYPE_CHECKING

import pytest

from nbqa.__main__ import main
from nbqa.cmdline import CLIArgs

if TYPE_CHECKING:
    from _pytest.capture import CaptureFixture

NOTEBOOK = os.path.join("tests", "data", "notebook_for_testing.ipynb")
INIT_HOOK = "--init-hook=import sys; print('init hook ran')"


@pytest.mark.parametrize(
    "argv",
    [
        ["pylint", NOTEBOOK, INIT_HOOK],
        ["pylint", INIT_HOOK, NOTEBOOK],
        ["pylint", NOTEBOOK, "--disable=C0114", INIT_HOOK],
    ],
)
def test_option_with_spaces_is_passed_to_tool(argv: list[str]) -> None:
    """Check the option goes to the tool, not to the notebooks to check."""
    args = CLIArgs.parse_args(argv)

    assert args.root_dirs == [NOTEBOOK]
    assert args.addopts is not None
    assert INIT_HOOK in args.addopts


def test_pylint_init_hook(capsys: "CaptureFixture") -> None:
    """Check ``--init-hook=...`` reaches pylint (issue #801)."""
    main(["pylint", NOTEBOOK, INIT_HOOK, "--disable=all"])

    out, err = capsys.readouterr()
    assert "No such file or directory" not in err
    assert "init hook ran" in out


def test_only_option_with_spaces(capsys: "CaptureFixture") -> None:
    """Check a notebook is still required when only such an option is given."""
    with pytest.raises(SystemExit):
        CLIArgs.parse_args(["pylint", INIT_HOOK])

    _, err = capsys.readouterr()
    assert "the following arguments are required: root_dirs" in err
