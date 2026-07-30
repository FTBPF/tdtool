import pathlib

import pytest

from tdtool.actions import rename
from tdtool.table import Table
from tdtool import errors


TEST_DATA_DIR = pathlib.Path(__file__).parent / "data"
TEST_PEOPLE_CSV = TEST_DATA_DIR / "people.csv"


@pytest.fixture
def sample_table():
    """
    Helper fixture to create a realistic table matching people.csv.
    """
    return Table.from_csv(TEST_PEOPLE_CSV)


def test_rename_to_existing_column_raises_runtime_error(sample_table):
    action = rename.Rename("birth", "name")
    with pytest.raises(errors.TDTRuntimeError):
        action.execute(sample_table, {})
