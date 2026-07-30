import pytest

from tdtool.actions import rename
from tdtool import compile
from tdtool import errors


@pytest.mark.parametrize(
    "program_line, expected_column, expected_new_column",
    [
        ("RENAME salary pay", "salary", "pay"),
        ("RENAME   salary   pay", "salary", "pay"),
    ],
)
def test_compile_line_rename_ok(program_line, expected_column, expected_new_column):

    label, action = compile.compile_line(program_line)

    assert label == ""
    assert action == rename.Rename(expected_column, expected_new_column)


@pytest.mark.parametrize(
    "program_line",
    [
        "RENAMERENAME salary",
        "RENAME salary pay extra",
        "RENAME 1salary pay",
        "RENAME salary 1pay",
    ],
)
def test_compile_line_rename_raises_syntax_error(program_line):

    with pytest.raises(errors.TDTSyntaxError):
        compile.compile_line(program_line)
