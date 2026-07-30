from .actions import load
from . import errors


def create_environment():
    """
    Creates and returns a blank execution environment.
    """
    return {}


def execute_program(program, environment):
    """
    Executes the given `program` which is a list of (slot_label, action_object) tuples
    in the context of the given `environment`.

    May raise TDTRuntimeError.
    """
    for slot_label, action_object in program:
        input_table = environment.get(slot_label)
        if not isinstance(action_object, load.Load) and input_table is None:
            raise errors.TDTRuntimeError(
                f"Failed: slot <{slot_label}> is empty, cannot execute {action_object}."
            )
        environment[slot_label] = action_object.execute(input_table, environment)
    return environment
