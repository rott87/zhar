from typing import List, Tuple

from .bytecode import Code
from .compiler_bc import compile_program


def compile_to_vm(prog: List[Tuple]) -> Code:
    return compile_program(prog)


# ---- Legacy shims (за старите импорти) ----
def compile_source(src: str, *, engine: str = "vm"):
    raise NotImplementedError(
        "compile_source() е премахнато в 1.0; използвай CLI (zhar run -e) "
        "или parse→compile_to_vm върху tuple-AST."
    )


def compile_file(path: str, *, engine: str = "vm"):
    with open(path, "r", encoding="utf-8") as f:
        return compile_source(f.read(), engine=engine)


class Compiler:
    """Shim клас за съвместимост; не се използва от новия VM път."""

    def __init__(self, *a, **kw):
        pass

    def compile(self, *a, **kw):
        raise NotImplementedError(
            "Compiler.compile() е премахнато; ползвай compile_to_vm(...)"
        )

    def compile_source(self, src: str, *a, **kw):
        raise NotImplementedError(
            "Compiler.compile_source() е премахнато; ползвай CLI (zhar run -e)"
        )

    def compile_file(self, path: str, *a, **kw):
        with open(path, "r", encoding="utf-8") as f:
            return self.compile_source(f.read(), *a, **kw)
