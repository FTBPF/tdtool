import pathlib

import pytest

from tdtool.actions import sort_action
from tdtool.actions import type_action
from tdtool.table import Table
from tdtool import errors
from tdtool import execute


TEST_DATA_DIR = pathlib.Path(__file__).parent / "data"
TEST_EMPLOYEES_CSV = TEST_DATA_DIR / "employees.csv"


@pytest.fixture
def sample_table():
    """
    Helper fixture to create a realistic table matching employees.csv.
    """
    return Table.from_csv(TEST_EMPLOYEES_CSV)


def test_sort_name_asc(sample_table):
    action = sort_action.Sort("name", True)
    environment = execute.create_environment()
    returned_table = action.execute(sample_table, environment)

    assert returned_table.rows[0][returned_table.columns.index("name")] == "Alice"
    assert returned_table.rows[-1][returned_table.columns.index("name")] == "Eve"


def test_sort_name_desc(sample_table):
    action = sort_action.Sort("name", False)
    environment = execute.create_environment()
    returned_table = action.execute(sample_table, environment)

    assert returned_table.rows[0][returned_table.columns.index("name")] == "Eve"


def test_sort_salary_desc_after_typing(sample_table):
    environment = execute.create_environment()
    typed_table = type_action.Type("salary", "FLOAT").execute(sample_table, environment)

    action = sort_action.Sort("salary", False)
    returned_table = action.execute(typed_table, environment)

    assert returned_table.rows[0][returned_table.columns.index("name")] == "Diana"


def test_sort_does_not_mutate_original_table(sample_table):
    action = sort_action.Sort("name", True)
    environment = execute.create_environment()
    action.execute(sample_table, environment)

    assert sample_table.rows[0][sample_table.columns.index("name")] == "Alice"


def test_sort_unknown_column_raises_runtime_error(sample_table):
    action = sort_action.Sort("does_not_exist", True)
    environment = execute.create_environment()

    with pytest.raises(errors.TDTRuntimeError):
        action.execute(sample_table, environment)
