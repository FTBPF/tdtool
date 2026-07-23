class Filter:
    def __init__(self, col, op, literal):
        self.col = col
        self.op = op
        self.literal = literal

    def __repr__(self):
        return f"Filter(column={self.col}, operator={self.op}, literal={self.literal})"

    def __eq__(self, other):
        return (
            self.col == other.col
            and self.op == other.op
            and self.literal == other.literal
        )

    def execute(self, input_table, _environment):
        return input_table.filter_column(self.col, self.op, self.literal)
