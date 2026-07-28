import datetime

import pytest

from tdtool.actions import filter as filter_action
from tdtool import compile
from tdtool import errors


@pytest.mark.parametrize(
    "program_line, expected_col, expected_op, expected_literal",
    [
        ("FILTER height > 50000", "height", ">", 50000),
        ("FILTER height >= 52000", "height", ">=", 52000),
        ("FILTER height < 1.98", "height", "<", 1.98),
        ('FILTER name = "Alice"', "name", "=", "Alice"),
        ('FILTER name <> "Alice"', "name", "<>", "Alice"),
        (
            'FILTER birth_date >= d"1990-01-01"',
            "birth_date",
            ">=",
            datetime.date(1990, 1, 1),
        ),
    ],
)
def test_compile_line_filter_ok(
    program_line, expected_col, expected_op, expected_literal
):

    label, action = compile.compile_line(program_line)

    assert label == ""
    assert action == filter_action.Filter(expected_col, expected_op, expected_literal)


@pytest.mark.parametrize(
    "program_line",
    [
        "FILTER",
        "FILTER height",
        "FILTER height >",
        "FILTER height !! 50000",
        'FILTER birth_date >= d"not-a-date"',
        'FILTER birth_date >= d"not-a-date" 123 date',
    ],
)
def test_compile_line_filter_raises_syntax_error(program_line):

    with pytest.raises(errors.TDTSyntaxError):
        compile.compile_line(program_line)
