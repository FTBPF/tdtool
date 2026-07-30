import pytest

from tdtool.actions import summarize
from tdtool import compile
from tdtool import errors


@pytest.mark.parametrize(
    "program_line, expected_groups",
    [
        ("SUMMARIZE COUNT name", [("COUNT", "name")]),
        (
            "SUMMARIZE COUNT name, SUM salary",
            [("COUNT", "name"), ("SUM", "salary")],
        ),
        (
            "SUMMARIZE MIN salary, MAX salary",
            [("MIN", "salary"), ("MAX", "salary")],
        ),
    ],
)
def test_compile_line_summarize_ok(program_line, expected_groups):

    label, action = compile.compile_line(program_line)

    assert label == ""
    assert action == summarize.Summarize(expected_groups)


@pytest.mark.parametrize(
    "program_line",
    [
        "SUMMARIZESUMMARIZE COUNT",
        "SUMMARIZE COUNT name extra",
        "SUMMARIZE WRONG name",
        "SUMMARIZE COUNT 1name",
        "SUMMARIZE COUNT name, COUNT name",
    ],
)
def test_compile_line_summarize_raises_syntax_error(program_line):

    with pytest.raises(errors.TDTSyntaxError):
        compile.compile_line(program_line)
