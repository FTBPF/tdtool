from . import compile
from . import execute


def main():

    program_filename = grab_filename_from_cli()
    program_text = read_program_from(program_filename)

    # compile
    program = compile.compile_program(program_text)

    # execute
    environemnt = execute.create_environment()
    execute.execute_program(program, environemnt)



def grab_filename_from_cli():
    print("TODO: grab program filename from CLI arg")



def read_program_from(program_filename):
    """
    Reads the given `program_filename` assumed to be UTF-8 text.
    Returns the full file contents as a single string.
    """
    print(f"TODO: read_program_from {program_filename=}")
