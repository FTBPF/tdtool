from tdtool import table


class Load:
    def __init__(self, filename):
        self.filename = filename

    def __eq__(self, other):
        return self.filename == other.filename

    def execute(self, _input_table, _environment):
        """
        Returns a new Table loaded from this action's filename.
        """
        return table.Table.from_csv(self.filename)
