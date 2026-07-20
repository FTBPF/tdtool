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
        print(self.columns)
        print(rows_to_print)
