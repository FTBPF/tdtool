import pytest

from tdtool.actions import merge
from tdtool import compile
from tdtool import errors


@pytest.mark.parametrize(
    "program_line, expected_other_label, expected_column",
    [
        ("MERGE departments ON department_id", "departments", "department_id"),
        ("MERGE   departments   ON   department_id", "departments", "department_id"),
        ("MERGE cities ON postcode", "cities", "postcode"),
    ],
)
def test_compile_line_merge_ok(program_line, expected_other_label, expected_column):

    label, action = compile.compile_line(program_line)

    assert label == ""
    assert action == merge.Merge(expected_other_label, expected_column)


@pytest.mark.parametrize(
    "program_line",
    [
        "MERGE",
        "MERGE departments",
        "MERGE departments ON",
        "MERGE departments WITH department_id",
        "MERGE departments ON 1department_id",
        "MERGE departments ON department_id AND cities",
    ],
)
def test_compile_line_merge_raises_syntax_error(program_line):

    with pytest.raises(errors.TDTSyntaxError):
        compile.compile_line(program_line)
