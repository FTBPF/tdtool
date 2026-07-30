class Save:
    def __init__(self, filename):
        self.filename = filename

    def __repr__(self):
        return f"Save(filename={self.filename})"

    def __eq__(self, other):
        return self.filename == other.filename

    def execute(self, input_table, _environment):
        input_table.to_csv(self.filename)
        return input_table
