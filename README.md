# Tabular Data Tool

Tabular Data Tool (`tdtool`) is a Python command-line tool that processes CSV files with programs written in TDT, a small line-oriented language for transforming tabular data. A TDT program loads CSV files, converts column types, derives new columns, filters, sorts, merges and summarizes tables, and prints or saves the result.

The tool works in two phases. It first compiles the program into a list of actions, checking the syntax without touching any CSV file, and then executes the actions in order. Tables are immutable: every action produces a new table instead of changing the old one. The tool uses only the Python standard library.

## Features

- Small line-oriented language with 12 actions: `LOAD`, `TYPE`, `SET`, `DROP`, `KEEP`, `RENAME`, `FILTER`, `SORT`, `MERGE`, `SUMMARIZE`, `PRINT` and `SAVE`.
- Four column types (`STRING`, `INT`, `FLOAT`, `DATE`), with `d"YYYY-MM-DD"` date literals checked when the program is compiled.
- Several named table slots in one program, so tables can be merged.
- Syntax errors are reported before any file is read.
- No third-party dependencies.
- 207 pytest tests, plus `ruff` format and lint checks, run locally and in GitHub Actions.

## Requirements

- Python 3.14+
- [uv](https://docs.astral.sh/uv/)

## Installation

```bash
git clone git@github.com:FTBPF/tdtool.git
cd tdtool
uv sync
```

## Quick Start

Run one of the example programs from the project root:

```bash
uv run tdtool examples/program.tdt
```

```text
name           | birth_date | postcode | height_cm
Liam Carter    | 2020-01-05 | 1000     | 149.0
Isabella Scott | 2021-07-30 | 2000     | 149.0
Ava Turner     | 2022-08-09 | 1000     | 148.0
Sophia Green   | 2020-10-01 | 5000     | 135.0
Emma Stone     | 2020-06-18 | 2000     | 120.0
Olivia Reed    | 2021-03-11 | 3000     | 110.00000000000001
Lucas King     | 2024-02-14 | 3000     | 95.0
(Rows count: 7)
```

## Usage

```bash
uv run tdtool <program>.tdt
```

The command takes exactly one argument, the path of a program file with the `.tdt` extension. It compiles the program and then executes it. The output depends on the program: tables printed on the terminal, CSV files written to disk, or both.

File names in `LOAD` and `SAVE` are relative to the directory where you run the command, not to the location of the `.tdt` file. That is why the example programs use paths like `examples/people.csv` and are run from the project root.

If anything goes wrong, the tool prints one error message and stops (see [Errors](#errors)).

## TDT Programs

- A program is a UTF-8 text file with the `.tdt` extension.
- Empty lines, and lines whose first non-whitespace character is `#`, are ignored.
- Every other line holds one action, optionally preceded by a slot label: `[label:] ACTION`.
- Keywords (`LOAD`, `FILTER`, `STRING`, `ON`, `ASC` and so on) are UPPERCASE.
- Slot labels and column names must start with a letter, cannot contain spaces, and are case sensitive.

### Slots

A program works on one or more table slots, identified by their label. All slots start empty. Each action reads the table in its slot, computes a new table and puts it back in the same slot. A line without a label uses the default slot, so a program that never uses labels works on a single table. Any action other than `LOAD` on an empty slot is an error.

### Types

| Type | Description | Literal examples |
|---|---|---|
| `STRING` | Text. The type every column has after `LOAD`. | `"quoted text"`, `""` |
| `INT` | Integer. | `42`, `-3` |
| `FLOAT` | Floating-point number. | `3.14`, `-0.5` |
| `DATE` | Calendar date in ISO `YYYY-MM-DD` form. | `d"2020-01-01"` |

A column only changes type when `TYPE` is applied to it. String literals can hold any text except a double quote. A literal with a `.` is read as a `FLOAT`, any other number as an `INT`.

### Actions

| Action | Syntax | What it does |
|---|---|---|
| `LOAD` | `LOAD "file.csv"` | Reads a CSV file (UTF-8, comma-delimited, with a header row) into the slot. Every column starts as `STRING`. |
| `TYPE` | `TYPE col TYPE_NAME` | Converts a column to `STRING`, `INT`, `FLOAT` or `DATE`. A value that cannot be converted stops the program. |
| `SET` | `SET newcol TO col operator literal` | Adds the column `newcol` (or overwrites it), computed for each row from `col` and a literal. |
| `DROP` | `DROP col` | Removes a column. |
| `KEEP` | `KEEP col1, col2, ...` | Keeps only the listed columns, in the given order. |
| `RENAME` | `RENAME col newcol` | Renames a column, keeping its position and type. The new name must not be in use. |
| `FILTER` | `FILTER col operator literal` | Keeps the rows where the comparison holds. Several `FILTER` lines in a row combine with AND. |
| `SORT` | `SORT col ASC` or `SORT col DESC` | Sorts the table by one column. |
| `MERGE` | `MERGE other ON col` | Joins the slot's table with the table in slot `other`, matching rows on `col`. |
| `SUMMARIZE` | `SUMMARIZE FN col, FN col, ...` | Reduces the table to a single row with one aggregate per listed column. |
| `PRINT` | `PRINT [rows]` | Prints the table on the terminal. |
| `SAVE` | `SAVE "file.csv"` | Writes the table to a CSV file, overwriting it if it exists. |

`LOAD` ignores whatever the slot held before. `PRINT` and `SAVE` do not change the table.

### `SET`

`SET` computes the new column from an existing column and a literal value:

| Column type | Operator | Literal type | Result type |
|---|---|---|---|
| `INT` / `FLOAT` | `+` `-` `*` `/` | `INT` / `FLOAT` | `INT` / `FLOAT` (`/` always gives `FLOAT`) |
| `STRING` | `+` | `STRING` | `STRING` (concatenation) |
| `DATE` | `-` | `DATE` | `INT` (days between the two dates) |
| `DATE` | `+` | `INT` | `DATE` (the date plus that many days) |

Any other combination is an execution error, so a column has to be converted with `TYPE` before it can be used in arithmetic. Arithmetic follows Python semantics, which is why a result such as `1.1 * 100` can show rounding noise, as in the Quick Start output above.

### `FILTER`

| Operator | Meaning |
|---|---|
| `=` | equal |
| `<>` | not equal |
| `<` | less than |
| `<=` | less than or equal to |
| `>` | greater than |
| `>=` | greater than or equal to |

All six operators work on all four types: strings compare in lexicographic order and dates chronologically. Only `INT` and `FLOAT` can be compared with each other. Any other mix of types is an execution error, so `FILTER height > 1` fails until `TYPE height FLOAT` has converted the column.

### `MERGE`

`MERGE` is an inner join. For every row of the slot's table (the left table), it finds the rows of the other slot's table (the right table) with the same value in `col`, and glues their columns side by side.

- A left row without a match is dropped, and so are right rows that match no left row.
- A left row matching several right rows is repeated once per match.
- Both tables must have a column named `col`, with compatible types.
- Every column from the right table, including its copy of `col`, is renamed `{other}_{name}`. If that name already exists on the left, the merge is an execution error.
- The right table is only read, never changed.

For example, `people: MERGE cities ON postcode` adds the columns `cities_postcode`, `cities_name` and `cities_population` to the `people` table.

### `SUMMARIZE`

Each result column is named `{fn}_{col}` with the function in lowercase, so `SUMMARIZE COUNT name, SUM salary` produces `count_name` and `sum_salary`. Use `RENAME` afterwards for friendlier headings.

| Function | Column type | Result type | Meaning |
|---|---|---|---|
| `COUNT` | any | `INT` | number of rows |
| `SUM` | `INT` / `FLOAT` | `INT` / `FLOAT` | sum of the values |
| `AVG` | `INT` / `FLOAT` | `FLOAT` | arithmetic mean |
| `MIN` | any | same as the column | smallest value |
| `MAX` | any | same as the column | largest value |

Asking for the same function on the same column twice is a compile error, and summarizing a table with no rows is an execution error.

### `PRINT`

`PRINT` shows the table with a header row, one line per row and a footer with the number of rows. Columns are left-aligned and separated by ` | `.

- `PRINT` shows every row.
- `PRINT 2` shows only the first 2 rows.
- `PRINT -2` shows only the last 2 rows.
- `PRINT 0` is a compile error.

## Examples

All three programs are in the `examples/` directory, together with their CSV files.

### Single slot

Loads people data, computes a `height_cm` column, and prints those born from 2020 onwards who are shorter than 150 cm, tallest first. This is the program behind the Quick Start output.

```text
LOAD "examples/people.csv"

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
```

### Several slots

Adds city information to the people data, based on postcode, and saves the people living in cities with more than 100,000 inhabitants.

```bash
uv run tdtool examples/second.tdt
```

```text
people: LOAD "examples/people.csv"
people: FILTER postcode <> ""

cities: LOAD "examples/cities.csv"
cities: FILTER postcode <> ""
cities: TYPE population INT

people: MERGE cities ON postcode
people: FILTER cities_population > 100000

# Tidy up the merged column names.
people: RENAME cities_name city
people: RENAME cities_population population

people: KEEP name, city, population
people: SORT name ASC
people: SAVE "examples/people_in_larger_cities.csv"
```

The program prints nothing. It writes `examples/people_in_larger_cities.csv`:

```text
name,city,population
Ava Turner,Lisbon,545000
Emma Stone,Porto,237000
Isabella Scott,Porto,237000
Liam Carter,Lisbon,545000
Lucas King,Coimbra,143000
Olivia Reed,Coimbra,143000
```

### Whole-table aggregate

Reports the number, total revenue and average size of the paid orders. `SUMMARIZE` names its columns `count_status`, `sum_amount` and `avg_amount`, and `RENAME` gives them friendlier headings.

```bash
uv run tdtool examples/third.tdt
```

```text
LOAD "examples/orders.csv"
TYPE amount FLOAT
FILTER status = "paid"
SUMMARIZE COUNT status, SUM amount, AVG amount
RENAME count_status orders
RENAME sum_amount revenue
RENAME avg_amount avg_order
PRINT
```

```text
orders | revenue | avg_order
6      | 816.48  | 136.08
(Rows count: 1)
```

## Errors

Any error stops the program. There are three kinds, each with its own prefix:

| Prefix | When | Example |
|---|---|---|
| `Failed:` | The command line is wrong or the program file cannot be read. | `Failed: Usage: tdtool <filename.tdt>` |
| `Compilation error:` | A line of the program is malformed. Nothing has been read or executed. | `Compilation error: Unknown action: FOOBAR` |
| `Execution error:` | A problem while running an action, such as a missing file, an unknown column or a value of the wrong type. | `Execution error: Failed: <nothere> column is not a valid column in ['name', 'birth_date', 'height', 'postcode'].` |

Compilation errors for an action with missing arguments include its usage:

```text
Compilation error: Action FILTER has missing arguments.
Usage: FILTER <column> <operator> <literal_value>
```

A failed `TYPE` conversion names the row and the offending value. Rows are counted from 0:

```text
Execution error: Failed: cannot convert Liam Carter in row 0 of column name to INT
```

Other errors you may meet:

- `d"..."` literals that are not valid ISO dates, and `PRINT 0` (compile time).
- Unknown actions, operators, types, sort directions and `SUMMARIZE` functions (compile time).
- A `LOAD` of a file that does not exist, or any action on an empty slot (execution).
- Comparing or computing with types that do not fit, such as `FILTER height > 1` on a `STRING` column (execution).
- A `MERGE` whose result would have two columns with the same name, or whose key columns have incompatible types (execution).
- `SUM` or `AVG` on a non-numeric column, and `SUMMARIZE` on a table with no rows (execution).

## Testing

```bash
uv run pytest
uv run pytest --cov=tdtool
```

The 207 tests in `tests/` follow the structure of the tool:

- `test_actions_*.py` run each action on a table and check the result and its errors.
- `test_compile_line_*.py` check how each kind of line is parsed, and `test_compile.py` and `test_compile_check_valid_literal.py` check whole programs and literals. None of them needs a CSV file.
- `test_execute.py` checks the execution loop, including the empty-slot error.
- `test_end_to_end.py` compiles and executes the example programs against the CSV files in `tests/data/` and checks what they print.

Every module is fully covered by the tests except the command-line entry point (`src/tdtool/__init__.py`), which brings the total to 96%.

GitHub Actions runs on every push to `main` and on every pull request (see `.github/workflows/all-in-one-ci-job.yml`). It checks the formatting and runs the static analysis of both `src/` and `tests/` with `ruff`, and then runs the tests:

```bash
uv run ruff format --check ./src/ ./tests/
uv run ruff check ./src/ ./tests/
uv run pytest
```

## Project Structure

```text
tdtool/
├── .github/workflows/
│   └── all-in-one-ci-job.yml
├── src/
│   └── tdtool/
│       ├── actions/
│       │   ├── __init__.py
│       │   ├── drop.py
│       │   ├── filter.py
│       │   ├── keep.py
│       │   ├── load.py
│       │   ├── merge.py
│       │   ├── print_action.py
│       │   ├── rename.py
│       │   ├── save.py
│       │   ├── set_action.py
│       │   ├── sort_action.py
│       │   ├── summarize.py
│       │   └── type_action.py
│       ├── __init__.py
│       ├── compile.py
│       ├── errors.py
│       ├── execute.py
│       └── table.py
├── tests/
│   └── data/
├── project/
│   └── README.md
├── examples/
├── pyproject.toml
└── README.md
```

- `__init__.py` – The command-line entry point: checks the argument, reads the program, compiles and executes it, and prints any error.
- `compile.py` – Turns the program text into a list of `(slot label, action)` pairs, checking the syntax and the literals. It never touches a CSV file.
- `execute.py` – Creates the environment (a dictionary from slot label to table) and runs the compiled program, action by action.
- `table.py` – The `Table` class: columns, types and rows, CSV reading and writing, printing, and the operations behind every action. Each operation returns a new table.
- `errors.py` – `TDTSyntaxError` (compile time) and `TDTRuntimeError` (execution time).
- `actions/` – One class per action, each with an `execute(input_table, environment)` method.
- `tests/` – The test suite, with its CSV files in `tests/data/`.
- `project/README.md` – The full specification of the TDT language that this project implements.
- `examples/` – Example programs and their CSV files.

---
Created by Francisco Figueiredo, 2026