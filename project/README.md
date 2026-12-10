# Tabular Data Tool

Tabular Data Tool processes CSV file tabular data
according to programs written in the TDT language.

TDT programs are text files that are executed in the CLI with:

```
tdtool program.tdt
```

This compiles the program first, and then executes it:
the output depends on the program and can be one or more CSV files
as well as printed output on the terminal.


## TDT Programs

* UTF-8 encoded text files with `.tdt` extension, with zero or more lines.
* Empty lines and lines whose first non-whitespace character is `#` are ignored.
* Otherwise, each line contains one (optionally labelled) action formatted like `[{label}:] {action}`.


## TDT Program Execution

* The execution environment consists of one or more Table slots, identified by their label.
* All Table slots are initially empty.
* Each `{action}` reads the labelled slot's table, computes a new Table, and updates the slot with it.
* Actions with no label are associated to the default slot.


## Examples

### Single-slot program

Loads people data, computes a `height_cm` column, and prints those born from 2020 onwards
who are shorter than 150 cm, tallest first.

```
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
```

### Multi-slot program

Adds city information to people data, based on postcode.
Produces a file containing people living in cities with a population >= 100,000.

```
people: LOAD "people.csv"
people: FILTER postcode <> ""

cities: LOAD "cities.csv"
cities: FILTER postcode <> ""
cities: TYPE population INT

people: MERGE cities ON postcode
people: FILTER cities_population > 100000

# Tidy up the merged column names.
people: RENAME cities_name city
people: RENAME cities_population population

people: KEEP name, city, population
people: SORT name ASC
people: SAVE "people_in_larger_cities.csv"
```

### Whole-table aggregate

Reports the count, total revenue, and average size of paid orders.
`SUMMARIZE` auto-names its columns (`count_status`, `sum_amount`, `avg_amount`),
so `RENAME` gives them friendlier headings before printing.

```
LOAD "orders.csv"
TYPE amount FLOAT
FILTER status = "paid"
SUMMARIZE COUNT status, SUM amount, AVG amount
RENAME count_status orders
RENAME sum_amount revenue
RENAME avg_amount avg_order
PRINT
```


## Lexical Rules

* **Keywords** -
  actions like `LOAD`, `FILTER`, etc.,
  types like `STRING`, `INT`, `FLOAT`, and `DATE`,
  and structural words, like `TO`, `ON`, `ASC`, or `DESC`,
  are UPPERCASE.
* **Identifiers** -
  slot labels and column names
  must start with a letter,
  cannot contain spaces,
  and are case sensitive.
* **Typed literals** -
  `d"YYYY-MM-DD"` is a DATE literal and the ISO format is verified at compile time.
* **Whitespace** between tokens (spaces or tabs) is insignificant.
* **Line comments** - a line whose first non-whitespace character is `#` is a comment.
* **Blank lines** - a whitespace only line is ignored.


## Types

| Type     | Description                                      | Literal examples        |
|----------|--------------------------------------------------|-------------------------|
| `STRING` | Text; the default type for LOADed columns values | `"quoted text"`, `""`   |
| `INT`    | Integer                                          | `42`, `-3`              |
| `FLOAT`  | Floating-point number                            | `3.14`, `-0.5`          |
| `DATE`   | Calendar date in ISO `YYYY-MM-DD` form           | `d"2020-01-01"`         |

* A column's type only changes when `TYPE` is applied to it.
* STRING literals contain any UTF-8 text except `"`.


## Actions

Each action operates on the labelled slot on its own line,
and replaces that slot's table with the result.
`LOAD`, `PRINT` and `SAVE` are the exceptions:
the first one ignores an existing table,
the others don't modify the existing table.

### LOAD

```
LOAD "filename.csv"
```

* Reads the CSV file and loads it as the slot's table.
* CSV files are assumed UTF-8, comma-delimited, with a header row and standard CSV quoting.
* All columns start as STRING: apply `TYPE` afterwards to convert.
* Column names must comply with the **Lexical Rules** above.


