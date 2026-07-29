import datetime

import pytest

from tdtool import compile
from tdtool import errors


@pytest.mark.parametrize(
    "input_text, expected_value",
    [
        ("1", 1),
        ('"text"', "text"),
        ('"2020-02-02"', "2020-02-02"),
        ('d"2020-02-02"', datetime.date(2020, 2, 2)),
    ],
)
def test_check_valid_literal_success(input_text, expected_value):
    value = compile.check_valid_literal(input_text)
    assert value == expected_value


@pytest.mark.parametrize(
    "input_text",
    [
        " ",
        "12-23",
        'd"2020-99-99"',
        'd"not-a-date"',
        'd"2020-13-40"',
        "3.abc",
        "abc",
    ],
)
def test_check_valid_literal_failures(input_text):
    with pytest.raises(errors.TDTSyntaxError):
        compile.check_valid_literal(input_text)
