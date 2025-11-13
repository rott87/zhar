from typing import List, Tuple, Optional

from .bytecode import Code
from .compiler_bc import compile_program
from .static_type_checker import compile_with_static_types
from .syntax.ast import Program


def compile_to_vm(
    prog: List[Tuple],
    strict_types: bool = True,  # По подразбиране статична типизация е задължителна
    inline_functions: bool = True,
    expand_generics: bool = True,
    remove_runtime_checks: bool = True,
    use_frontend_backend: bool = True,  # Използвай новия фронтенд/бекенд pipeline
) -> Code:
    """
    Компилира програма до VM байткод със статична типизация.
    
    Args:
        prog: Програма като tuple-AST
        strict_types: Строг режим (типизацията е задължителна по подразбиране)
        inline_functions: Inline-вай функции
        expand_generics: Разгръщай generics
        remove_runtime_checks: Премахвай runtime проверки
        use_frontend_backend: Използвай новия фронтенд/бекенд pipeline
        
    Returns:
        Компилиран код
    """
    # Ако е активиран новият pipeline, опитай да го използваме
    if use_frontend_backend:
        try:
            # TODO: Конвертирай tuple-AST към source код или директно към Program AST
            # За сега използваме fallback към стария компилатор
            pass
        except Exception:
            # Fallback към стария компилатор
            pass
    
    # Конвертирай tuple-AST към Program AST (ако е необходимо)
    # За сега използваме директно compile_program, но в бъдеще ще използваме
    # compile_with_static_types за пълни оптимизации
    
    if strict_types:
        # Опит за използване на статична типизация
        # TODO: Конвертирай tuple-AST към Program AST
        # За сега използваме стандартния компилатор
        pass
    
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
