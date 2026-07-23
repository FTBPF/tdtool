import pytest

from tdtool.actions import type_action
from tdtool import compile
from tdtool import errors


@pytest.mark.parametrize(
    "program_line, expected_column, expected_type",
    [
        ("TYPE height FLOAT", "height", "FLOAT"),
        ("TYPE   height   FLOAT", "height", "FLOAT"),
        ("TYPE birth DATE", "birth", "DATE"),
        ("TYPE name STRING", "name", "STRING"),
        ("TYPE department_id INT", "department_id", "INT"),
    ],
)
def test_compile_line_type_ok(program_line, expected_column, expected_type):

    label, action = compile.compile_line(program_line)

    assert label == ""
    assert action == type_action.Type(expected_column, expected_type)


@pytest.mark.parametrize(
    "program_line",
    [
        "TYPE height",
        "TYPE height NUMBER",
        "TYPE height float",
        "TYPE",
        "TYPE height BOOLEAN",
        "TYPE height LARGE INT",
    ],
)
def test_compile_line_type_raises_syntax_error(program_line):

    with pytest.raises(errors.TDTSyntaxError):
        compile.compile_line(program_line)
