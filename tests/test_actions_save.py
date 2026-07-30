import pathlib

import pytest

from tdtool.actions import save
from tdtool.table import Table
from tdtool import execute


TEST_DATA_DIR = pathlib.Path(__file__).parent / "data"
TEST_PEOPLE_CSV = TEST_DATA_DIR / "people.csv"


@pytest.fixture
def sample_table():
    """
    Helper fixture to create a realistic table matching people.csv.
    """
    return Table.from_csv(TEST_PEOPLE_CSV)


def test_save_writes_file(sample_table, tmp_path):
    output_path = tmp_path / "out.csv"
    action = save.Save(str(output_path))
    environment = execute.create_environment()

    action.execute(sample_table, environment)

    assert output_path.exists()


def test_save_returns_input_table_unchanged(sample_table, tmp_path):
    output_path = tmp_path / "out.csv"
    action = save.Save(str(output_path))
    environment = execute.create_environment()

    returned_table = action.execute(sample_table, environment)

    assert returned_table is sample_table


def test_save_overwrites_existing_file(sample_table, tmp_path):
    output_path = tmp_path / "out.csv"
    output_path.write_text("old content that should be overwritten")

    action = save.Save(str(output_path))
    environment = execute.create_environment()
    action.execute(sample_table, environment)

    reloaded_table = Table.from_csv(output_path)
    assert reloaded_table.columns == sample_table.columns
