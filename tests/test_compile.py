import pytest

from tdtool import compile
from tdtool import errors
from tdtool.actions import load


def test_minimal_program_with_no_comments():

    program_text = 'LOAD "team.csv"'

    program = compile.compile_program(program_text)

    assert type(program) is list
    assert len(program) == 1

    slot_label, action_object = program[0]
    assert slot_label == ""
    assert action_object == load.Load("team.csv")


def test_minimal_labeled_program_with_no_comments():

    program_text = 'label: LOAD "team.csv"'

    program = compile.compile_program(program_text)

    assert type(program) is list
    assert len(program) == 1

    slot_label, action_object = program[0]
    assert slot_label == "label"
    assert action_object == load.Load("team.csv")


def test_minimal_program_with_comments():

    program_text = """
    # This is a comment
    LOAD "team.csv"
    """

    program = compile.compile_program(program_text)

    assert type(program) is list
    assert len(program) == 1

    slot_label, action_object = program[0]
    assert slot_label == ""
    assert action_object == load.Load("team.csv")


def test_minimal_labelled_program_with_comments():

    program_text = """
    # This is a comment
    label: LOAD "team.csv"
    """

    program = compile.compile_program(program_text)

    assert type(program) is list
    assert len(program) == 1

    slot_label, action_object = program[0]
    assert slot_label == "label"
    assert action_object == load.Load("team.csv")


def test_compile_action_unknown_raises_syntax_error():
    with pytest.raises(errors.TDTSyntaxError):
        compile.compile_line("UNKOWN action")
