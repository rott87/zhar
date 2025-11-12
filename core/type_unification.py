"""Type Unification System v3 - Phase 1
=====================================

Унификация на типове за Type System v3.
Позволява унифициране на типове в изрази и type inference.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .type_utils import bulgarian_to_internal, internal_to_bulgarian, normalize_type_name


@dataclass
class TypeVar:
    """Type variable за унификация."""
    id: int
    name: Optional[str] = None
    
    def __repr__(self) -> str:
        if self.name:
            return f"TypeVar({self.name})"
        return f"TypeVar({self.id})"


@dataclass
class GenericType:
    """Generic тип (Списък<T>, Речник<K, V>)."""
    base: str  # "списък", "речник", и т.н.
    params: list[Type]  # Generic параметри
    
    def __repr__(self) -> str:
        if self.base == "речник" and len(self.params) == 2:
            return f"{self.base}<{self.params[0]}, {self.params[1]}>"
        elif len(self.params) == 1:
            return f"{self.base}<{self.params[0]}>"
        else:
            params_str = ", ".join(str(p) for p in self.params)
            return f"{self.base}<{params_str}>"


# Type alias за по-лесно използване
Type = str | TypeVar | GenericType


class TypeUnifier:
    """Унификатор на типове - унифицира типове в изрази."""
    
    def __init__(self):
        """Инициализира унификатор."""
        self.substitutions: dict[TypeVar, Type] = {}
        self.var_counter = 0
    
    def new_var(self, name: Optional[str] = None) -> TypeVar:
        """Създава нова type variable."""
        var = TypeVar(self.var_counter, name)
        self.var_counter += 1
        return var
    
    def unify(self, t1: Type, t2: Type) -> Optional[Type]:
        """Унифицира два типа.
        
        Args:
            t1: Първи тип
            t2: Втори тип
        
        Returns:
            Унифициран тип или None ако не могат да се унифицират
        """
        # Нормализиране на типовете
        t1 = self._normalize(t1)
        t2 = self._normalize(t2)
        
        # Ако са еднакви, върни ги
        if t1 == t2:
            return t1
        
        # Ако единият е type variable, замести го
        if isinstance(t1, TypeVar):
            if t1 in self.substitutions:
                return self.unify(self.substitutions[t1], t2)
            # Замести type variable с другия тип
            self.substitutions[t1] = t2
            return t2
        
        if isinstance(t2, TypeVar):
            if t2 in self.substitutions:
                return self.unify(t1, self.substitutions[t2])
            # Замести type variable с другия тип
            self.substitutions[t2] = t1
            return t1
        
        # Унификация на generic типове
        if isinstance(t1, GenericType) and isinstance(t2, GenericType):
            if t1.base != t2.base:
                return None  # Различни базови типове
            
            # Унифицирай параметрите
            if len(t1.params) != len(t2.params):
                return None  # Различен брой параметри
            
            unified_params = []
            for p1, p2 in zip(t1.params, t2.params):
                unified = self.unify(p1, p2)
                if unified is None:
                    return None  # Не могат да се унифицират параметрите
                unified_params.append(unified)
            
            return GenericType(t1.base, unified_params)
        
        # Унификация на низове (български/вътрешни)
        if isinstance(t1, str) and isinstance(t2, str):
            # Нормализирай към български
            t1_bg = normalize_type_name(t1)
            t2_bg = normalize_type_name(t2)
            
            if t1_bg == t2_bg:
                return t1_bg
            
            # Числени типове са съвместими
            t1_internal = bulgarian_to_internal(t1_bg)
            t2_internal = bulgarian_to_internal(t2_bg)
            
            if t1_internal in ("int", "float", "number") and t2_internal in ("int", "float", "number"):
                # Върни по-общия тип (float)
                return "реално"
            
            return None  # Несъвместими типове
        
        return None  # Не могат да се унифицират
    
    def _normalize(self, t: Type) -> Type:
        """Нормализира тип (прилага substitutions)."""
        if isinstance(t, TypeVar):
            if t in self.substitutions:
                return self._normalize(self.substitutions[t])
        elif isinstance(t, GenericType):
            normalized_params = [self._normalize(p) for p in t.params]
            return GenericType(t.base, normalized_params)
        elif isinstance(t, str):
            return normalize_type_name(t)
        return t
    
    def apply_substitutions(self, t: Type) -> Type:
        """Прилага всички substitutions към тип."""
        return self._normalize(t)


def parse_generic_type(type_str: str) -> Type:
    """Парсва generic тип от низ.
    
    Args:
        type_str: Тип като низ (например "списък<цяло>", "речник<низ, число>")
    
    Returns:
        Parsed тип (GenericType или str)
    
    Examples:
        >>> parse_generic_type("списък<цяло>")
        GenericType(base='списък', params=['цяло'])
        >>> parse_generic_type("речник<низ, число>")
        GenericType(base='речник', params=['низ', 'число'])
        >>> parse_generic_type("цяло")
        'цяло'
    """
    # Проверка за generic синтаксис
    if "<" not in type_str:
        return normalize_type_name(type_str.strip())
    
    # Парсване на generic тип
    base, params_str = type_str.split("<", 1)
    base = base.strip()
    params_str = params_str.rstrip(">").strip()
    
    # Парсване на параметри
    if "," in params_str:
        # Речник<K, V> или друг multi-parameter generic
        params = [normalize_type_name(p.strip()) for p in params_str.split(",")]
    else:
        # Списък<T> или друг single-parameter generic
        params = [normalize_type_name(params_str.strip())]
    
    return GenericType(base, params)


def format_type(t: Type, use_bulgarian: bool = True) -> str:
    """Форматира тип за показване.
    
    Args:
        t: Тип за форматиране
        use_bulgarian: Използвай български имена
    
    Returns:
        Форматиран тип като низ
    """
    if isinstance(t, TypeVar):
        if t.name:
            return t.name
        return f"T{t.id}"
    
    if isinstance(t, GenericType):
        if use_bulgarian:
            params_str = ", ".join(format_type(p, use_bulgarian) for p in t.params)
            if t.base == "речник" and len(t.params) == 2:
                return f"{t.base}<{params_str}>"
            elif len(t.params) == 1:
                return f"{t.base}<{params_str}>"
            else:
                return f"{t.base}<{params_str}>"
        else:
            # Конвертирай към вътрешен формат
            internal_base = bulgarian_to_internal(t.base)
            params_str = ", ".join(format_type(p, False) for p in t.params)
            if internal_base == "dict" and len(t.params) == 2:
                return f"{internal_base}[{params_str}]"
            elif len(t.params) == 1:
                return f"{internal_base}[{params_str}]"
            else:
                return f"{internal_base}[{params_str}]"
    
    if isinstance(t, str):
        if use_bulgarian:
            return normalize_type_name(t)
        else:
            return bulgarian_to_internal(normalize_type_name(t))
    
    return str(t)

