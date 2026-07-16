import pathlib

import pytest

from tdtool.actions import load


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
