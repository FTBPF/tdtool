import pathlib

import pytest

from tdtool.actions import filter as filter_action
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


def test_filter_keeps_matching_rows(sample_table):
    action = filter_action.Filter("name", "=", "Jane")
    environment = execute.create_environment()
    returned_table = action.execute(sample_table, environment)

    assert returned_table.rows == [("Jane", "2002-01-01", "1.72")]


def test_filter_excludes_non_matching_rows(sample_table):
    action = filter_action.Filter("name", "<>", "Jane")
    environment = execute.create_environment()
    returned_table = action.execute(sample_table, environment)

    assert returned_table.rows == [("Peter", "1992-12-14", "1.98")]


def test_filter_does_not_mutate_original_table(sample_table):
    action = filter_action.Filter("name", "=", "Jane")
    environment = execute.create_environment()
    action.execute(sample_table, environment)

    assert len(sample_table.rows) == 2


def test_filter_numeric_after_type_conversion(sample_table):
    environment = execute.create_environment()

    typed_table = type_action.Type("height", "FLOAT").execute(sample_table, environment)
    action = filter_action.Filter("height", ">", 1.8)
    returned_table = action.execute(typed_table, environment)

    assert returned_table.rows == [("Peter", "1992-12-14", 1.98)]


def test_filter_unknown_column_raises_runtime_error(sample_table):
    action = filter_action.Filter("does_not_exist", "=", "Jane")
    environment = execute.create_environment()

    with pytest.raises(errors.TDTRuntimeError):
        action.execute(sample_table, environment)


def test_filter_incompatible_types_raises_runtime_error(sample_table):
    action = filter_action.Filter("name", ">", 5000)
    environment = execute.create_environment()

    with pytest.raises(errors.TDTRuntimeError):
        action.execute(sample_table, environment)


def test_filter_less_than_or_equal(sample_table):
    typed_table = type_action.Type("height", "FLOAT").execute(sample_table, {})

    action = filter_action.Filter("height", "<=", 1.72)
    returned_table = action.execute(typed_table, {})

    assert returned_table.rows == [("Jane", "2002-01-01", 1.72)]


def test_filter_invalid_operator_raises_runtime_error(sample_table):
    action = filter_action.Filter("name", "%", "Jane")
    with pytest.raises(errors.TDTRuntimeError):
        action.execute(sample_table, {})
