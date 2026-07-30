import datetime

from . import table
from . import errors
from tdtool.actions import drop
from tdtool.actions import filter
from tdtool.actions import keep
from tdtool.actions import load
from tdtool.actions import merge
from tdtool.actions import print_action
from tdtool.actions import rename
from tdtool.actions import save
from tdtool.actions import set_action
from tdtool.actions import sort_action
from tdtool.actions import summarize
from tdtool.actions import type_action


VALID_TYPE_NAMES = {"STRING", "INT", "FLOAT", "DATE"}
VALID_SUMMARIZE_FUNCTIONS = {"COUNT", "SUM", "AVG", "MIN", "MAX"}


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
    if action_name == "SET":
        return compile_set_action(action_tail)
    if action_name == "SORT":
        return compile_sort_action(action_tail)
    if action_name == "RENAME":
        return compile_rename_action(action_tail)
    if action_name == "KEEP":
        return compile_keep_action(action_tail)
    if action_name == "SUMMARIZE":
        return compile_summarize_action(action_tail)
    if action_name == "SAVE":
        return compile_save_action(action_tail)
    if action_name == "MERGE":
        return compile_merge_action(action_tail)
    else:
        raise errors.TDTSyntaxError(f"Unknown action: {action_name}")


def compile_merge_action(action_tail):
    try:
        other_label, on, column = action_tail.split(maxsplit=2)
    except ValueError:
        raise errors.TDTSyntaxError(
            "Action MERGE has missing arguments.\nUsage: MERGE <other_label> ON <column>"
        )
    if on != "ON":
        raise errors.TDTSyntaxError("Usage: MERGE <other_label> ON <column>")
    check_valid_column_name(column)
    return merge.Merge(other_label, column)


def check_valid_summarize_fn(fn):
    if fn not in VALID_SUMMARIZE_FUNCTIONS:
        raise errors.TDTSyntaxError(
            f"Failed: <{fn}> is not a valid SUMMARIZE function, expected on of {VALID_SUMMARIZE_FUNCTIONS}."
        )


def compile_summarize_action(action_tail):
    group_texts = action_tail.split(",")
    group_list = []
    seen_actions = set()
    for group_text in group_texts:
        try:
            fn, col = group_text.split()
        except ValueError:
            raise errors.TDTSyntaxError(
                "Action SUMMARIZE has missing arguments.\nUsage: SUMMARIZE FN column, FN column, ..."
            )
        check_valid_summarize_fn(fn)
        check_valid_column_name(col)
        action = f"{fn.lower()}_{col}"
        if action in seen_actions:
            raise errors.TDTSyntaxError(
                f"Failed: <{action}> is a duplicate SUMMARIZE action."
            )
        seen_actions.add(action)
        group_list.append((fn, col))
    return summarize.Summarize(group_list)


def compile_keep_action(action_tail):
    action_tail = action_tail.split(",")
    columns = [column.strip() for column in action_tail]
    for col in columns:
        if col == "":
            raise errors.TDTSyntaxError(
                "Action KEEP has a missing column name.\nUsage: KEEP <col1>, <col2>, ..."
            )
        check_valid_column_name(col)
    return keep.Keep(columns)


def compile_rename_action(action_tail):
    try:
        column, new_column = action_tail.split()
    except ValueError:
        raise errors.TDTSyntaxError(
            "Action RENAME has missing arguments.\nUsage: RENAME <column> <new_column>"
        )
    check_valid_column_name(column)
    check_valid_column_name(new_column)
    return rename.Rename(column, new_column)


def compile_sort_action(action_tail):
    try:
        col, sort_by = action_tail.split(maxsplit=1)
    except ValueError:
        raise errors.TDTSyntaxError(
            "Action SORT has missing arguments.\nUsage: SORT <column> <ASC/DESC>"
        )
    check_valid_column_name(col)
    if sort_by == "ASC":
        ascending = True
    elif sort_by == "DESC":
        ascending = False
    else:
        raise errors.TDTSyntaxError(
            f"Failed: <{sort_by}> is not a valid sort direction, expected ASC or DESC."
        )
    return sort_action.Sort(col, ascending)


def check_valid_set_op(op):
    if op not in table.VALID_SET_OPERATORS:
        raise errors.TDTSyntaxError(
            f"Failed: <{op}> is not a valid operator, expected one of {table.VALID_SET_OPERATORS}."
        )


def check_valid_column_name(column):
    if not column[0].isalpha() or " " in column:
        raise errors.TDTSyntaxError(f"Failed: <{column}> is not a valid column name.")


def compile_set_action(action_tail):
    try:
        new_col, to, col, operator, literal = action_tail.split(maxsplit=4)
    except ValueError:
        raise errors.TDTSyntaxError(
            "Action SET has missing arguments.\nUsage: SET <new_column> TO <column> <operator> <literal_value>"
        )
    check_valid_column_name(new_col)
    if to != "TO":
        raise errors.TDTSyntaxError(
            "Usage: SET <new_column> TO <column> <operator> <literal_value>"
        )
    check_valid_column_name(col)
    check_valid_set_op(operator)
    literal = check_valid_literal(literal)
    return set_action.Set(new_col, col, operator, literal)


def compile_drop_action(action_tail):
    action_tail = action_tail.split()
    if len(action_tail) != 1:
        raise errors.TDTSyntaxError(
            "Action DROP has wrong number of arguments.\nUsage: DROP <column>"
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


def check_valid_filter_op(op):
    if op not in table.VALID_FILTER_OPERATORS:
        raise errors.TDTSyntaxError(
            f"Failed: <{op}> is not a valid operator, expected one of {table.VALID_FILTER_OPERATORS}."
        )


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
    check_valid_column_name(col)
    check_valid_filter_op(op)
    literal = check_valid_literal(literal)
    return filter.Filter(col, op, literal)


def compile_print_action(action_tail):
    """
    Parses the tail of a PRINT action into a Print action object.
    """
    action_tail = action_tail.strip()
    if action_tail == "":
        return print_action.Print(None)
    action_tail = action_tail.split()
    if len(action_tail) != 1:
        raise errors.TDTSyntaxError(
            "Action PRINT has wrong number of arguments.\nUsage: PRINT <rows>"
        )
    try:
        rows = int(action_tail[0])
    except ValueError:
        raise errors.TDTSyntaxError(
            f"Failed: <{action_tail[0]}> is not a valid int for PRINT."
        )
    if rows == 0:
        raise errors.TDTSyntaxError("Failed: PRINT 0 is not allowed.")
    return print_action.Print(rows)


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


def parse_quoted_filename(action_tail):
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
    return filename


def compile_load_action(action_tail):
    """
    Parses the tail of a LOAD action into a Load action object.
    """
    filename = parse_quoted_filename(action_tail)
    return load.Load(filename)


def compile_save_action(action_tail):
    filename = parse_quoted_filename(action_tail)
    return save.Save(filename)
