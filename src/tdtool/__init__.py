import sys

from . import compile
from . import errors
from . import execute


def main():

    program_filename = grab_filename_from_cli()
    try:
        program_text = read_program_from(program_filename)
    except TypeError:
        print("Failed: No filename passed, expected one.")
        return
    except FileNotFoundError as e:
        print("Failed:", e)
        return

    # compile
    try:
        program = compile.compile_program(program_text)
    except errors.TDTSyntaxError as e:
        print("Compilation error:", e)
        return

    # execute
    environemnt = execute.create_environment()
    try:
        execute.execute_program(program, environemnt)
    except errors.TDTRuntimeError as e:
        print("Execution error:", e)


def grab_filename_from_cli():
    if len(sys.argv) != 2:
        print("Usage: tdtool <filename>")
        return
    return sys.argv[1]


def read_program_from(program_filename):
    """
    Reads the given `program_filename` assumed to be UTF-8 text.
    Returns the full file contents as a single string.
    """
    with open(program_filename, "rt", encoding="utf8") as f:
        contents = f.read()
    return contents
