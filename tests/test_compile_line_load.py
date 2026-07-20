import pytest

from tdtool.actions import load
from tdtool import compile
from tdtool import errors


@pytest.mark.parametrize(
    "program_line, expected_filename",
    [
        ('LOAD "filename.csv"', "filename.csv"),
        ('LOAD    "filename.csv"', "filename.csv"),
        ('LOAD "with spaces.csv"', "with spaces.csv"),
        ('LOAD    "with spaces.csv"', "with spaces.csv"),
    ],
)
def test_compile_line_load_ok(program_line, expected_filename):

    label, action = compile.compile_line(program_line)

    assert label == ""
    assert action == load.Load(expected_filename)


@pytest.mark.parametrize(
    "program_line",
    [
        "LOAD",
        "LOAD unquoted.csv",
        'LOAD "filename.csv" invalid-here',
        'LOAD "filename.csv',
        'LOAD filename.csv"',
        'LOAD "file"name.csv"',
    ],
)
def test_compile_line_raises_syntax_error(program_line):

    with pytest.raises(errors.TDTSyntaxError):
        compile.compile_line(program_line)
