import csv
import datetime
from tdtool import errors

TYPE_DICT = {
    "STRING": str,
    "INT": int,
    "FLOAT": float,
    "DATE": datetime.date,
}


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

    def change_type(self, column, type_name):
        """
        Return a new table with the column type changed if possible else raise TDTRuntimeError.
        """
        if column not in self.columns:
            raise errors.TDTRuntimeError(
                f"Failed: <{column}> column is not a valid column in {self.columns}."
            )
        column_index = self.columns.index(column)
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

    def do_op(self, column_value, operator, literal):
        column_type = type(column_value)
        literal_type = type(literal)
        numeric_types = (int, float)
        if column_type is literal_type:
            compatible = True
        elif column_type in numeric_types and literal_type in numeric_types:
            compatible = True
        else:
            compatible = False
        if not compatible:
            raise errors.TDTRuntimeError(
                f"Failed: {column_value} and {literal} are not comparable types."
            )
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
        else:
            raise errors.TDTRuntimeError(f"Failed: {operator} is not a valid operator.")

    def filter_column(self, column, operator, literal):
        if column not in self.columns:
            raise errors.TDTRuntimeError(
                f"Failed: <{column}> column is not a valid column in {self.columns}."
            )
        column_index = self.columns.index(column)
        new_rows = []
        for row in self.rows:
            value = row[column_index]
            if self.do_op(value, operator, literal):
                new_rows.append(row)
        new_table = Table()
        new_table.columns = list(self.columns)
        new_table.types = list(self.types)
        new_table.rows = new_rows
        return new_table

    def drop_column(self, column):
        if column not in self.columns:
            raise errors.TDTRuntimeError(
                f"Failed: <{column}> column is not a valid column in {self.columns}."
            )
        column_index = self.columns.index(column)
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
