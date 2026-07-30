import pathlib

import pytest

from tdtool.actions import filter as filter_action
from tdtool.actions import type_action
from tdtool.actions import summarize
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


def test_summarize_sum_on_non_numeric_column_raises_runtime_error(sample_table):
    action = summarize.Summarize([("SUM", "name")])
    environment = execute.create_environment()

    with pytest.raises(errors.TDTRuntimeError):
        action.execute(sample_table, environment)


def test_summarize_avg_on_non_numeric_column_raises_runtime_error(sample_table):
    action = summarize.Summarize([("AVG", "name")])
    environment = execute.create_environment()

    with pytest.raises(errors.TDTRuntimeError):
        action.execute(sample_table, environment)


def test_summarize_zero_rows_raises_runtime_error(sample_table):
    environment = execute.create_environment()
    filtered_table = filter_action.Filter("name", "=", "NoOneWithThisName").execute(
        sample_table, environment
    )
    action = summarize.Summarize([("COUNT", "name")])
    with pytest.raises(errors.TDTRuntimeError):
        action.execute(filtered_table, environment)


def test_summarize_min_max(sample_table):
    typed_table = type_action.Type("height", "FLOAT").execute(sample_table, {})

    action = summarize.Summarize([("MIN", "height"), ("MAX", "height")])
    returned_table = action.execute(typed_table, {})

    assert returned_table.columns == ["min_height", "max_height"]
    assert returned_table.rows == [(1.72, 1.98)]


def test_summarize_table_invalid_function_raises_runtime_error(sample_table):
    with pytest.raises(errors.TDTRuntimeError):
        sample_table.summarize_table([("WRONG", "name")])
