import pytest

from tdtool.actions import merge
from tdtool.table import Table
from tdtool import errors
from tdtool import execute


def make_table(columns, types, rows):
    table = Table()
    table.columns = columns
    table.types = types
    table.rows = rows
    return table


def test_merge_one_to_one_match():
    left = make_table(["name", "key"], [str, str], [("Alice", "A"), ("Bob", "B")])
    right = make_table(["key", "info"], [str, str], [("A", "A1"), ("B", "B1")])

    environment = execute.create_environment()
    environment["right"] = right

    action = merge.Merge("right", "key")
    result = action.execute(left, environment)

    assert result.columns == ["name", "key", "right_key", "right_info"]
    assert result.types == [str, str, str, str]
    assert result.rows == [
        ("Alice", "A", "A", "A1"),
        ("Bob", "B", "B", "B1"),
    ]


def test_merge_drops_unmatched_left_row():
    left = make_table(["name", "key"], [str, str], [("Alice", "A"), ("Grace", "X")])
    right = make_table(["key", "info"], [str, str], [("A", "A1"), ("B", "B1")])

    environment = execute.create_environment()
    environment["right"] = right

    action = merge.Merge("right", "key")
    result = action.execute(left, environment)

    names = [row[0] for row in result.rows]
    assert names == ["Alice"]


def test_merge_drops_unmatched_right_row():
    left = make_table(["name", "key"], [str, str], [("Alice", "A")])
    right = make_table(["key", "info"], [str, str], [("A", "A1"), ("H", "H1")])

    environment = execute.create_environment()
    environment["right"] = right

    action = merge.Merge("right", "key")
    result = action.execute(left, environment)

    infos = [row[3] for row in result.rows]
    assert infos == ["A1"]


def test_merge_one_left_row_matches_two_right_rows():
    left = make_table(["name", "key"], [str, str], [("Alice", "A")])
    right = make_table(["key", "info"], [str, str], [("A", "A1"), ("A", "A2")])

    environment = execute.create_environment()
    environment["right"] = right

    action = merge.Merge("right", "key")
    result = action.execute(left, environment)

    assert len(result.rows) == 2
    infos = {row[3] for row in result.rows}
    assert infos == {"A1", "A2"}


def test_merge_two_left_rows_match_one_right_row():
    left = make_table(["name", "key"], [str, str], [("Alice", "A"), ("Bob", "A")])
    right = make_table(["key", "info"], [str, str], [("A", "A1")])

    environment = execute.create_environment()
    environment["right"] = right

    action = merge.Merge("right", "key")
    result = action.execute(left, environment)

    assert len(result.rows) == 2
    names = {row[0] for row in result.rows}
    assert names == {"Alice", "Bob"}


def test_merge_does_not_mutate_right_table():
    left = make_table(["name", "key"], [str, str], [("Alice", "A")])
    right = make_table(["key", "info"], [str, str], [("A", "A1"), ("B", "B1")])

    environment = execute.create_environment()
    environment["right"] = right

    action = merge.Merge("right", "key")
    action.execute(left, environment)

    assert right.columns == ["key", "info"]
    assert right.rows == [("A", "A1"), ("B", "B1")]


def test_merge_column_collision_raises_runtime_error():
    left = make_table(["name", "right_info"], [str, str], [("Alice", "dummy")])
    right = make_table(["key", "info"], [str, str], [("A", "A1")])

    environment = execute.create_environment()
    environment["right"] = right

    action = merge.Merge("right", "key")
    with pytest.raises(errors.TDTRuntimeError):
        action.execute(left, environment)


def test_merge_missing_match_column_on_left_raises_runtime_error():
    left = make_table(["name"], [str], [("Alice",)])
    right = make_table(["key", "info"], [str, str], [("A", "A1")])

    environment = execute.create_environment()
    environment["right"] = right

    action = merge.Merge("right", "key")
    with pytest.raises(errors.TDTRuntimeError):
        action.execute(left, environment)


def test_merge_missing_match_column_on_right_raises_runtime_error():
    left = make_table(["name", "key"], [str, str], [("Alice", "A")])
    right = make_table(["info"], [str], [("A1",)])

    environment = execute.create_environment()
    environment["right"] = right

    action = merge.Merge("right", "key")
    with pytest.raises(errors.TDTRuntimeError):
        action.execute(left, environment)


def test_merge_missing_slot_raises_runtime_error():
    left = make_table(["name", "key"], [str, str], [("Alice", "A")])
    environment = execute.create_environment()

    action = merge.Merge("does_not_exist", "key")
    with pytest.raises(errors.TDTRuntimeError):
        action.execute(left, environment)


def test_merge_incompatible_column_types_raises_runtime_error():
    left = make_table(["name", "key"], [str, str], [("Alice", "1")])
    right = make_table(["key", "info"], [int, str], [(1, "x")])

    environment = execute.create_environment()
    environment["right"] = right

    action = merge.Merge("right", "key")
    with pytest.raises(errors.TDTRuntimeError):
        action.execute(left, environment)


def test_merge_existing_column_raises_runtime_error():
    left = make_table(["right_info", "key"], [str, str], [("AliceX", "1")])
    right = make_table(["key", "info"], [int, str], [(1, "X")])

    environment = execute.create_environment()
    environment["right"] = right

    action = merge.Merge("right", "key")
    with pytest.raises(errors.TDTRuntimeError):
        action.execute(left, environment)
