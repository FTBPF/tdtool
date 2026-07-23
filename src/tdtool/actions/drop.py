class Drop:
    def __init__(self, col):
        self.col = col

    def __repr__(self):
        return f"Drop(column={self.col})"

    def __eq__(self, other):
        return self.col == other.col

    def execute(self, input_table, _environment):
        return input_table.drop_column(self.col)
