import datetime

from . import errors
from tdtool.actions import drop
from tdtool.actions import filter
from tdtool.actions import load
from tdtool.actions import print_action
from tdtool.actions import type_action


VALID_TYPE_NAMES = {"STRING", "INT", "FLOAT", "DATE"}
VALID_OPERATORS = {"=", "<>", "<", "<=", ">", ">="}


def compile_program(program_text):
    """
    Returns a list of (slot_label, action_object) tuples,
    representing a valid program compiled from `program_text`.

    Raises `TDTSyntaxError` if the program syntax is invalid.
    """
    program = []
    program_lines = program_text.splitlines()
    for line in program_lines:
        stripped_line = line.strip()
        if not stripped_line or stripped_line.startswith("#"):
            continue
        slot_label, action_object = compile_line(line)
        program.append((slot_label, action_object))
    return program


def compile_line(line):
    """
    Returns a tuple of the slot_label and action_object for each line passed
    """
    label, sep, rest = line.partition(":")
    if sep and len(label.split()) == 1 and label.strip()[0].isalpha():
        slot_label = label.strip()
        action_text = rest.strip()
    else:
        slot_label = ""
        action_text = line.strip()
    action_object = compile_action(action_text)
    return slot_label, action_object


def compile_action(action_text):
    action_name, _sep, action_tail = action_text.partition(" ")
    action_tail = action_tail.strip()
    if action_name == "LOAD":
        return compile_load_action(action_tail)
    if action_name == "TYPE":
        return compile_type_action(action_tail)
    if action_name == "PRINT":
        return compile_print_action(action_tail)
    if action_name == "FILTER":
        return compile_filter_action(action_tail)
    if action_name == "DROP":
        return compile_drop_action(action_tail)
    else:
        raise errors.TDTSyntaxError(f"Unknown action: {action_name!r}")


def compile_drop_action(action_tail):
    action_tail = action_tail.split()
    if len(action_tail) != 1:
        raise errors.TDTSyntaxError(
            f"Action DROP has wrong number of arguments.\nUsage: DROP <column>"
        )
    col = action_tail[0]
    return drop.Drop(col)


def check_valid_literal(literal):
    if literal.startswith('d"') and literal.endswith('"'):
        date_text = literal[2:-1]
        try:
            return datetime.date.fromisoformat(date_text)
        except ValueError:
            raise errors.TDTSyntaxError(
                f"Failed: {date_text} is not a valid DATE (YYYY-MM-DD)."
            )
    elif literal.startswith('"') and literal.endswith('"'):
        return literal[1:-1]
    elif "." in literal:
        try:
            return float(literal)
        except ValueError:
            raise errors.TDTSyntaxError(f"Failed: {literal} is not a valid FLOAT.")
    else:
        try:
            return int(literal)
        except ValueError:
            raise errors.TDTSyntaxError(f"Failed: {literal} is not a valid INT.")


def check_valid_op(op):
    if op not in VALID_OPERATORS:
        raise errors.TDTSyntaxError(
            f"Failed: <{op}> is not a valid operator, expected one of {VALID_OPERATORS}."
        )
    return op


def compile_filter_action(action_tail):
    """
    Parses the filter of a FILTER action into a Filter action object.
    """
    try:
        col, op, literal = action_tail.split(maxsplit=2)
    except ValueError:
        raise errors.TDTSyntaxError(
            "Action FILTER has missing arguments.\nUsage: FILTER <column> <operator> <literal_value>"
        )
    literal = check_valid_literal(literal)
    op = check_valid_op(op)
    return filter.Filter(col, op, literal)


def compile_print_action(action_tail):
    """
    Parses the tail of a PRINT action into a Print action object.
    """
    return print_action.Print(action_tail)


def compile_type_action(action_tail):
    """
    Parses the tail of a TYPE action into a Type action object.
    """
    try:
        col, type_str = action_tail.split()
    except ValueError:
        raise errors.TDTSyntaxError(
            "Action TYPE has missing arguments.\nUsage: TYPE <column> <type>"
        )
    if type_str not in VALID_TYPE_NAMES:
        raise errors.TDTSyntaxError(
            f"Failed: <{type_str}> is not a valid type, expected one of {VALID_TYPE_NAMES}"
        )
    return type_action.Type(col, type_str)


def compile_load_action(action_tail):
    """
    Parses the tail of a LOAD action into a Load action object.
    """
    action_tail = action_tail.strip()
    if (
        len(action_tail) < 2
        or not action_tail.startswith('"')
        or not action_tail.endswith('"')
    ):
        raise errors.TDTSyntaxError(f"Failed: filename <{action_tail}> must be quoted.")
    filename = action_tail[1:-1]
    if '"' in filename or "'" in filename:
        raise errors.TDTSyntaxError(
            f"Failed: filename <{filename}> cannot have a quote in the filename."
        )
    return load.Load(filename)
