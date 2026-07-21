from tdtool import errors
from tdtool import table


class Load:
    def __init__(self, filename):
        self.filename = filename

    def __repr__(self):
        return f"Load(filename={self.filename})"

    def __eq__(self, other):
        return self.filename == other.filename

    def execute(self, _input_table, _environment):
        """
        Returns a new Table loaded from this action's filename.
        """
        try:
            return table.Table.from_csv(self.filename)
        except FileNotFoundError:
            raise errors.TDTRuntimeError(f"Could not load filename: <{self.filename}>.")
