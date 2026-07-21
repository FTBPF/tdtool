import sys

from . import compile
from . import errors
from . import execute


def main():

    try:
        program_filename = grab_filename_from_cli()
    except errors.TDTSyntaxError as e:
        print("Failed:" ,e)
        return
    try:
        program_text = read_program_from(program_filename)
    except FileNotFoundError as e:
        print(f"Failed: No such file or directory: {program_filename}")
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
        raise errors.TDTSyntaxError('Usage: tdtool <"filename.tdt">')
    filename = sys.argv[1]
    if not filename.endswith(".tdt"):
        raise errors.TDTSyntaxError(f"Failed: {filename} is not a .tdt file.")
    return filename


def read_program_from(program_filename):
    """
    Reads the given `program_filename` assumed to be UTF-8 text.
    Returns the full file contents as a single string.
    """
    with open(program_filename, "rt", encoding="utf8") as f:
        contents = f.read()
    return contents
