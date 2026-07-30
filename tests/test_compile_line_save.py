import pytest

from tdtool.actions import save
from tdtool import compile
from tdtool import errors


@pytest.mark.parametrize(
    "program_line, expected_filename",
    [
        ('SAVE "output.csv"', "output.csv"),
        ('SAVE    "output.csv"', "output.csv"),
        ('SAVE "with spaces.csv"', "with spaces.csv"),
    ],
)
def test_compile_line_save_ok(program_line, expected_filename):

    label, action = compile.compile_line(program_line)

    assert label == ""
    assert action == save.Save(expected_filename)


@pytest.mark.parametrize(
    "program_line",
    [
        "SAVE",
        "SAVE unquoted.csv",
        'SAVE "output.csv" invalid-here',
        'SAVE "output.csv',
        'SAVE output.csv"',
        'SAVE "out"put.csv"',
    ],
)
def test_compile_line_save_raises_syntax_error(program_line):

    with pytest.raises(errors.TDTSyntaxError):
        compile.compile_line(program_line)
