class Print:
    def __init__(self, rows=None):
        self.rows = rows

    def __repr__(self):
        return f"Print(rows={self.rows})"

    def __eq__(self, other):
        return self.rows == other.rows

    def execute(self, input_table, _environment):
        """
        Prints the input table to standard output and returns it unchanged
        """
        input_table.print_table(self.rows)
        return input_table
