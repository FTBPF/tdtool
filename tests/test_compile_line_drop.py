import pytest

from tdtool.actions import drop
from tdtool import compile
from tdtool import errors


@pytest.mark.parametrize(
    "program_line, expected_col",
    [
        ("DROP height", "height"),
        ("DROP   height", "height"),
        ("DROP name     ", "name"),
    ],
)
def test_compile_line_drop_ok(program_line, expected_col):

    label, action = compile.compile_line(program_line)

    assert label == ""
    assert action == drop.Drop(expected_col)


@pytest.mark.parametrize(
    "program_line",
    [
        "DROP",
        "DROP height extra",
    ],
)
def test_compile_line_drop_raises_syntax_error(program_line):

    with pytest.raises(errors.TDTSyntaxError):
        compile.compile_line(program_line)
