import csv
import datetime

from tdtool import errors

TYPE_DICT = {
    "STRING": str,
    "INT": int,
    "FLOAT": float,
    "DATE": datetime.date,
}


VALID_FILTER_OPERATORS = {"=", "<>", "<", "<=", ">", ">="}
VALID_SET_OPERATORS = {"+", "-", "*", "/"}


class Table:
    def __init__(self):
        self.columns = []
        self.types = []
        self.rows = []

    @classmethod
    def from_csv(cls, filename):
        table = cls()
        with open(filename, encoding="utf8") as f:
            reader = csv.reader(f)
            table.columns = next(reader)
            table.types = [str] * len(table.columns)
            table.rows = [tuple(row) for row in reader]
        return table

    def to_csv(self, filename):
        with open(filename, "wt", encoding="utf8") as f:
            writer = csv.writer(f)
            writer.writerow(self.columns)
            for row in self.rows:
                writer.writerow(row)

    def print_table(self, rows=None):
        if rows is None:
            rows_to_print = self.rows
        elif rows > 0:
            rows_to_print = self.rows[:rows]
        else:
            rows_to_print = self.rows[rows:]
        columns_width = []
        for i, col in enumerate(self.columns):
            width = len(str(col))
            for row in rows_to_print:
                width = max(width, len(str(row[i])))
            columns_width.append(width)
        header = " | ".join(
            f"{col:<{columns_width[i]}}" for i, col in enumerate(self.columns)
        )
        print(header)
        for row in rows_to_print:
            print(
                " | ".join(
                    f"{str(value):<{columns_width[i]}}" for i, value in enumerate(row)
                )
            )
        print(f"(Rows count: {len(rows_to_print)})")

    def _get_column_index(self, column):
        try:
            return self.columns.index(column)
        except ValueError:
            raise errors.TDTRuntimeError(
                f"Failed: <{column}> column is not a valid column in {self.columns}."
            )

    def change_type(self, column, type_name):
        """
        Return a new table with the column type changed if possible else raise TDTRuntimeError.
        """
        column_index = self._get_column_index(column)
        target_type = TYPE_DICT[type_name]
        new_rows = []
        for row_index, row in enumerate(self.rows):
            value = row[column_index]
            try:
                if target_type is datetime.date:
                    new_value = datetime.date.fromisoformat(value)
                else:
                    new_value = target_type(value)
            except ValueError:
                raise errors.TDTRuntimeError(
                    f"Failed: cannot convert {value} in row {row_index} of column {column} to {type_name}"
                )
            new_rows.append(row[:column_index] + (new_value,) + row[column_index + 1 :])
        new_table = Table()
        new_table.columns = list(self.columns)
        new_table.types = list(self.types)
        new_table.types[column_index] = target_type
        new_table.rows = new_rows
        return new_table

    def drop_column(self, column):
        column_index = self._get_column_index(column)
        new_rows = []
        for row in self.rows:
            new_row = row[:column_index] + row[column_index + 1 :]
            new_rows.append(new_row)
        new_table = Table()
        new_table.columns = (
            self.columns[:column_index] + self.columns[column_index + 1 :]
        )
        new_table.types = self.types[:column_index] + self.types[column_index + 1 :]
        new_table.rows = new_rows
        return new_table

    def filter_column(self, column, operator, literal):
        column_index = self._get_column_index(column)
        new_rows = []
        for row in self.rows:
            value = row[column_index]
            if self._compute_operation(value, operator, literal):
                new_rows.append(row)
        new_table = Table()
        new_table.columns = list(self.columns)
        new_table.types = list(self.types)
        new_table.rows = new_rows
        return new_table

    def _assert_comparable_types(self, column_value, literal):
        column_type = type(column_value)
        literal_type = type(literal)
        numeric_types = (int, float)
        if column_type is literal_type:
            return
        if column_type in numeric_types and literal_type in numeric_types:
            return
        raise errors.TDTRuntimeError(
            f"Failed: {column_value} and {literal} are not comparable types."
        )

    def _assert_computable_types(self, column_value, operator, literal):
        column_type = type(column_value)
        literal_type = type(literal)
        numeric_types = (int, float)
        if column_type in numeric_types and literal_type in numeric_types:
            return
        if column_type is str and literal_type is str and operator == "+":
            return
        if (
            column_type is datetime.date
            and literal_type is datetime.date
            and operator == "-"
        ):
            return
        if column_type is datetime.date and literal_type is int and operator == "+":
            return
        raise errors.TDTRuntimeError(
            f"Failed: {column_value} and {literal} are not computable types."
        )

    def _compute_operation(self, column_value, operator, literal):
        if operator in VALID_SET_OPERATORS:
            self._assert_computable_types(column_value, operator, literal)
            column_type = type(column_value)
            literal_type = type(literal)
            if (
                column_type is datetime.date
                and literal_type is datetime.date
                and operator == "-"
            ):
                return (column_value - literal).days
            if column_type is datetime.date and literal_type is int and operator == "+":
                return column_value + datetime.timedelta(days=literal)
            if operator == "+":
                return column_value + literal
            if operator == "-":
                return column_value - literal
            if operator == "*":
                return column_value * literal
            if operator == "/":
                return column_value / literal
        elif operator in VALID_FILTER_OPERATORS:
            self._assert_comparable_types(column_value, literal)
            if operator == "=":
                return column_value == literal
            elif operator == "<>":
                return column_value != literal
            elif operator == "<":
                return column_value < literal
            elif operator == "<=":
                return column_value <= literal
            elif operator == ">":
                return column_value > literal
            elif operator == ">=":
                return column_value >= literal
        raise errors.TDTRuntimeError(f"Failed: {operator} is not a valid operator.")

    def set_column(self, new_column, column, operator, literal):
        column_index = self._get_column_index(column)
        new_values = [
            self._compute_operation(row[column_index], operator, literal)
            for row in self.rows
        ]
        new_table = Table()
        new_table.columns = list(self.columns) + [new_column]
        new_table.types = list(self.types) + [
            type(new_values[0]) if new_values else str
        ]
        new_table.rows = [
            row + (new_value,) for row, new_value in zip(self.rows, new_values)
        ]
        if new_column in self.columns:
            new_table = new_table.drop_column(new_column)
        return new_table

    def sort_table(self, column, ascending):
        column_index = self._get_column_index(column)
        rows_to_sort_by = [(row[column_index], row) for row in self.rows]
        rows_to_sort_by.sort(reverse=not ascending)
        new_rows = [row for _, row in rows_to_sort_by]
        new_table = Table()
        new_table.columns = list(self.columns)
        new_table.types = list(self.types)
        new_table.rows = new_rows
        return new_table

    def rename_column(self, column, new_column):
        column_index = self._get_column_index(column)
        if new_column in self.columns:
            raise errors.TDTRuntimeError(
                f"Failed: <{new_column}> is already a colummn name in {self.columns}."
            )
        new_table = Table()
        new_table.columns = list(self.columns)
        new_table.columns[column_index] = new_column
        new_table.types = list(self.types)
        new_table.rows = list(self.rows)
        return new_table

    def keep_columns(self, columns):
        for column in columns:
            if column not in self.columns:
                raise errors.TDTRuntimeError(
                    f"Failed: <{column}> column is not a valid column in {self.columns}."
                )
        new_table = Table()
        new_table.columns = list(columns)
        new_table.types = [self.types[self._get_column_index(col)] for col in columns]
        new_rows = []
        for row in self.rows:
            new_row = tuple(row[self._get_column_index(col)] for col in columns)
            new_rows.append(new_row)
        new_table.rows = new_rows
        return new_table

    def _assert_numeric_column(self, col, values):
        numeric_types = (int, float)
        if type(values[0]) not in numeric_types:
            raise errors.TDTRuntimeError(
                f"Failed: <{col}> is not a numeric column, cannot SUM/AVG."
            )

    def summarize_table(self, groups):
        if len(self.rows) == 0:
            raise errors.TDTRuntimeError(
                "Failed: cannot SUMMARIZE a table with zero rows."
            )
        new_columns = []
        new_types = []
        new_values = []
        for fn, col in groups:
            column_index = self._get_column_index(col)
            values = [row[column_index] for row in self.rows]
            if fn == "COUNT":
                result = len(values)
                result_type = int
            elif fn == "SUM":
                self._assert_numeric_column(col, values)
                result = sum(values)
                result_type = type(result)
            elif fn == "AVG":
                self._assert_numeric_column(col, values)
                result = sum(values) / len(values)
                result_type = type(result)
            elif fn == "MIN":
                result = min(values)
                result_type = type(result)
            elif fn == "MAX":
                result = max(values)
                result_type = type(result)
            else:
                raise errors.TDTRuntimeError(
                    f"Failed: <{fn}> is not a valid SUMMARIZE function."
                )
            new_columns.append(f"{fn.lower()}_{col}")
            new_types.append(result_type)
            new_values.append(result)
        new_table = Table()
        new_table.columns = new_columns
        new_table.types = new_types
        new_table.rows = [tuple(new_values)]
        return new_table

    def merge_table(self, other_label, other_table, column):
        left_index = self._get_column_index(column)
        right_index = other_table._get_column_index(column)

        left_type = self.types[left_index]
        right_type = other_table.types[right_index]

        numeric_types = (int, float)
        compatible = left_type is right_type or (
            left_type in numeric_types and right_type in numeric_types
        )
        if not compatible:
            raise errors.TDTRuntimeError(
                f"Failed: <{column}> has imcompatible types for MERGE: {left_type} and {right_type}."
            )

        renamed_right = other_table
        for col in other_table.columns:
            renamed_right = renamed_right.rename_column(col, f"{other_label}_{col}")

        for col in renamed_right.columns:
            if col in self.columns:
                raise errors.TDTRuntimeError(
                    f"Failed: <{col}> already exists, cannot MERGE."
                )
        right_index_renamed = renamed_right._get_column_index(f"{other_label}_{column}")
        new_rows = []
        for left_row in self.rows:
            left_value = left_row[left_index]
            for right_row in renamed_right.rows:
                right_value = right_row[right_index_renamed]
                if left_value == right_value:
                    new_rows.append(left_row + right_row)

        new_table = Table()
        new_table.columns = list(self.columns) + renamed_right.columns
        new_table.types = list(self.types) + list(renamed_right.types)
        new_table.rows = new_rows
        return new_table
