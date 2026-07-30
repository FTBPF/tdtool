import pytest

from tdtool.actions import merge
from tdtool.table import Table
from tdtool import errors
from tdtool import execute


@pytest.fixture
def merge_left_table():
    """
    Left table designed to cover every match-cardinality case:
    - "A": 1 left row  -> matches 1 right row  (1-to-1)
    - "B": 1 left row  -> matches 2 right rows (1-to-many)
    - "C": 2 left rows -> match 1 right row    (many-to-1)
    - "D": 2 left rows -> match 2 right rows   (many-to-many)
    - "E": 1 left row  -> no match on the right (dropped)
    """
    table = Table()
    table.columns = ["name", "key"]
    table.types = [str, str]
    table.rows = [
        ("Alice", "A"),
        ("Bob", "B"),
        ("Charles", "C"),
        ("Diana", "C"),
        ("Ethan", "D"),
        ("Fiona", "D"),
        ("Grace", "E"),
    ]
    return table


@pytest.fixture
def merge_right_table():
    """
    Right table, matched against merge_left_table.
    - "H": 1 right row -> no match on the left (dropped)
    """
    table = Table()
    table.columns = ["key", "info"]
    table.types = [str, str]
    table.rows = [
        ("A", "A1"),
        ("B", "B1"),
        ("B", "B2"),
        ("C", "C1"),
        ("D", "D1"),
        ("D", "D2"),
        ("H", "H1"),
    ]
    return table


@pytest.fixture
def merged_result(merge_left_table, merge_right_table):
    environment = execute.create_environment()
    environment["right"] = merge_right_table

    action = merge.Merge("right", "key")
    return action.execute(merge_left_table, environment)


def test_merge_one_to_one(merged_result):
    alice_rows = [row for row in merged_result.rows if row[0] == "Alice"]
    assert len(alice_rows) == 1
    assert alice_rows[0][3] == "A1"


def test_merge_one_to_many(merged_result):
    bob_rows = [row for row in merged_result.rows if row[0] == "Bob"]
    assert len(bob_rows) == 2
    matched_info = {row[3] for row in bob_rows}
    assert matched_info == {"B1", "B2"}


def test_merge_many_to_one(merged_result):
    charles_rows = [row for row in merged_result.rows if row[0] == "Charles"]
    diana_rows = [row for row in merged_result.rows if row[0] == "Diana"]
    assert len(charles_rows) == 1
    assert len(diana_rows) == 1
    assert charles_rows[0][3] == "C1"
    assert diana_rows[0][3] == "C1"


def test_merge_many_to_many(merged_result):
    ethan_rows = [row for row in merged_result.rows if row[0] == "Ethan"]
    fiona_rows = [row for row in merged_result.rows if row[0] == "Fiona"]

    assert len(ethan_rows) == 2
    assert len(fiona_rows) == 2

    ethan_info = {row[3] for row in ethan_rows}
    fiona_info = {row[3] for row in fiona_rows}
    assert ethan_info == {"D1", "D2"}
    assert fiona_info == {"D1", "D2"}


def test_merge_drops_unmatched_left_row(merged_result):
    grace_rows = [row for row in merged_result.rows if row[0] == "Grace"]
    assert grace_rows == []


def test_merge_drops_unmatched_right_row(merged_result):
    h_rows = [row for row in merged_result.rows if row[3] == "H1"]
    assert h_rows == []


def test_merge_total_row_count(merged_result):
    # A:1x1=1, B:1x2=2, C:2x1=2, D:2x2=4, E:0 (dropped), H:0 (dropped)
    assert len(merged_result.rows) == 1 + 2 + 2 + 4


def test_merge_columns_and_types(merged_result):
    assert merged_result.columns == ["name", "key", "right_key", "right_info"]
    assert merged_result.types == [str, str, str, str]


def test_merge_does_not_mutate_right_table(merge_left_table, merge_right_table):
    environment = execute.create_environment()
    environment["right"] = merge_right_table

    action = merge.Merge("right", "key")
    action.execute(merge_left_table, environment)

    assert merge_right_table.columns == ["key", "info"]
    assert len(merge_right_table.rows) == 7


def test_merge_column_collision_raises_runtime_error(
    merge_left_table, merge_right_table
):
    merge_left_table.columns.append("right_info")
    merge_left_table.types.append(str)
    merge_left_table.rows = [row + ("dummy",) for row in merge_left_table.rows]

    environment = execute.create_environment()
    environment["right"] = merge_right_table

    action = merge.Merge("right", "key")
    with pytest.raises(errors.TDTRuntimeError):
        action.execute(merge_left_table, environment)


def test_merge_missing_match_column_on_left_raises_runtime_error(merge_right_table):
    left_table = Table()
    left_table.columns = ["name"]
    left_table.types = [str]
    left_table.rows = [("Alice",)]

    environment = execute.create_environment()
    environment["right"] = merge_right_table

    action = merge.Merge("right", "key")
    with pytest.raises(errors.TDTRuntimeError):
        action.execute(left_table, environment)


def test_merge_missing_match_column_on_right_raises_runtime_error(merge_left_table):
    right_table = Table()
    right_table.columns = ["name"]
    right_table.types = [str]
    right_table.rows = [("x",)]

    environment = execute.create_environment()
    environment["other"] = right_table

    action = merge.Merge("other", "key")
    with pytest.raises(errors.TDTRuntimeError):
        action.execute(merge_left_table, environment)


def test_merge_missing_slot_raises_runtime_error(merge_left_table):
    action = merge.Merge("does_not_exist", "key")
    environment = execute.create_environment()

    with pytest.raises(errors.TDTRuntimeError):
        action.execute(merge_left_table, environment)
