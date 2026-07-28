class Drop:
    def __init__(self, column):
        self.column = column

    def __repr__(self):
        return f"Drop(column={self.column})"

    def __eq__(self, other):
        return self.column == other.column

    def execute(self, input_table, _environment):
        return input_table.drop_column(self.column)
