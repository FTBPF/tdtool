import pathlib

from tdtool import execute
from tdtool.actions import load


TEST_DATA_DIR = pathlib.Path(__file__).parent / "data"
TEST_PEOPLE_CSV = TEST_DATA_DIR / "people.csv"


def test_created_environemtn_has_length_zero():

    environment = execute.create_environment()
    assert len(environment) == 0


def test_minimal_program_with_comments():

    slot_label = ""
    program = [
        (slot_label, load.Load(TEST_PEOPLE_CSV)),
    ]
    environment = execute.create_environment()
    execute.execute_program(program, environment)

    table = environment[slot_label]
    assert table.columns == ["name", "birth", "height"]
    assert table.types == [str, str, str]
    assert table.rows == [
        ("Jane", "2002-01-01", "1.72"),
        ("Peter", "1992-12-14", "1.98"),
    ]
