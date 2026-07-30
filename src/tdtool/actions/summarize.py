class Summarize:
    def __init__(self, groups):
        self.groups = groups

    def __repr__(self):
        return f"Summarize(groups={self.groups})"

    def __eq__(self, other):
        return self.groups == other.groups

    def execute(self, input_table, _environment):
        return input_table.summarize_table(self.groups)
