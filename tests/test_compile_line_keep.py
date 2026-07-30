import pytest

from tdtool.actions import keep
from tdtool import compile
from tdtool import errors


@pytest.mark.parametrize(
    "program_line, expected_columns",
    [
        ("KEEP name", ["name"]),
        ("KEEP name, height", ["name", "height"]),
        ("KEEP name,height", ["name", "height"]),
        ("KEEP   name  ,  height  ", ["name", "height"]),
        ("KEEP height, name, birth", ["height", "name", "birth"]),
    ],
)
def test_compile_line_keep_ok(program_line, expected_columns):

    label, action = compile.compile_line(program_line)

    assert label == ""
    assert action == keep.Keep(expected_columns)


@pytest.mark.parametrize(
    "program_line",
    [
        "KEEP",
        "KEEP name,",
        "KEEP ,name",
        "KEEP name,,height",
        "KEEP 1name",
        "KEEP name, 1height",
    ],
)
def test_compile_line_keep_raises_syntax_error(program_line):

    with pytest.raises(errors.TDTSyntaxError):
        compile.compile_line(program_line)
