class Keep:
    def __init__(self, columns):
        self.columns = columns

    def __repr__(self):
        return f"Keep(columns={self.columns})"

    def __eq__(self, other):
        return self.columns == other.columns

    def execute(self, input_table, _environment):
        return input_table.keep_columns(self.columns)
