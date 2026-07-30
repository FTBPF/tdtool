import datetime
import pathlib

import pytest

from tdtool.actions import set_action
from tdtool.actions import type_action
from tdtool.table import Table
from tdtool import errors
from tdtool import execute


TEST_DATA_DIR = pathlib.Path(__file__).parent / "data"
TEST_PEOPLE_CSV = TEST_DATA_DIR / "people.csv"


@pytest.fixture
def sample_table():
    """
    Helper fixture to create a realistic table matching people.csv.
    """
    return Table.from_csv(TEST_PEOPLE_CSV)


def test_set_adds_new_numeric_column(sample_table):
    environment = execute.create_environment()
    typed_table = type_action.Type("height", "FLOAT").execute(sample_table, environment)

    action = set_action.Set("height_cm", "height", "*", 100)
    returned_table = action.execute(typed_table, environment)

    assert returned_table.columns == ["name", "birth", "height", "height_cm"]
    col_index = returned_table.columns.index("height_cm")
    assert returned_table.types[col_index] is float
    assert returned_table.rows == [
        ("Jane", "2002-01-01", 1.72, 172.0),
        ("Peter", "1992-12-14", 1.98, 198.0),
    ]


def test_set_string_concat(sample_table):
    environment = execute.create_environment()
    action = set_action.Set("tag", "name", "+", " *")
    returned_table = action.execute(sample_table, environment)

    col_index = returned_table.columns.index("tag")
    assert returned_table.types[col_index] is str
    assert returned_table.rows == [
        ("Jane", "2002-01-01", "1.72", "Jane *"),
        ("Peter", "1992-12-14", "1.98", "Peter *"),
    ]


def test_set_date_subtraction(sample_table):
    environment = execute.create_environment()
    typed_table = type_action.Type("birth", "DATE").execute(sample_table, environment)

    action = set_action.Set("age_days", "birth", "-", datetime.date(2000, 1, 1))
    returned_table = action.execute(typed_table, environment)

    col_index = returned_table.columns.index("age_days")
    assert returned_table.types[col_index] is int
    assert returned_table.rows == [
        ("Jane", datetime.date(2002, 1, 1), "1.72", 731),
        ("Peter", datetime.date(1992, 12, 14), "1.98", -2574),
    ]


def test_set_date_addition(sample_table):
    environment = execute.create_environment()
    typed_table = type_action.Type("birth", "DATE").execute(sample_table, environment)

    action = set_action.Set("reminder", "birth", "+", 30)
    returned_table = action.execute(typed_table, environment)

    col_index = returned_table.columns.index("reminder")
    assert returned_table.types[col_index] is datetime.date
    assert returned_table.rows == [
        ("Jane", datetime.date(2002, 1, 1), "1.72", datetime.date(2002, 1, 31)),
        ("Peter", datetime.date(1992, 12, 14), "1.98", datetime.date(1993, 1, 13)),
    ]


def test_set_overwrites_existing_column(sample_table):
    environment = execute.create_environment()
    typed_table = type_action.Type("height", "FLOAT").execute(sample_table, environment)

    action = set_action.Set("height", "height", "*", 100)
    returned_table = action.execute(typed_table, environment)

    assert returned_table.columns == ["name", "birth", "height"]
    assert returned_table.rows == [
        ("Jane", "2002-01-01", 172.0),
        ("Peter", "1992-12-14", 198.0),
    ]


def test_set_does_not_mutate_original_table(sample_table):
    environment = execute.create_environment()
    typed_table = type_action.Type("height", "FLOAT").execute(sample_table, environment)

    action = set_action.Set("height_cm", "height", "*", 100)
    action.execute(typed_table, environment)

    assert typed_table.columns == ["name", "birth", "height"]


def test_set_unknown_column_raises_runtime_error(sample_table):
    environment = execute.create_environment()
    action = set_action.Set("annual", "does_not_exist", "*", 2)

    with pytest.raises(errors.TDTRuntimeError):
        action.execute(sample_table, environment)


def test_set_incompatible_types_raises_runtime_error(sample_table):
    environment = execute.create_environment()
    action = set_action.Set("weird", "name", "*", 2)

    with pytest.raises(errors.TDTRuntimeError):
        action.execute(sample_table, environment)


def test_set_numeric_subtraction(sample_table):
    environment = execute.create_environment()
    typed_table = type_action.Type("height", "FLOAT").execute(sample_table, environment)

    action = set_action.Set("adjusted", "height", "-", 0.5)
    returned_table = action.execute(typed_table, environment)

    assert returned_table.rows == [
        ("Jane", "2002-01-01", 1.72, 1.22),
        ("Peter", "1992-12-14", 1.98, 1.48),
    ]


def test_set_numeric_division(sample_table):
    environment = execute.create_environment()
    typed_table = type_action.Type("height", "FLOAT").execute(sample_table, environment)

    action = set_action.Set("halved", "height", "/", 2)
    returned_table = action.execute(typed_table, environment)

    col_index = returned_table.columns.index("halved")
    assert returned_table.types[col_index] is float
    assert returned_table.rows == [
        ("Jane", "2002-01-01", 1.72, 0.86),
        ("Peter", "1992-12-14", 1.98, 0.99),
    ]


def test_compute_operation_invalid_operator_raises_runtime_error(sample_table):
    with pytest.raises(errors.TDTRuntimeError):
        sample_table._compute_operation("Jane", "%", "x")
