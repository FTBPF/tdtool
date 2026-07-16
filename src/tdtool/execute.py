from . import errors


def create_environment():
    """
    Creates and returns a blank execution environment.
    """
    print("TODO: create and return a blank execution environmnent")


def execute_program(program, environment):
    """
    Executes the given `program` which is a list of (slot_label, action_object) tuples
    in the context of the given `environment`.

    May raise TDTRuntimeError.
    """
    print(f"TODO: execute {program=} in {environment=}")
