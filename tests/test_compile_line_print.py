import pytest

from tdtool.actions import print_action
from tdtool import compile
from tdtool import errors


@pytest.mark.parametrize(
    "program_line, expected_rows",
    [
        ("PRINT", None),
        ("PRINT 2      ", 2),
        ("PRINT      -2", -2),
    ],
)
def test_compile_line_print_ok(program_line, expected_rows):

    label, action = compile.compile_line(program_line)

    assert label == ""
    assert action == print_action.Print(expected_rows)


@pytest.mark.parametrize(
    "program_line",
    [
        "PRINT 0",
        "PRINT abc",
        "PRINT 2 3",
    ],
)
def test_compile_line_print_raises_syntax_error(program_line):

    with pytest.raises(errors.TDTSyntaxError):
        compile.compile_line(program_line)
