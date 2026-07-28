class Sort:
    def __init__(self, column, ascending):
        self.column = column
        self.ascending = ascending

    def __repr__(self):
        return f"Sort(column={self.column}, ascending={self.ascending})"

    def __eq__(self, other):
        return self.column == other.column and self.ascending == other.ascending

    def execute(self, input_table, environment):
        return input_table.sort_table(self.column, self.ascending)
    