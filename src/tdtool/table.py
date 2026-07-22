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