### TYPE

```
TYPE col TYPE_NAME
```

* Converts the named column to the given TYPE_NAME.
* A row whose value cannot be converted halts the program
  with an error identifying the row and offending value.
* To convert multiple columns, use several `TYPE` lines.


### SET

```
SET newcol TO col operator LITERAL_VALUE
```

* Creates `newcol` (overwrites it if it exists) by evaluating `col operator LITERAL_VALUE` for each row.
* The resulting column's type follows from the operator used.

Available operators:

| Left column type | Operator  | Right literal value type | Result type       |
|------------------|-----------|--------------------------|-------------------|
| INT / FLOAT      | `+ - * /` | INT / FLOAT              | INT / FLOAT       |
| STRING           | `+`       | STRING                   | STRING (concat)   |
| DATE             | `-`       | DATE (`d"YYYY-MM-DD"`)   | INT (day count)   |
| DATE             | `+`       | INT (day count)          | DATE              |

* Numeric arithmetic follows Python 3 semantics: `/` always returns FLOAT;
  the other operators preserve INT unless a FLOAT is involved.
* Other left / right column type combinations should trigger runtime errors.


### DROP

```
DROP col
```

* Removes the named column.
* Referencing a column that does not exist is a runtime error.
* To remove multiple columns, use several `DROP` lines.


### KEEP

```
KEEP col1, col2, ...
```

* Retains only the listed columns, in the given order.
* Referencing columns that do not exist is a runtime error.


### RENAME

```
RENAME col newcol
```

* Renames column `col` to `newcol`, keeping its position and type unchanged.
* Renaming a non-existent column is a runtime error.
* If `newcol` is already the name of another column, the rename is a runtime error.
* Especially handy after `MERGE` or `SUMMARIZE`, whose columns get mechanical names
  (`{label}_{name}` and `{fn}_{col}`) that are often worth shortening.


### FILTER

```
FILTER col operator LITERAL_VALUE
```

* Keeps rows for which the comparison holds.
* Multiple `FILTER` lines on the same slot compose as AND.
* Filtering a non-existing column is a runtime error.

Available operators:

| Operator | Meaning                  |
|----------|--------------------------|
| `=`      | equal                    |
| `<>`     | not equal                |
| `<`      | less than                |
| `<=`     | less than or equal to    |
| `>`      | greater than             |
| `>=`     | greater than or equal to |

* All comparisons work on all four types.
* STRING comparisons use Python's lexicographic order.
* DATE comparisons are chronological.
* Cross-type comparisons, except between INT and FLOAT, are runtime errors.


### SORT

```
SORT col ASC
SORT col DESC
```

* Sorts the table by the single named column.
* Sorting by non-existing column is a runtime error.


### MERGE

```
MERGE other_label ON col
```

`MERGE` combines the slot's table (the *left* table) with another slot's table
(the *right* table, named by `other_label`) into a single wider table.

For each row in the left table, it finds the rows in the right table that have the
**same value** in the shared column `col`, and glues their columns together side by side.
`col` is the *matching column*: it tells `MERGE` which left row corresponds to which right row.

For example, with these two tables and `MERGE depts ON department_id`:

```
left (people)                     right (depts)
name     department_id            department_id  department_name
Alice    1                        1              Engineering
Bob      2                        2              Sales
Charles  2

result
name     department_id  depts_department_id  depts_department_name
Alice    1              1                    Engineering
Bob      2              2                    Sales
Charles  2              2                    Sales
```

Rules:

* A left row is kept **only if** it has at least one matching right row; left rows
  with no match are dropped, and so are right rows that match no left row.
  (This is what "inner join" means: only rows that match on both sides survive.)
* If a left value matches several right rows, the left row is repeated once per match.
* Both tables must contain a column named `col`, and its type must be compatible on both sides.
* Every column coming from the right table - **including its copy of `col`** - is renamed
  `{other_label}_{original_name}` in the result, so it never collides with a left column.
  If such a name already exists on the left, the merge is a runtime error.
