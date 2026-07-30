from tdtool import errors


class Merge:
    def __init__(self, other_label, column):
        self.other_label = other_label
        self.column = column

    def __repr__(self):
        return f"Merge(other_label={self.other_label}, column={self.column})"

    def __eq__(self, other):
        return self.other_label == other.other_label and self.column == other.column

    def execute(self, input_table, environment):
        other_table = environment.get(self.other_label)
        if not self.other_label or other_table is None:
            raise errors.TDTRuntimeError(
                f"Failed: <{self.other_label}> is empty, cannot MERGE with this slot."
            )
        return input_table.merge_table(self.other_label, other_table, self.column)
