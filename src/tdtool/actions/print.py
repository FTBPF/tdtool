class Print:
    def __init__(self, rows=None):
        self.rows = rows

    def __eq__(self, other):
        return self.rows == other.rows
    

    def execute(self, input_table, _environment):
        """
        ...
        """
        ...
        return input_table
