class Rename:
    def __init__(self, column, new_column):
        self.column = column
        self.new_column = new_column

    def __repr__(self):
        return f"Rename(column={self.column}, new_column={self.new_column})"

    def __eq__(self, other):
        return self.column == other.column and self.new_column == other.new_column

    def execute(self, input_table, _environment):
        return input_table.rename_column(self.column, self.new_column)
