from . import compile
from . import errors
from . import execute


def main():

    program_filename = grab_filename_from_cli()
    program_text = read_program_from(program_filename)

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
    print("TODO: grab program filename from CLI arg")



def read_program_from(program_filename):
    """
    Reads the given `program_filename` assumed to be UTF-8 text.
    Returns the full file contents as a single string.
    """
    print(f"TODO: read_program_from {program_filename=}")
