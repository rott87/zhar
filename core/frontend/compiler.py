"""
Фронтенд компилатор - парсер + typechecker → типизиран IR

Фронтендът е отговорен за:
1. Парсиране на ЖАР код → AST
2. Статична типова проверка → типизиран AST
3. Генериране на типизиран IR
"""

from typing import Optional

from ..syntax.ast import Program
from ..syntax.parser import parse
from ..typecheck_v3 import typecheck_v3, TypecheckError
from ..static_type_checker import StaticTypeChecker
from .typed_ir import TypedIR, TypedIRProgram, TypedIRInstruction, IRType, TypeAnnotation


class FrontendCompiler:
    """Фронтенд компилатор - парсер + typechecker → типизиран IR."""
    
    def __init__(self, strict_types: bool = True):
        """
        Инициализира фронтенд компилатор.
        
        Args:
            strict_types: Строг режим (типизацията е задължителна)
        """
        self.strict_types = strict_types
        self.type_checker = StaticTypeChecker(strict=strict_types)
    
    def compile(self, source: str, filename: Optional[str] = None) -> tuple[TypedIR, list[TypecheckError]]:
        """
        Компилира ЖАР код до типизиран IR.
        
        Args:
            source: Изходен код
            filename: Име на файла (за грешки)
            
        Returns:
            Tuple от (типизиран IR, списък от грешки)
        """
        # 1. Парсиране → AST
        try:
            ast = parse(source)
        except Exception as e:
            return (
                TypedIR(TypedIRProgram([], {}, [], [])),
                [TypecheckError(f"Грешка при парсиране: {e}", file_path=filename)],
            )
        
        # 2. Статична типова проверка
        errors = self.type_checker.check_program(ast)
        
        # Ако има грешки и сме в strict режим, спри
        if errors and self.strict_types:
            return (
                TypedIR(TypedIRProgram([], {}, [], [])),
                errors,
            )
        
        # 3. Генериране на типизиран IR
        typed_ir = self._generate_typed_ir(ast)
        
        return typed_ir, errors
    
    def _generate_typed_ir(self, ast: Program) -> TypedIR:
        """
        Генерира типизиран IR от AST.
        
        Args:
            ast: AST програма
            
        Returns:
            Типизиран IR
        """
        program = TypedIRProgram([], {}, [], [])
        
        # TODO: Имплементирай пълно генериране на типизиран IR от AST
        # За сега създаваме базова структура
        
        return TypedIR(program)


def compile_to_typed_ir(
    source: str,
    filename: Optional[str] = None,
    strict_types: bool = True,
) -> tuple[TypedIR, list[TypecheckError]]:
    """
    Компилира ЖАР код до типизиран IR (удобна функция).
    
    Args:
        source: Изходен код
        filename: Име на файла (за грешки)
        strict_types: Строг режим
        
    Returns:
        Tuple от (типизиран IR, списък от грешки)
    """
    compiler = FrontendCompiler(strict_types=strict_types)
    return compiler.compile(source, filename)

