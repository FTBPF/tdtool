from . import errors


def compile_program(program_text):
    """
    Returns a list of (slot_label, action_object) tuples,
    representing a valid program compiled from `program_text`.

    Raises `TDTSyntaxError` if the program syntax is invalid.
    """
    program = []
    program_lines = program_text.splitlines()
    for line in program_lines:
        stripped_line = line.strip()
        if not stripped_line or stripped_line.startswith("#"):
            continue
        slot_label, action_object = compile_line(line)
        program.append((slot_label, action_object))
    return program

def compile_line(line):
    """
    Returns a tuple of the slot_label and action_object for each line passed
    """
    label, sep, rest = line.partition(":")
    if sep and len(label.split()) == 1 and label.strip()[0].isalpha():
        slot_label = label.strip()
        action_object = rest.strip()
    else:
        slot_label = ""
        action_object = line.strip()
    return slot_label, action_object
