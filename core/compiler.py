from typing import List, Tuple
from .bytecode import Code
from .compiler_bc import compile_program

def compile_to_vm(prog: List[Tuple]) -> Code:
    return compile_program(prog)


# ---- Legacy shims for core.runtime.runner ----
def compile_source(src: str, *, engine: str = "vm"):
    """
    Legacy shim: налично само за съвместимост с core.runtime.runner.
    Новият CLI/VM не го използва. Ако бъде извикано, вдига ясна грешка.
    """
    raise NotImplementedError("compile_source() е премахнато в 0.1.9; ползвай CLI с --engine=vm или core.compiler.compile_to_vm върху tuple-AST.")

def compile_file(path: str, *, engine: str = "vm"):
    with open(path, "r", encoding="utf-8") as f:
        return compile_source(f.read(), engine=engine)

class Compiler:
    """
    Legacy shim клас за старите импорти (core.__init__/runtime).
    Не се използва от новия VM път.
    """
    def __init__(self, *args, **kwargs):
        pass

    def compile(self, *args, **kwargs):
        raise NotImplementedError(
            "Compiler.compile() е премахнат в 0.1.9; ползвайте compile_to_vm(...) "
            "или CLI с --engine=vm."
        )

    def compile_source(self, src: str, *args, **kwargs):
        raise NotImplementedError(
            "Compiler.compile_source() е премахнат в 0.1.9; ползвайте CLI (zhar -E vm)."
        )

    def compile_file(self, path: str, *args, **kwargs):
        with open(path, "r", encoding="utf-8") as f:
            return self.compile_source(f.read(), *args, **kwargs)
