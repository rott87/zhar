from typing import List, Tuple
from .bytecode import Code
from .compiler_bc import compile_program

def compile_to_vm(prog: List[Tuple]) -> Code:
    return compile_program(prog)