* The left table's columns keep their original names.
* The table from `other_label` is only read; it is left untouched.


### SUMMARIZE

```
SUMMARIZE FN col, FN col, ...
```

Replaces the slot's table with a single-row table containing one column per summary.
Each result column is auto-named `{fn}_{col}`, lowercase: for example
`SUMMARIZE COUNT name, SUM salary` produces columns `count_name` and `sum_salary`.
Use `RENAME` afterwards for friendlier headings.

| Function | Argument column type | Result type       | Meaning         |
|----------|----------------------|-------------------|-----------------|
| `COUNT`  | any type             | INT               | row count       |
| `SUM`    | INT / FLOAT          | INT / FLOAT       | sum of values   |
| `AVG`    | INT / FLOAT          | FLOAT             | arithmetic mean |
| `MIN`    | any type             | same as column    | minimum         |
| `MAX`    | any type             | same as column    | maximum         |

`COUNT` takes a column argument for syntactic consistency with the other aggregates; the argument itself is otherwise irrelevant (TDT has no NULL values).

* Two summaries that produce the same auto-name (same function on the same column) are a compile-time error.
* Summarizing a zero-row table is a runtime error: there is nothing to aggregate.


### PRINT

```
PRINT [rows]
```

* Displays the slot's current table on standard output as a legible aligned table, with a header row, the data rows, and a footer summarizing the row count.
* The optional `rows` argument is an INT literal:
  * When positive, only the first `rows` rows are shown.
  * When negative, only the last `|rows|` rows are shown.
  * `PRINT 0` is an error.
* When omitted, all rows are shown.
* `PRINT` does not modify the slot's table.


### SAVE

```
SAVE "filename.csv"
```

* Writes the slot's current table to the given CSV file, overwriting it if it exists.
* The file uses UTF-8, comma-delimited fields with standard CSV quoting and a header row.
* `SAVE` does not modify the slot's table.


## Errors

* Any error halts the program.
* Error messages identify the source `.tdt` file and line number,
  plus any relevant slot/row/column/value context.
* Common errors include:
  * A referenced label, column, or file does not exist.
  * A `TYPE` coercion fails on a value.
  * A `FILTER` or `SET` operator does not apply to the column's type.
  * A `d"..."` literal is not a valid ISO date (parse time).
  * A line is malformed.


## Deliberately Deferred

These are intentionally not part of the initial TDT language. Some will land in later sub-assignments; others are ideas left open for extension:

* A `BOOL` type.
* `OR` composition in `FILTER`.
* Grouped aggregation (`GROUP BY`).
* Multi-column `SORT`.
* Additional actions: `LIMIT`, `DISTINCT`.
* `col operator col` on the right-hand side of `SET`.
* A soft-fail keyword on `TYPE` that substitutes a default value on failure instead of halting.


## Implementation Guidance

TDT is small enough that a full lexer + parser toolkit is overkill.
The language has been shaped so that a beginner-approachable, line-oriented parser is sufficient.


### Overall Design

The tool works in two phases:

1. **Compile** -
   Read the `.tdt` file line by line and produce a `list` of `(label, Action)` pairs,
   one per program instruction.
   Compilation only checks structural syntax and validates parse-time literals
   (for example the ISO format inside `d"..."`).
   It does not touch any CSV file.
2. **Execute** -
   Set up an environment mapping slot labels to `Table` objects (all empty initially),
   then iterate over the compiled program and apply each action to `env[label]`.

The separation means a program can be fully compiled without any CSV file present (useful for tests),
 and it can be executed multiple times without re-parsing.


### Suggested Module Layout

* `__init__.py`
  * CLI entry point.
* `table.py`
  * The `Table` class.
  * Includes a `from_csv` class method for reading CSV files.
  * Includes `to_csv` and `print` instance methods for writing and displaying.
