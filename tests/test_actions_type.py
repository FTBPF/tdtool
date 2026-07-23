import datetime
import pathlib

import pytest

from tdtool.actions import type_action
from tdtool.table import Table
from tdtool import errors
from tdtool import execute


TEST_DATA_DIR = pathlib.Path(__file__).parent / "data"
TEST_PEOPLE_CSV = TEST_DATA_DIR / "people.csv"


@pytest.fixture
def sample_table():
    """
    Helper fixture to create a table matching people.csv.
    """
    return Table.from_csv(TEST_PEOPLE_CSV)


def test_type_float_converts_column(sample_table):
    action = type_action.Type("height", "FLOAT")
    environment = execute.create_environment()
    returned_table = action.execute(sample_table, environment)

    assert returned_table is not sample_table
    col_index = returned_table.columns.index("height")
    assert returned_table.types[col_index] is float
    assert returned_table.rows == [
        ("Jane", "2002-01-01", 1.72),
        ("Peter", "1992-12-14", 1.98),
    ]


def test_type_date_converts_column(sample_table):
    action = type_action.Type("birth", "DATE")
    environment = execute.create_environment()
    returned_table = action.execute(sample_table, environment)

    col_index = returned_table.columns.index("birth")
    assert returned_table.types[col_index] is datetime.date
    assert returned_table.rows == [
        ("Jane", datetime.date(2002, 1, 1), "1.72"),
        ("Peter", datetime.date(1992, 12, 14), "1.98"),
    ]


def test_type_only_target_column_changes(sample_table):
    action = type_action.Type("height", "FLOAT")
    environment = execute.create_environment()
    returned_table = action.execute(sample_table, environment)

    assert returned_table.types[returned_table.columns.index("name")] is str
    assert returned_table.types[returned_table.columns.index("birth")] is str


def test_type_unknown_column_raises_runtime_error_including_column_name(sample_table):
    unknown_column = "does_not_exist"
    action = type_action.Type(unknown_column, "FLOAT")
    environment = execute.create_environment()

    with pytest.raises(errors.TDTRuntimeError) as ei:
        action.execute(sample_table, environment)

    error_message = ei.value.args[0]
    assert unknown_column in error_message


def test_type_failed_conversion_raises_runtime_error(sample_table):
    action = type_action.Type("name", "FLOAT")
    environment = execute.create_environment()

    with pytest.raises(errors.TDTRuntimeError):
        action.execute(sample_table, environment)
