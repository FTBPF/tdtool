import pytest

from tdtool.actions import set_action
from tdtool import compile
from tdtool import errors


@pytest.mark.parametrize(
    "program_line, expected_new_col, expected_col, expected_op, expected_literal",
    [
        ("SET annual TO height * 2", "annual", "height", "*", 2),
        ("SET annual TO height / 2", "annual", "height", "/", 2),
        ("SET annual TO height + 2", "annual", "height", "+", 2),
        ("SET annual TO height - 2", "annual", "height", "-", 2),
        ('SET tag TO name + "!"', "tag", "name", "+", "!"),
        ("SET reminder TO birth + 30", "reminder", "birth", "+", 30),
    ],
)
def test_compile_line_set_ok(
    program_line, expected_new_col, expected_col, expected_op, expected_literal
):

    label, action = compile.compile_line(program_line)

    assert label == ""
    assert action == set_action.Set(
        expected_new_col, expected_col, expected_op, expected_literal
    )


@pytest.mark.parametrize(
    "program_line",
    [
        "SET",
        "SET annual",
        "SET annual height * 2",
        "SET annual height % 2",
        "SET annual TO height ** 2",
        "SET annual to height ** 2",
        "SET 0annual TO height * 2",
        "SET annual TO #height * 2",
        'SET annual TO height * d"not-a-date"',
        'SET annual TO height * d"not-a-date" + 100',
    ],
)
def test_compile_line_set_raises_syntax_error(program_line):

    with pytest.raises(errors.TDTSyntaxError):
        compile.compile_line(program_line)
