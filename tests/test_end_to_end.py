import contextlib
import pathlib
import os

from tdtool import compile
from tdtool import execute


@contextlib.contextmanager
def working_directory(dirname):
    save = os.getcwd()
    try:
        os.chdir(dirname)
        yield
    finally:
        os.chdir(save)


TEST_DATA_DIR = pathlib.Path(__file__).parent / "data"


def test_first_example_program(capsys):

    program = """
        LOAD "people.csv"

        # Columns are loaded as strings, the TYPE action converts them.
        TYPE birth_date DATE
        TYPE height FLOAT

        # Create a new `height_cm` column holding the result of the computation.
        SET height_cm TO height * 100

        # Remove unwanted columns, now.
        DROP height

        # Include only records for people born on or after 2020-01-01 and shorter than 150cm.
        FILTER birth_date >= d"2020-01-01"
        FILTER height_cm < 150

        # Sort the records
        SORT height_cm DESC

        # Print the resulting table
        PRINT
    """

    compiled_program = compile.compile_program(program)
    environment = execute.create_environment()
    with working_directory(TEST_DATA_DIR):
        execute.execute_program(compiled_program, environment)

    captured = capsys.readouterr()
    expected = """
        line 1
        line 2
        line 3
    """
    assert captured == expected
