import pathlib

import pytest

from tdtool.actions import drop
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


def test_drop_removes_column(sample_table):
    action = drop.Drop("birth")
    environment = execute.create_environment()
    returned_table = action.execute(sample_table, environment)

    assert returned_table.columns == ["name", "height"]
    assert returned_table.types == [str, str]
    assert returned_table.rows == [
        ("Jane", "1.72"),
        ("Peter", "1.98"),
    ]


def test_drop_preserves_remaining_column_order(sample_table):
    action = drop.Drop("name")
    environment = execute.create_environment()
    returned_table = action.execute(sample_table, environment)

    assert returned_table.columns == ["birth", "height"]


def test_drop_does_not_mutate_original_table(sample_table):
    action = drop.Drop("birth")
    environment = execute.create_environment()
    action.execute(sample_table, environment)

    assert sample_table.columns == ["name", "birth", "height"]


def test_drop_unknown_column_raises_runtime_error(sample_table):
    action = drop.Drop("does_not_exist")
    environment = execute.create_environment()

    with pytest.raises(errors.TDTRuntimeError):
        action.execute(sample_table, environment)