* `actions.py`
  * One class per action:
    `Load`, `Type`, `Set`, `Drop`, `Keep`, `Rename`, `Filter`, `Sort`, `Merge`, `Summarize`, `Print`, `Save`.
  * Every action class includes an `execute(input_table, env)` method that returns a `Table`.
* `compile.py`
  * A `compile_program` function that reads the file
    and returns the compiled program as a list of `(label, action-object)` tuples.
* `execute.py`
  * An `execute_program` function that takes in a compiled program and an environment,
    executes each action in the program, in sequence,
    updating the respective environment slot
    (taking a mutable environment as a parameter will facilitate testing, later).
* `errors.py`
  * Custom exception types, like `TDTSyntaxError` and `TDTRuntimeError` with helpful context.


### Compilation

Per-line pipeline (for non-blank, non-comment lines):

1. `str.partition(':')` splits on the *first* colon.
   Treat the left side as the label **only if**, once stripped,
   it is a single token that fits the identifier rules (a letter-led name, no whitespace);
   the right side is then the rest of the line.
   Otherwise the colon belongs to the action itself
   (for example inside a string literal like `"12:30"`),
   so the label is `""` and the whole line is the action.
2. Strip the (possibly empty) label and the rest of the line.
3. Peel the action name with `str.split(maxsplit=1)`.
4. Dispatch on the action name to a per-action parser.

Each per-action parser knows how many leading tokens to peel off using `str.split(maxsplit=N)`
and how to parse the tail.
Because quoted string literals only ever appear as the last token,
capping `maxsplit` leaves the entire literal - quotes, spaces, everything -
as a single string in your hand.

The per-action parse table:

| Action      | Split call                                     | What you get                                        |
|-------------|------------------------------------------------|-----------------------------------------------------|
| `LOAD`      | `split(maxsplit=1)`                            | `LOAD`, path token (still quoted)                   |
| `TYPE`      | `split()`                                      | `TYPE`, col, TYPE_NAME                               |
| `SET`       | `split(maxsplit=5)`                            | `SET`, new, `TO`, col, op, literal token            |
| `DROP`      | `split()`                                      | `DROP`, col                                         |
| `KEEP`      | `split(maxsplit=1)` then split tail on `,`     | `KEEP`, list of column names                        |
| `RENAME`    | `split()`                                      | `RENAME`, col, newcol                               |
| `FILTER`    | `split(maxsplit=3)`                            | `FILTER`, col, op, literal token                    |
| `SORT`      | `split()`                                      | `SORT`, col, `ASC` or `DESC`                        |
| `MERGE`     | `split()`                                      | `MERGE`, other, `ON`, col                           |
| `SUMMARIZE` | `split(maxsplit=1)` then split tail on `,`     | `SUMMARIZE`, list of `[FN, col]` groups             |
| `PRINT`     | `split()`                                      | `PRINT`, optional integer                           |
| `SAVE`      | `split(maxsplit=1)`                            | `SAVE`, path token (still quoted)                   |

Match on the resulting shape with a single `match`/`case` block, one `case` per action.
Each case constructs and returns the appropriate action object.

Parsing a LITERAL_VALUE (used by `FILTER` and `SET`) is a small helper:

* Starts with `d"` and ends with `"`:
  a DATE literal,
  validate the ISO `YYYY-MM-DD` format at parse time.
* Starts with `"` and ends with `"`:
  a STRING literal,
  strip the surrounding quotes.
* Otherwise,
  try `int(token)`; on `ValueError`, try `float(token)`.


### Execution

The environment is a dictionary from slot label to `Table` objects.
No labels exists, at the start.

Every action class exposes an `execute(input_table, env)` method that returns a `Table`.
Most actions ignore `env`,
except `Merge` that reads from it, to fetch its right-hand table.
The interpreter loop can then become something like:

```
for label, action in program:
    input_table = env.get(label)           # None if the slot is empty
    env[label] = action.execute(input_table, env)
```

A few consequences worth being deliberate about:

