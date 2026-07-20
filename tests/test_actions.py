import pathlib
import pytest

from tdtool.actions import load
from tdtool.actions import print as print_action
from tdtool.table import Table


TEST_DATA_DIR = pathlib.Path(__file__).parent / "data"
TEST_PEOPLE_CSV = TEST_DATA_DIR / "people.csv"


def test_load_existing_file():

    action = load.Load(filename=TEST_PEOPLE_CSV)

    input_table = None
    environment = None
    table = action.execute(input_table, environment)

    assert table.columns == ["name", "birth", "height"]
    assert table.types == [str, str, str]
    assert table.rows == [
        ("Jane", "2002-01-01", "1.72"),
        ("Peter", "1992-12-14", "1.98"),
    ]


def test_load_non_existing_file():

    input_table = None
    environment = None

    action = load.Load(filename="this-file-does-not-exist")

    with pytest.raises(Exception):
        _ = action.execute(input_table, environment)


@pytest.fixture
def sample_table():
    """
    Helper fixture to create a realistic table matching people.csv.
    """
    return Table.from_csv(TEST_PEOPLE_CSV)


def test_print_all_rows(sample_table, capsys):
    action = print_action.Print(rows=None)
    environment = {}
    returned_table = action.execute(sample_table, environment)
    assert returned_table is sample_table
    captured = capsys.readouterr()
    assert "Jane" in captured.out
    assert "Peter" in captured.out


def test_print_with_positive_limit(sample_table, capsys):
    action = print_action.Print(rows=1)
    environment = {}
    action.execute(sample_table, environment)
    captured = capsys.readouterr()
    assert "Jane" in captured.out
    assert "Peter" not in captured.out
