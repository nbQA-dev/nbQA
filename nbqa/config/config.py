"""Module responsible for storing and handling nbqa configuration."""

from collections.abc import Callable, Sequence
from typing import TYPE_CHECKING, Union

ConfigParser = Callable[[str], Union[str, bool, Sequence[str]]]

if TYPE_CHECKING:
    from typing import TypedDict
else:
    TypedDict = dict


class Configs(TypedDict):
    """nbQA-specific configs."""

    addopts: Sequence[str]
    diff: bool
    exclude: str | None
    files: str | None
    process_cells: Sequence[str]
    dont_skip_bad_cells: bool
    skip_celltags: Sequence[str]
    md: bool
    shell: bool
    count_all_cells: bool


def get_default_config() -> Configs:
    """Get defaults."""
    return Configs(
        addopts=[],
        diff=False,
        exclude=None,
        files=None,
        process_cells=[],
        dont_skip_bad_cells=False,
        skip_celltags=[],
        md=False,
        shell=False,
        count_all_cells=False,
    )
