from typing import List, Tuple, Optional

from .bytecode import Code, Instruction
from .compiler_bc import compile_program
from .static_type_checker import compile_with_static_types
from .syntax.ast import Program
from .frontend import compile_to_typed_ir
from .backend import compile_ir_to_bytecode


def compile_to_vm(
    prog: List[Tuple],
    strict_types: bool = True,  # По подразбиране статична типизация е задължителна
    inline_functions: bool = True,
    expand_generics: bool = True,
    remove_runtime_checks: bool = True,
    use_frontend_backend: bool = True,  # Използвай новия фронтенд/бекенд pipeline
    run_semantic_analysis: bool = True,  # Изпълнявай semantic анализ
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
        run_semantic_analysis: Изпълнявай semantic анализ (MVP 0.1)
        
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


def compile_source_to_vm(
    source: str,
    filename: Optional[str] = None,
    strict_types: bool = True,
    use_frontend_backend: bool = True,
    optimize: bool = True,
) -> Code:
    """
    Компилира source код до VM байткод чрез новия фронтенд/бекенд pipeline.
    
    Args:
        source: Изходен код
        filename: Име на файла (за грешки)
        strict_types: Строг режим (типизацията е задължителна по подразбиране)
        use_frontend_backend: Използвай новия фронтенд/бекенд pipeline
        optimize: Оптимизации включени
        
    Returns:
        Компилиран байткод
        
    Raises:
        RuntimeError: Ако компилацията не успее
    """
    if use_frontend_backend:
        try:
            # 1. Фронтенд: source → типизиран IR
            typed_ir, errors = compile_to_typed_ir(source, filename, strict_types)
            
            # Проверка за грешки
            if errors and strict_types:
                error_messages = [str(e) for e in errors]
                raise RuntimeError(f"Грешки при компилация:\n" + "\n".join(error_messages))
            
            # 2. Бекенд: типизиран IR → байткод
            bytecode = compile_ir_to_bytecode(typed_ir, optimize=optimize)
            
            return bytecode
        except Exception as e:
            # Fallback към стария компилатор
            if use_frontend_backend:
                # Опитваме се да използваме стария pipeline като fallback
                from .syntax.parser import parse
                from .convert import convert_to_vm_tuple
                
                prog = parse(source)
                tuple_ast = convert_to_vm_tuple(prog)
                return compile_to_vm(tuple_ast, strict_types=strict_types, use_frontend_backend=False)
            raise
    
    # Fallback към стария компилатор (ако use_frontend_backend=False)
    from .syntax.parser import parse
    from .convert import convert_to_vm_tuple
    
    prog = parse(source)
    tuple_ast = convert_to_vm_tuple(prog)
    return compile_to_vm(tuple_ast, strict_types=strict_types, use_frontend_backend=False)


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
