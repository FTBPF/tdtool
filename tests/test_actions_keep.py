import pathlib

import pytest

from tdtool.actions import keep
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


def test_keep_retains_only_listed_columns(sample_table):
    action = keep.Keep(["name"])
    environment = execute.create_environment()
    returned_table = action.execute(sample_table, environment)

    assert returned_table.columns == ["name"]
    assert returned_table.rows == [("Jane",), ("Peter",)]


def test_keep_preserves_given_order(sample_table):
    action = keep.Keep(["height", "name"])
    environment = execute.create_environment()
    returned_table = action.execute(sample_table, environment)

    assert returned_table.columns == ["height", "name"]
    assert returned_table.rows == [("1.72", "Jane"), ("1.98", "Peter")]


def test_keep_reorders_types_to_match_columns(sample_table):
    action = keep.Keep(["height", "name"])
    environment = execute.create_environment()
    returned_table = action.execute(sample_table, environment)

    assert returned_table.types == [str, str]


def test_keep_unknown_column_raises_runtime_error(sample_table):
    action = keep.Keep(["does_not_exist"])
    environment = execute.create_environment()

    with pytest.raises(errors.TDTRuntimeError):
        action.execute(sample_table, environment)
