"""Помощни функции за работа с типове на български.

Мапиране на български типове към вътрешни типове и обратно.
"""

# Мапиране на български типове към вътрешни типове
BULGARIAN_TO_INTERNAL: dict[str, str] = {
    "цяло": "int",
    "реално": "float",
    "низ": "str",
    "булев": "bool",
    "списък": "list",
    "речник": "dict",
    "множество": "set",
    "кортеж": "tuple",
    "обект": "object",
    "нищо": "None",
    "неопределено": "None",
}

# Мапиране на вътрешни типове към български типове
INTERNAL_TO_BULGARIAN: dict[str, str] = {
    "int": "цяло",
    "float": "реално",
    "number": "реално",  # За съвместимост
    "str": "низ",
    "string": "низ",  # За съвместимост
    "bool": "булев",
    "boolean": "булев",  # За съвместимост
    "list": "списък",
    "dict": "речник",
    "set": "множество",
    "tuple": "кортеж",
    "object": "обект",
    "None": "нищо",
    "NoneType": "нищо",
}

# Всички валидни български типове
VALID_BULGARIAN_TYPES: set[str] = set(BULGARIAN_TO_INTERNAL.keys())


def bulgarian_to_internal(bg_type: str) -> str:
    """Конвертира български тип към вътрешен тип.
    
    Args:
        bg_type: Български тип (например "цяло", "низ", "списък<цяло>")
    
    Returns:
        Вътрешен тип (например "int", "str", "list[int]")
    
    Examples:
        >>> bulgarian_to_internal("цяло")
        'int'
        >>> bulgarian_to_internal("низ")
        'str'
        >>> bulgarian_to_internal("списък<цяло>")
        'list[int]'
    """
    # Обработка на generic типове (списък<тип>, речник<тип, тип>)
    if "<" in bg_type:
        # Извличане на базов тип и generic аргументи
        base_type, generic_part = bg_type.split("<", 1)
        base_type = base_type.strip()
        generic_part = generic_part.rstrip(">").strip()
        
        # Мапиране на базовия тип
        internal_base = BULGARIAN_TO_INTERNAL.get(base_type, base_type)
        
        # Обработка на generic аргументи
        if "," in generic_part:
            # Речник<тип, тип>
            key_type, value_type = generic_part.split(",", 1)
            key_type = key_type.strip()
            value_type = value_type.strip()
            internal_key = bulgarian_to_internal(key_type)
            internal_value = bulgarian_to_internal(value_type)
            return f"dict[{internal_key}, {internal_value}]"
        else:
            # Списък<тип> или друг generic тип
            inner_type = generic_part.strip()
            internal_inner = bulgarian_to_internal(inner_type)
            return f"{internal_base}[{internal_inner}]"
    
    # Базов тип без generic аргументи
    return BULGARIAN_TO_INTERNAL.get(bg_type, bg_type)


def internal_to_bulgarian(internal_type: str) -> str:
    """Конвертира вътрешен тип към български тип.
    
    Args:
        internal_type: Вътрешен тип (например "int", "str", "list[int]")
    
    Returns:
        Български тип (например "цяло", "низ", "списък<цяло>")
    
    Examples:
        >>> internal_to_bulgarian("int")
        'цяло'
        >>> internal_to_bulgarian("str")
        'низ'
        >>> internal_to_bulgarian("list[int]")
        'списък<цяло>'
    """
    # Обработка на generic типове (list[тип], dict[тип, тип])
    if "[" in internal_type:
        # Извличане на базов тип и generic аргументи
        base_type, generic_part = internal_type.split("[", 1)
        base_type = base_type.strip()
        generic_part = generic_part.rstrip("]").strip()
        
        # Мапиране на базовия тип
        bg_base = INTERNAL_TO_BULGARIAN.get(base_type, base_type)
        
        # Обработка на generic аргументи
        if "," in generic_part:
            # dict[тип, тип]
            key_type, value_type = generic_part.split(",", 1)
            key_type = key_type.strip()
            value_type = value_type.strip()
            bg_key = internal_to_bulgarian(key_type)
            bg_value = internal_to_bulgarian(value_type)
            return f"{bg_base}<{bg_key}, {bg_value}>"
        else:
            # list[тип] или друг generic тип
            inner_type = generic_part.strip()
            bg_inner = internal_to_bulgarian(inner_type)
            return f"{bg_base}<{bg_inner}>"
    
    # Базов тип без generic аргументи
    return INTERNAL_TO_BULGARIAN.get(internal_type, internal_type)


def is_valid_bulgarian_type(bg_type: str) -> bool:
    """Проверява дали българският тип е валиден.
    
    Args:
        bg_type: Български тип за проверка
    
    Returns:
        True ако типът е валиден, False иначе
    """
    # Обработка на generic типове
    if "<" in bg_type:
        base_type = bg_type.split("<", 1)[0].strip()
        return base_type in VALID_BULGARIAN_TYPES
    
    # Базов тип
    return bg_type in VALID_BULGARIAN_TYPES


def normalize_type_name(type_name: str) -> str:
    """Нормализира име на тип (български или вътрешен) към български.
    
    Args:
        type_name: Име на тип (може да е български или вътрешен)
    
    Returns:
        Нормализиран български тип
    """
    # Ако вече е български, върни го
    if type_name in VALID_BULGARIAN_TYPES:
        return type_name
    
    # Ако е вътрешен, конвертирай към български
    if type_name in INTERNAL_TO_BULGARIAN:
        return INTERNAL_TO_BULGARIAN[type_name]
    
    # Обработка на generic типове
    if "<" in type_name or "[" in type_name:
        # Първо конвертирай към вътрешен формат, след това към български
        if "[" in type_name:
            # Вътрешен формат (list[int])
            return internal_to_bulgarian(type_name)
        else:
            # Вече е български формат (списък<цяло>)
            return type_name
    
    # Неизвестен тип - върни го както е
    return type_name

