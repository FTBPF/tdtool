class Filter:
    def __init__(self, column, operator, literal):
        self.column = column
        self.operator = operator
        self.literal = literal

    def __repr__(self):
        return f"Filter(column={self.column}, operator={self.operator}, literal={self.literal})"

    def __eq__(self, other):
        return (
            self.column == other.column
            and self.operator == other.operator
            and self.literal == other.literal
        )

    def execute(self, input_table, _environment):
        return input_table.filter_column(self.column, self.operator, self.literal)