* **`Print` and `Save` must return their input table unchanged**, not `None`.
  The "does not modify the slot" invariant still holds -
  the returned table is literally the same object -
  and the interpreter loop stays uniform.
* **`Load` ignores its `input_table`.**
  The slot is normally empty when `Load` runs;
  `Load` produces a table from disk regardless of what (if anything) was there.
* **The empty-slot check is the interpreter's responsibility**, not each action's.
  Before executing an action, if it is not `Load` and the slot's current table is missing,
  raise a runtime error. Keeps the policy in one place.
* **`Merge` reaches into `env`** to look up the other slot's current table.
  It reads that table but never mutates it.
  The interpreter's empty-slot check only covers the slot being acted on,
  so `Merge` must itself raise a runtime error when `other_label` is absent or empty.


### Table Representation

A minimal `Table` needs three pieces of state:

* An **ordered list of column names**, so `KEEP`, `PRINT`, and `SAVE` preserve column order.
* A **mapping from column name to type name** (one of `STRING`, `INT`, `FLOAT`, `DATE`), which the interpreter consults at execution time to dispatch operators.
* A **list of rows**, each row itself a mapping from column name to typed value.

Storing rows as a list of row-mappings is the easiest shape for a first implementation to reason about;
walking the table row by row is exactly what the mental model expects.
The explicit column-name list captures order independently of any dictionary's insertion behaviour,
and the type mapping is what tells `FILTER`, `SET`, and `SUMMARIZE` how to compare or combine each column's values.

`Table` also owns three I/O methods, so no action needs to know about files or the terminal directly:

* `Table.from_csv(path)`: class method; the only way a `Table` is built from a file. Used by `Load.execute`.
* `table.to_csv(path)`: writes the table to a CSV file. Used by `Save.execute`.
* `table.print(rows)`: prints the table to standard output; `rows` is the optional head/tail argument (`None` for the full table). Used by `Print.execute`.


### Testing

Structure tests to reflect the two phases:

* **Compile tests**:
  Small `.tdt` snippets (as string literals in the test file, or as fixtures in `tests/programs/`).
  Assert that compilation produces the expected list of `(label, Action)` pairs. No CSV data files needed.
