"""
ЖАР Code Transpiler - Автоматично преобразуване на код между ЖАР и други езици

Този модул предоставя функционалност за автоматично преобразуване на ЖАР код
към други езици за програмиране и обратно.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional
from dataclasses import dataclass


@dataclass
class TranspilerConfig:
    """Конфигурация за transpiler."""
    
    target_language: str  # "python", "ruby", "php", "javascript", "java", "csharp"
    preserve_comments: bool = True
    preserve_formatting: bool = False
    type_annotations: bool = True
    unicode_support: bool = True


class CodeTranspiler:
    """Базов клас за преобразуване на код."""
    
    def __init__(self, config: TranspilerConfig):
        self.config = config
        self.type_mapping = self._get_type_mapping()
        self.keyword_mapping = self._get_keyword_mapping()
    
    def _get_type_mapping(self) -> Dict[str, str]:
        """Връща mapping на типове между ЖАР и целевия език."""
        base_mapping = {
            "Низ": "str",
            "Число": "int",
            "Дробно": "float",
            "Булево": "bool",
            "Списък": "list",
            "Речник": "dict",
            "Нищо": "None",
        }
        
        language_specific = {
            "python": {
                "Низ": "str",
                "Число": "int",
                "Дробно": "float",
                "Булево": "bool",
                "Списък": "list",
                "Речник": "dict",
                "Нищо": "None",
            },
            "ruby": {
                "Низ": "String",
                "Число": "Integer",
                "Дробно": "Float",
                "Булево": "Boolean",
                "Списък": "Array",
                "Речник": "Hash",
                "Нищо": "nil",
            },
            "php": {
                "Низ": "string",
                "Число": "int",
                "Дробно": "float",
                "Булево": "bool",
                "Списък": "array",
                "Речник": "array",
                "Нищо": "null",
            },
        }
        
        return language_specific.get(self.config.target_language, base_mapping)
    
    def _get_keyword_mapping(self) -> Dict[str, str]:
        """Връща mapping на ключови думи между ЖАР и целевия език."""
        base_mapping = {
            "функция": "def",
            "връщай": "return",
            "ако": "if",
            "иначе": "else",
            "иначе_ако": "elif",
            "докато": "while",
            "за": "for",
            "в": "in",
            "нека": "let",
            "константа": "const",
            "истина": "True",
            "лъжа": "False",
            "нищо": "None",
        }
        
        language_specific = {
            "python": {
                "функция": "def",
                "връщай": "return",
                "ако": "if",
                "иначе": "else",
                "иначе_ако": "elif",
                "докато": "while",
                "за": "for",
                "в": "in",
                "нека": "",
                "константа": "",
                "истина": "True",
                "лъжа": "False",
                "нищо": "None",
            },
            "ruby": {
                "функция": "def",
                "връщай": "return",
                "ако": "if",
                "иначе": "else",
                "иначе_ако": "elsif",
                "докато": "while",
                "за": "for",
                "в": "in",
                "нека": "",
                "константа": "",
                "истина": "true",
                "лъжа": "false",
                "нищо": "nil",
            },
            "php": {
                "функция": "function",
                "връщай": "return",
                "ако": "if",
                "иначе": "else",
                "иначе_ако": "elseif",
                "докато": "while",
                "за": "for",
                "в": "in",
                "нека": "",
                "константа": "const",
                "истина": "true",
                "лъжа": "false",
                "нищо": "null",
            },
        }
        
        return language_specific.get(self.config.target_language, base_mapping)
    
    def transpile(self, zhar_code: str) -> str:
        """
        Преобразува ЖАР код към целевия език.
        
        Args:
            zhar_code: ЖАР код за преобразуване
            
        Returns:
            Преобразуван код на целевия език
        """
        lines = zhar_code.split('\n')
        transpiled_lines = []
        
        for line in lines:
            transpiled_line = self._transpile_line(line)
            transpiled_lines.append(transpiled_line)
        
        return '\n'.join(transpiled_lines)
    
    def _transpile_line(self, line: str) -> str:
        """Преобразува един ред от ЖАР код."""
        # Запазване на коментари
        if line.strip().startswith('#'):
            return line
        
        # Преобразуване на ключови думи
        result = line
        for zhar_keyword, target_keyword in self.keyword_mapping.items():
            if target_keyword:  # Пропускай празни mapping-и
                # Заменяй само цели думи
                pattern = r'\b' + re.escape(zhar_keyword) + r'\b'
                result = re.sub(pattern, target_keyword, result, flags=re.IGNORECASE)
        
        # Преобразуване на типове
        for zhar_type, target_type in self.type_mapping.items():
            pattern = r'\b' + re.escape(zhar_type) + r'\b'
            result = re.sub(pattern, target_type, result, flags=re.IGNORECASE)
        
        # Преобразуване на string методи
        result = self._transpile_string_methods(result)
        
        return result
    
    def _transpile_string_methods(self, line: str) -> str:
        """Преобразува string методи според целевия език."""
        if self.config.target_language == "python":
            # ЖАР: "текст".горен() -> Python: "текст".upper()
            line = re.sub(r'\.горен\(\)', '.upper()', line)
            line = re.sub(r'\.долен\(\)', '.lower()', line)
            line = re.sub(r'\.премахни_празнини\(\)', '.strip()', line)
            line = re.sub(r'\.дължина\(\)', '.len()', line)
        elif self.config.target_language == "ruby":
            # ЖАР: "текст".горен() -> Ruby: "текст".upcase
            line = re.sub(r'\.горен\(\)', '.upcase', line)
            line = re.sub(r'\.долен\(\)', '.downcase', line)
            line = re.sub(r'\.премахни_празнини\(\)', '.strip', line)
            line = re.sub(r'\.дължина\(\)', '.length', line)
        elif self.config.target_language == "php":
            # ЖАР: "текст".горен() -> PHP: strtoupper("текст")
            # Това е по-сложно и изисква парсиране на AST
            pass
        
        return line


def transpile_to_python(zhar_code: str) -> str:
    """Удобна функция за преобразуване към Python."""
    config = TranspilerConfig(target_language="python")
    transpiler = CodeTranspiler(config)
    return transpiler.transpile(zhar_code)


def transpile_to_ruby(zhar_code: str) -> str:
    """Удобна функция за преобразуване към Ruby."""
    config = TranspilerConfig(target_language="ruby")
    transpiler = CodeTranspiler(config)
    return transpiler.transpile(zhar_code)


def transpile_to_php(zhar_code: str) -> str:
    """Удобна функция за преобразуване към PHP."""
    config = TranspilerConfig(target_language="php")
    transpiler = CodeTranspiler(config)
    return transpiler.transpile(zhar_code)


# Пример за използване
if __name__ == "__main__":
    zhar_code = """
функция Здравей(име: Низ) -> Низ:
    ако име.дължина() > 0:
        връщай "Здравей, " + име.горен()
    иначе:
        връщай "Здравей, Свете"
"""
    
    print("=== ЖАР код ===")
    print(zhar_code)
    
    print("\n=== Python ===")
    print(transpile_to_python(zhar_code))
    
    print("\n=== Ruby ===")
    print(transpile_to_ruby(zhar_code))

