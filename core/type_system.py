"""
Типова система за ЖАР - точност и безопасност
=============================================

Този модул предоставя:
- Статични проверки за коректност на типовете
- Основни и разширени типове (числа, булеви, списъци, записи, структури)
- Поддръжка за generics (обобщения)
- Типови alias-и
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Union
from enum import Enum

from .type_unification import GenericType, TypeVar, Type as TypeUnion


class TypeCategory(Enum):
    """Категория на тип."""
    PRIMITIVE = "primitive"  # Основни типове (число, низ, булев)
    COLLECTION = "collection"  # Колекции (списък, речник)
    RECORD = "record"  # Записи (структури с именувани полета)
    FUNCTION = "function"  # Функции
    GENERIC = "generic"  # Generic типове
    ALIAS = "alias"  # Типови alias-и


@dataclass
class TypeDefinition:
    """Дефиниция на тип."""
    name: str
    category: TypeCategory
    # За generic типове
    generic_params: List[str] = field(default_factory=list)
    # За записи/структури
    fields: Dict[str, TypeUnion] = field(default_factory=dict)
    # За alias-и
    aliased_type: Optional[TypeUnion] = None
    # Метаданни
    is_const: bool = False  # Дали е константа
    documentation: Optional[str] = None
    
    def __repr__(self) -> str:
        if self.category == TypeCategory.ALIAS and self.aliased_type:
            return f"{self.name} = {self.aliased_type}"
        elif self.category == TypeCategory.RECORD:
            fields_str = ", ".join(f"{k}: {v}" for k, v in self.fields.items())
            return f"{self.name} {{ {fields_str} }}"
        elif self.generic_params:
            params_str = ", ".join(self.generic_params)
            return f"{self.name}<{params_str}>"
        else:
            return self.name


class TypeSystem:
    """Типова система за ЖАР."""
    
    def __init__(self):
        """Инициализира типовата система с базови типове."""
        self.types: Dict[str, TypeDefinition] = {}
        self.type_aliases: Dict[str, TypeUnion] = {}
        self._initialize_primitive_types()
        self._initialize_collection_types()
    
    def _initialize_primitive_types(self):
        """Инициализира основните типове."""
        primitives = [
            ("число", "Number"),
            ("цяло", "Integer"),
            ("реално", "Float"),
            ("низ", "String"),
            ("булев", "Boolean"),
            ("нищо", "Nothing"),
            ("void", "Nothing"),
        ]
        
        for bg_name, internal_name in primitives:
            self.types[bg_name] = TypeDefinition(
                name=bg_name,
                category=TypeCategory.PRIMITIVE,
                documentation=f"Основен тип: {internal_name}"
            )
            # Също регистрирай вътрешното име
            if bg_name != internal_name.lower():
                self.types[internal_name.lower()] = TypeDefinition(
                    name=internal_name.lower(),
                    category=TypeCategory.PRIMITIVE,
                    documentation=f"Основен тип: {internal_name}"
                )
    
    def _initialize_collection_types(self):
        """Инициализира типовете колекции."""
        # Списък<T>
        self.types["списък"] = TypeDefinition(
            name="списък",
            category=TypeCategory.COLLECTION,
            generic_params=["T"],
            documentation="Списък с елементи от тип T"
        )
        
        # Речник<K, V>
        self.types["речник"] = TypeDefinition(
            name="речник",
            category=TypeCategory.COLLECTION,
            generic_params=["K", "V"],
            documentation="Речник с ключове от тип K и стойности от тип V"
        )
        
        # Множество<T>
        self.types["множество"] = TypeDefinition(
            name="множество",
            category=TypeCategory.COLLECTION,
            generic_params=["T"],
            documentation="Множество с елементи от тип T (без дубликати)"
        )
    
    def register_type(self, definition: TypeDefinition) -> bool:
        """Регистрира нов тип.
        
        Args:
            definition: Дефиниция на типа
            
        Returns:
            True ако регистрацията е успешна, False ако типът вече съществува
        """
        if definition.name in self.types:
            return False
        
        self.types[definition.name] = definition
        return True
    
    def define_record(self, name: str, fields: Dict[str, TypeUnion], documentation: Optional[str] = None) -> bool:
        """Дефинира запис (структура с именувани полета).
        
        Args:
            name: Име на записа
            fields: Полета на записа (име -> тип)
            documentation: Документация за записа
            
        Returns:
            True ако дефиницията е успешна
            
        Example:
            >>> ts = TypeSystem()
            >>> ts.define_record("Точка", {"x": "реално", "y": "реално"})
            True
        """
        definition = TypeDefinition(
            name=name,
            category=TypeCategory.RECORD,
            fields=fields,
            documentation=documentation
        )
        return self.register_type(definition)
    
    def define_alias(self, name: str, aliased_type: TypeUnion, documentation: Optional[str] = None) -> bool:
        """Дефинира типови alias.
        
        Args:
            name: Име на alias-а
            aliased_type: Тип, който се алиасира
            documentation: Документация за alias-а
            
        Returns:
            True ако дефиницията е успешна
            
        Example:
            >>> ts = TypeSystem()
            >>> ts.define_alias("ID", "цяло")
            True
            >>> ts.define_alias("Имена", "списък<низ>")
            True
        """
        if name in self.types:
            return False
        
        definition = TypeDefinition(
            name=name,
            category=TypeCategory.ALIAS,
            aliased_type=aliased_type,
            documentation=documentation
        )
        self.types[name] = definition
        self.type_aliases[name] = aliased_type
        return True
    
    def get_type(self, name: str) -> Optional[TypeDefinition]:
        """Връща дефиниция на тип.
        
        Args:
            name: Име на типа
            
        Returns:
            Дефиниция на типа или None ако не съществува
        """
        return self.types.get(name)
    
    def resolve_alias(self, name: str) -> Optional[TypeUnion]:
        """Разрешава типови alias до базовия тип.
        
        Args:
            name: Име на alias-а
            
        Returns:
            Базовият тип или None ако alias-ът не съществува
        """
        # Проверка за директен alias
        if name in self.type_aliases:
            aliased = self.type_aliases[name]
            # Рекурсивно разрешаване (за вложени alias-и)
            if isinstance(aliased, str) and aliased in self.type_aliases:
                return self.resolve_alias(aliased)
            return aliased
        
        # Проверка за тип дефиниция с alias
        if name in self.types:
            definition = self.types[name]
            if definition.category == TypeCategory.ALIAS and definition.aliased_type:
                return self.resolve_alias(str(definition.aliased_type)) if isinstance(definition.aliased_type, str) else definition.aliased_type
        
        return None
    
    def is_subtype(self, subtype: TypeUnion, supertype: TypeUnion) -> bool:
        """Проверява дали един тип е подтип на друг.
        
        Args:
            subtype: Потенциален подтип
            supertype: Потенциален супертип
            
        Returns:
            True ако subtype е подтип на supertype
        """
        # Ако са еднакви
        if subtype == supertype:
            return True
        
        # Разрешаване на alias-и
        if isinstance(subtype, str):
            resolved = self.resolve_alias(subtype)
            if resolved:
                subtype = resolved
        
        if isinstance(supertype, str):
            resolved = self.resolve_alias(supertype)
            if resolved:
                supertype = resolved
        
        # Числени типове: цяло < реално < число
        if isinstance(subtype, str) and isinstance(supertype, str):
            numeric_hierarchy = {"цяло": 1, "реално": 2, "число": 3}
            if subtype in numeric_hierarchy and supertype in numeric_hierarchy:
                return numeric_hierarchy[subtype] <= numeric_hierarchy[supertype]
        
        # Generic типове: Списък<T> < Списък<U> ако T < U
        if isinstance(subtype, GenericType) and isinstance(supertype, GenericType):
            if subtype.base == supertype.base:
                if len(subtype.params) == len(supertype.params):
                    # Проверка за ковариантност (за списъци)
                    if subtype.base == "списък":
                        return self.is_subtype(subtype.params[0], supertype.params[0])
        
        return False
    
    def can_assign(self, target_type: TypeUnion, source_type: TypeUnion) -> bool:
        """Проверява дали може да се присвои source_type към target_type.
        
        Args:
            target_type: Целеви тип
            source_type: Източник тип
            
        Returns:
            True ако присвояването е валидно
        """
        # Директно съвпадение
        if target_type == source_type:
            return True
        
        # Проверка за подтип
        if self.is_subtype(source_type, target_type):
            return True
        
        # Разрешаване на alias-и
        if isinstance(target_type, str):
            resolved_target = self.resolve_alias(target_type)
            if resolved_target:
                return self.can_assign(resolved_target, source_type)
        
        if isinstance(source_type, str):
            resolved_source = self.resolve_alias(source_type)
            if resolved_source:
                return self.can_assign(target_type, resolved_source)
        
        return False
    
    def instantiate_generic(self, generic_type: GenericType, type_args: List[TypeUnion]) -> Optional[TypeUnion]:
        """Инстанцира generic тип с конкретни типове.
        
        Args:
            generic_type: Generic тип (например Списък<T>)
            type_args: Конкретни типове за параметрите
            
        Returns:
            Инстанциран тип или None ако инстанцирането не е валидно
            
        Example:
            >>> ts = TypeSystem()
            >>> list_type = GenericType("списък", ["T"])
            >>> instantiated = ts.instantiate_generic(list_type, ["цяло"])
            >>> # Резултат: GenericType("списък", ["цяло"])
        """
        definition = self.get_type(generic_type.base)
        if not definition or definition.category != TypeCategory.COLLECTION:
            return None
        
        if len(type_args) != len(definition.generic_params):
            return None
        
        # Създаване на инстанциран generic тип
        return GenericType(generic_type.base, type_args)
    
    def get_all_types(self) -> List[TypeDefinition]:
        """Връща всички регистрирани типове.
        
        Returns:
            Списък от дефиниции на типове
        """
        return list(self.types.values())
    
    def get_types_by_category(self, category: TypeCategory) -> List[TypeDefinition]:
        """Връща типове по категория.
        
        Args:
            category: Категория на типовете
            
        Returns:
            Списък от дефиниции на типове
        """
        return [t for t in self.types.values() if t.category == category]


# Глобална инстанция на типовата система
_global_type_system: Optional[TypeSystem] = None


def get_type_system() -> TypeSystem:
    """Връща глобалната типова система.
    
    Returns:
        Глобална инстанция на TypeSystem
    """
    global _global_type_system
    if _global_type_system is None:
        _global_type_system = TypeSystem()
    return _global_type_system


def reset_type_system():
    """Ресетва глобалната типова система (за тестове)."""
    global _global_type_system
    _global_type_system = None

