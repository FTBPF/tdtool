class Type:
    def __init__(self, column, type_name):
        self.column = column
        self.type_name = type_name

    def __repr__(self):
        return f"Type(column={self.column} type_name={self.type_name})"

    def __eq__(self, other):
        return self.column == other.column and self.type_name == other.type_name

    def execute(self, input_table, _environment):
        """
        Returns a new table with the updated type_name for column.
        """
        input_table.change_type(self.column, self.type_name)
        return input_table
