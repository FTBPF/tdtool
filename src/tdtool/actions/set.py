class Set:
    def __init__(self, new_column, column, operator, literal):
        self.new_column = new_column
        self.column = column
        self.operator = operator
        self.literal = literal

    def __repr__(self):
        return f"Set(new_column={self.new_column}, column={self.column}, operator={self.operator}, literal={self.literal})"

    def __eq__(self, other):
        pass

    def execute(self, input_table, _environment):
        return input_table.set_column(
            self.new_column, self.column, self.operator, self.literal
        )
