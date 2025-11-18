"""
Интеграция на типовата система с компилатора
=============================================

Този модул предоставя помощни функции за интеграция на новата типова система
с компилатора и други компоненти.
"""

from __future__ import annotations

from typing import Dict, Optional

from .type_system import TypeSystem, get_type_system, TypeDefinition, TypeCategory
from .type_unification import Type, GenericType, format_type
from .syntax.ast import TypeAnnotation as ASTTypeAnnotation


def ast_type_to_system_type(ast_annotation: ASTTypeAnnotation) -> Type:
    """Конвертира AST type annotation към типова система тип.
    
    Args:
        ast_annotation: AST type annotation
        
    Returns:
        Тип от типовата система
    """
    type_name = ast_annotation.type_name
    
    # Проверка за generic типове
    if ast_annotation.is_dict and ast_annotation.key_type and ast_annotation.value_type:
        key_type = ast_type_to_system_type(ast_annotation.key_type)
        value_type = ast_type_to_system_type(ast_annotation.value_type)
        return GenericType("речник", [key_type, value_type])
    
    if ast_annotation.generic_args:
        params = [ast_type_to_system_type(arg) for arg in ast_annotation.generic_args]
        return GenericType(type_name, params)
    
    # Базов тип
    return type_name


def system_type_to_ast_annotation(
    system_type: Type,
    line: int = 0,
    col: int = 0
) -> ASTTypeAnnotation:
    """Конвертира типова система тип към AST type annotation.
    
    Args:
        system_type: Тип от типовата система
        line: Номер на ред (за AST)
        col: Номер на колона (за AST)
        
    Returns:
        AST type annotation
    """
    if isinstance(system_type, GenericType):
        if system_type.base == "речник" and len(system_type.params) == 2:
            return ASTTypeAnnotation(
                line=line,
                col=col,
                type_name="речник",
                is_dict=True,
                key_type=system_type_to_ast_annotation(system_type.params[0], line, col),
                value_type=system_type_to_ast_annotation(system_type.params[1], line, col)
            )
        else:
            generic_args = [
                system_type_to_ast_annotation(param, line, col)
                for param in system_type.params
            ]
            return ASTTypeAnnotation(
                line=line,
                col=col,
                type_name=system_type.base,
                generic_args=generic_args
            )
    
    # Базов тип
    return ASTTypeAnnotation(
        line=line,
        col=col,
        type_name=str(system_type)
    )


def register_record_from_ast(
    type_system: TypeSystem,
    name: str,
    fields: Dict[str, ASTTypeAnnotation]
) -> bool:
    """Регистрира запис от AST дефиниция.
    
    Args:
        type_system: Типова система
        name: Име на записа
        fields: Полета на записа (име -> AST type annotation)
        
    Returns:
        True ако регистрацията е успешна
    """
    # Конвертирай полетата към системни типове
    system_fields = {
        field_name: ast_type_to_system_type(field_type)
        for field_name, field_type in fields.items()
    }
    
    return type_system.define_record(name, system_fields)


def resolve_type_alias(
    type_system: TypeSystem,
    type_name: str
) -> Optional[Type]:
    """Разрешава типови alias.
    
    Args:
        type_system: Типова система
        type_name: Име на типа (може да е alias)
        
    Returns:
        Разрешен тип или None ако не съществува
    """
    # Проверка за директен alias
    resolved = type_system.resolve_alias(type_name)
    if resolved:
        return resolved
    
    # Проверка за тип дефиниция
    definition = type_system.get_type(type_name)
    if definition:
        if definition.category == TypeCategory.ALIAS and definition.aliased_type:
            return definition.aliased_type
        # За други категории, върни името на типа
        return type_name
    
    return None


def validate_type_compatibility(
    type_system: TypeSystem,
    expected: Type,
    actual: Type
) -> tuple[bool, Optional[str]]:
    """Проверява съвместимост на типове.
    
    Args:
        type_system: Типова система
        expected: Очакван тип
        actual: Действителен тип
        
    Returns:
        Tuple от (валиден, съобщение за грешка)
    """
    if type_system.can_assign(expected, actual):
        return True, None
    
    expected_str = format_type(expected, True)
    actual_str = format_type(actual, True)
    
    return False, f"Типова несъвместимост: очаквах {expected_str}, получих {actual_str}"

