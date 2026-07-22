import pathlib
import pytest


from tdtool.actions import print_action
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


def test_print_all_rows(sample_table, capsys):
    action = print_action.Print(rows=None)
    environment = execute.create_environment()
    returned_table = action.execute(sample_table, environment)
    assert returned_table is sample_table
    captured = capsys.readouterr()
    assert "Jane" in captured.out
    assert "Peter" in captured.out


def test_print_with_positive_limit(sample_table, capsys):
    action = print_action.Print(rows=1)
    environment = execute.create_environment()
    action.execute(sample_table, environment)
    captured = capsys.readouterr()
    assert "Jane" in captured.out
    assert "Peter" not in captured.out


def test_print_with_negative_limit(sample_table, capsys):
    action = print_action.Print(rows=-1)
    environment = execute.create_environment()
    action.execute(sample_table, environment)
    captured = capsys.readouterr()
    assert "Jane" not in captured.out
    assert "Peter" in captured.out
