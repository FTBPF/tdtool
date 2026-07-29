import pytest

from tdtool.actions import sort_action
from tdtool import compile
from tdtool import errors


@pytest.mark.parametrize(
    "program_line, expected_col, expected_ascending",
    [
        ("SORT     name    ASC", "name", True),
        ("SORT name DESC    ", "name", False),
        ("SORT   salary   DESC", "salary", False),
    ],
)
def test_compile_line_sort_ok(program_line, expected_col, expected_ascending):

    label, action = compile.compile_line(program_line)

    assert label == ""
    assert action == sort_action.Sort(expected_col, expected_ascending)


@pytest.mark.parametrize(
    "program_line",
    [
        "SORT",
        "SORT name",
        "SORT name UP",
        "SORT name ASC extra",
    ],
)
def test_compile_line_sort_raises_syntax_error(program_line):

    with pytest.raises(errors.TDTSyntaxError):
        compile.compile_line(program_line)
