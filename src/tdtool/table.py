import csv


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
            width = len(col)
            for row in rows_to_print:
                width = max(width, len(row[i]))
            columns_width.append(width)
        header = " | ".join(
            f"{col:<{columns_width[i]}}" for i, col in enumerate(self.columns)
        )
        print(header)
        for row in rows_to_print:
            print(
                " | ".join(
                    f"{value:<{columns_width[i]}}" for i, value in enumerate(row)
                )
            )
