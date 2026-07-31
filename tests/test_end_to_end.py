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
        LOAD "data.csv"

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
name           | birth_date | height_cm
Liam Carter    | 2020-01-05 | 149.0    
Isabella Scott | 2021-07-30 | 149.0    
Ava Turner     | 2022-08-09 | 148.0    
Sophia Green   | 2020-10-01 | 135.0    
Olivia Reed    | 2021-03-11 | 125.0    
Emma Stone     | 2020-06-18 | 120.0    
Lucas King     | 2024-02-14 | 95.0     
(Rows count: 7)
""".lstrip()
    assert captured.out == expected


def test_second_example_program(capsys):

    program = """
        people: LOAD "people-to-merge.csv"
        people: FILTER postcode <> ""

        cities: LOAD "cities-to-merge.csv"
        cities: FILTER postcode <> ""
        cities: TYPE population INT

        people: MERGE cities ON postcode
        people: FILTER cities_population > 100000

        # Tidy up the merged column names.
        people: RENAME cities_name city
        people: RENAME cities_population population

        people: KEEP name, city, population
        people: SORT name ASC
        people: PRINT
    """
    compiled_program = compile.compile_program(program)
    environment = execute.create_environment()
    with working_directory(TEST_DATA_DIR):
        execute.execute_program(compiled_program, environment)

    captured = capsys.readouterr()
    expected = """
name           | city    | population
Ava Turner     | Lisbon  | 545000    
Emma Stone     | Porto   | 237000    
Isabella Scott | Porto   | 237000    
Liam Carter    | Lisbon  | 545000    
Lucas King     | Coimbra | 143000    
Olivia Reed    | Coimbra | 143000    
(Rows count: 6)
""".lstrip()
    assert captured.out == expected


def test_third_example_program(capsys):

    program = """
        LOAD "orders.csv"
        TYPE amount FLOAT
        FILTER status = "paid"
        SUMMARIZE COUNT status, SUM amount, AVG amount
        RENAME count_status orders
        RENAME sum_amount revenue
        RENAME avg_amount avg_order
        PRINT
    """

    compiled_program = compile.compile_program(program)
    environment = execute.create_environment()
    with working_directory(TEST_DATA_DIR):
        execute.execute_program(compiled_program, environment)

    captured = capsys.readouterr()
    expected = """
orders | revenue | avg_order
6      | 816.48  | 136.08   
(Rows count: 1)
""".lstrip()
    assert captured.out == expected
