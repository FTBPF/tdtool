import csv


class Table:
    def __init__(self):
        # tuple based rows?
        self.columns = ...  # list of columns names: ["id", "name", "rank"]
        self.types = ...    # list of column types: [int, str, float]
        self.rows = ...     # list of tuples
                            # [ (1, "Joana", 2.2), (4, "Pedro", 4.9), ... ]

    @classmethod
    def from_csv(cls, filename):
        table = cls()
        ...
        return table
    
    def to_csv(self, filename):
        ...