* **Execute tests**:
  Pair a `.tdt` file with fixture CSVs in `tests/data/`.
  Compile, execute, and assert on either the final `env` state
  (or the file that `SAVE` wrote, using `pytest`'s `tmp_path` for anything a program writes).
* **Error tests**:
  Assert that specific malformed programs raise the expected exception type with useful context (file, line, column, offending value).


### Possible Course

Build the language incrementally. Each step should ship end-to-end (compile + execute + tests).

1. `LOAD` and `PRINT` only. A program that loads a CSV and prints it verbatim; every column is STRING.
2. `TYPE` and `FILTER` (all six comparison operators). Introduce the literal parser and per-type comparison rules.
3. `SORT`, `DROP`, `KEEP`, `RENAME`. Programs can now meaningfully shape a single table.
4. `SET`, one operator family at a time (numeric, then string, then date arithmetic).
5. `SAVE`. Round-trip.
6. `MERGE`. Introduces a second slot and the `{label}_` renaming rule.
7. `SUMMARIZE`. Introduces the aggregate functions and the `{fn}_{col}` auto-naming rule.
8. Polish error messages until each one identifies the file, line, action, and (where relevant) column and offending value.

Each step is a real, testable, checkpointable increment:
one branch per step, per-PR CI running the tests,
merge on green.


## Acceptance

Two CSV fixtures under `tests/data/` cover the whole suite.
Both are used by the individual action tests
(via `MERGE` on the shared `department_id` column)
and by the end-to-end programs.

**employees.csv**

```
name,birth_date,salary,department_id
Alice,1990-05-14,52000,1
Bob,1985-11-02,68000.50,2
Charlie,1992-03-30,45000,1
Diana,1988-07-19,71000,3
Eve,1995-01-05,49500.75,2
```

**departments.csv**

```
department_id,department_name,budget
1,Engineering,500000
2,Sales,300000
3,Marketing,200000
```


### Individual action tests

For each action, verify at least the behaviour listed below.

* **LOAD**
  * Column names match the header row of `employees.csv`.
  * Row count is 5.
  * Every column has type `STRING`.
* **TYPE**
  * `TYPE salary FLOAT`: the type mapping records `FLOAT` and `salary` values are Python floats (e.g. `Bob`'s row has `68000.5`).
  * `TYPE birth_date DATE`: values are Python `date` objects.
  * `TYPE department_id INT`: values are Python ints.
  * Failing case: a column containing a value that cannot be converted raises a runtime error naming the row and the offending value.
* **SET**
  * Numeric: `SET annual TO salary * 12` (after `TYPE salary FLOAT`): column exists, is FLOAT, and `Alice`'s value is `624000.0`.
  * String concat: `SET tag TO name + " *"`: column is STRING; `Alice`'s value is `"Alice *"`.
  * Date subtraction: `SET age_days TO birth_date - d"2000-01-01"`: column is INT; the sign matches expectation.
  * Date offset: `SET reminder TO birth_date + 30`: column is DATE; each value is 30 days after `birth_date`.
* **DROP**
  * `DROP salary` removes exactly `salary`;
    every other column is unchanged;
    column order among the remaining columns is preserved.
  * Dropping a non-existent column raises an error.
* **KEEP**
  * `KEEP department_id, name` retains only those two columns, in that order.
  * Listing a non-existent column raises an error.
* **RENAME**
  * `RENAME salary pay` renames exactly that column,
    preserving its position and type;
    every other column is unchanged.
  * Renaming a non-existent column, or to a name already in use (e.g. `RENAME salary name`), raises an error.
* **FILTER** (one test per operator, against a typed column):
  * `FILTER salary > 50000` keeps 3 rows.
  * `FILTER salary >= 52000` keeps 3 rows.
  * `FILTER salary < 50000` keeps 2 rows.
  * `FILTER salary <= 49500.75` keeps 2 rows.
  * `FILTER department_id = 1` keeps 2 rows.
  * `FILTER department_id <> 1` keeps 3 rows.
  * `FILTER birth_date >= d"1990-01-01"` keeps 3 rows.
  * Two consecutive `FILTER` lines AND together:
    `FILTER salary > 50000` followed by `FILTER department_id = 2` keeps 1 row.
* **SORT**
  * `SORT name ASC`: first row is `Alice`, last row is `Eve`.
  * `SORT name DESC`:  first row is `Eve`.
  * `SORT salary DESC` (after typing): first row is `Diana`.
* **MERGE**
  * `TYPE department_id INT` on both slots,
     then `MERGE departments ON department_id`.
     The result has `name, birth_date, salary, department_id, departments_department_id, departments_department_name, departments_budget` (in that order).
  * Collision: pre-seed the left slot with a column already named `departments_budget` and confirm the merge raises an error.
* **SUMMARIZE**
  * `SUMMARIZE COUNT name`: single-row table, column `count_name = 5`.
  * `SUMMARIZE SUM salary` (after typing): single-row table, column `sum_salary = 285501.25`.
  * `SUMMARIZE AVG salary` (after typing): single-row table, column value is SUM / COUNT, and the result type is FLOAT.
  * `SUMMARIZE MIN salary, MAX salary`: single row with columns `min_salary = 45000.0` and `max_salary = 71000.0`.
* **PRINT**
  * `PRINT` with no argument writes the full table (5 data lines plus header and footer).
  * `PRINT 2` writes only the first 2 rows, along with the header and footer.
  * `PRINT -2` writes only the last 2 rows, along with the header and footer.
  * `PRINT 0` raises a parse-time error.
* **SAVE**
  * `SAVE "out.csv"` into `tmp_path`, then `Table.from_csv("out.csv")` on the result
    and assert the round-trip: same columns, same row values, same order.


### End-to-end program tests

Write a small handful of complete `.tdt` programs under `tests/programs/`,
compile and execute each,
and assert on the final environment state,
thus avoiding writing files during these tests.

* **filter_sort.tdt**
  ```
  LOAD "employees.csv"
  TYPE salary FLOAT
  FILTER salary > 50000
  SORT salary DESC
  ```
  Keep the higher earners, highest salary first.
  Assert on the final table's rows and their order.

* **derive_and_aggregate.tdt**
  ```
  LOAD "employees.csv"
  TYPE salary FLOAT
  SET annual TO salary * 12
  SUMMARIZE COUNT annual, AVG annual, MAX annual
  ```
  Derive an annualised salary, then reduce the table
  to a single summary row (columns `count_annual`, `avg_annual`, `max_annual`).
  Assert the single-row result.

* **join_project.tdt**
  ```
  people: LOAD "employees.csv"
  people: TYPE department_id INT

  depts: LOAD "departments.csv"
  depts: TYPE department_id INT

  people: MERGE depts ON department_id
  people: RENAME depts_department_name department
  people: RENAME depts_budget budget
  people: KEEP name, department, budget
  people: SORT name ASC
  ```
  Join employees to their departments, tidy the merged column
  names, and keep a readable projection.
  Assert on the final `people` table (columns, rows, and order).

* **date_math.tdt**
  ```
  LOAD "employees.csv"
  TYPE birth_date DATE
  SET days_since_2000 TO birth_date - d"2000-01-01"
  SORT days_since_2000 DESC
  PRINT
  ```
  Compute each birth date as a day offset from 2000-01-01
  (negative for births before it), most recent birth first,
  and print. Capture stdout and check the day counts.


### Error tests

Small snippets, no CSV needed for parse-time cases:

* **Parse-time**:
  Malformed line (`FOOBAR baz`), `d"not-a-date"`, `PRINT 0`, missing arguments (`FILTER foo`).
* **Runtime**:
  Referencing an empty slot with any action other than `LOAD`,
  a `TYPE` failure (assert the error message names the row and value),
  a `MERGE` collision (assert the error names the colliding column),
  a `SUMMARIZE` on a zero-row table (e.g. after a `FILTER` that matches nothing),
  and an unknown column in `DROP`, `KEEP`, `RENAME`, `FILTER`, or `SET`.


## Appendix: a `match`/`case` primer

Python's `match`/`case` is not C's `switch`.
C's `switch` compares one value against constant labels;
Python's `match` compares a value against *patterns* and,
as a bonus, pulls pieces out of the value into new variables.
That second part is what makes it a good fit for dispatching on a split action line.

Start from the list of tokens you get after splitting a line
(the "What you get" column of the parse table above).
Each `case` describes the *shape* of that list.
A bare name inside a pattern is not a value to compare against:
it is a variable that captures whatever sat in that position.

```
tokens = line.split()          # e.g. ['SORT', 'salary', 'DESC']

match tokens:
    case ["SORT", col, "ASC"]:
        # "SORT" and "ASC" are literals that must match exactly;
        # col captures the middle token, here "salary".
        return Sort(col, ascending=True)
    case ["SORT", col, "DESC"]:
        return Sort(col, ascending=False)
    case ["DROP", col]:
        return Drop(col)
    case _:
        # `_` is the wildcard: it matches anything, like `default:` in C.
        raise TDTSyntaxError(f"cannot parse: {line!r}")
```

Three things to notice:

* **String literals in a pattern must match exactly.**
  `"SORT"` only matches the token `SORT`; this is how you dispatch on the action name.
* **A plain name captures.**
  `col` matches any single token and binds it, so you can use it in the case body.
* **The list length is part of the pattern.**
  `["DROP", col]` matches a two-token list only;
  a `DROP` line with the wrong number of tokens falls through to `case _`,
  which is exactly where your "malformed line" error belongs.

That is all you need here.
`match`/`case` has richer patterns (guards with `if`, nested structures, `|` alternatives),
but the shape-plus-capture form above already covers every action in this project.
