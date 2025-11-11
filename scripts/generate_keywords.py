#!/usr/bin/env python3
"""
Генератор на таблици с ключови думи за Python, Rust и C++ лексери
Използва централизирания keywords.yaml като източник на истина
"""

import yaml
import json
import sys
from pathlib import Path
from unicodedata import normalize

# Път към централизирания файл
KEYWORDS_YAML = Path(__file__).parent.parent / "data" / "keywords.yaml"
OUTPUT_DIR = Path(__file__).parent.parent


def normalize_nfc(text: str) -> str:
    """Нормализира текст до NFC форма."""
    return normalize("NFC", text)


def load_keywords() -> dict:
    """Зарежда ключовите думи от YAML файла."""
    with open(KEYWORDS_YAML, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data


def generate_python_keywords(keywords_data: dict) -> str:
    """Генерира Python dictionary с ключови думи."""
    keywords = keywords_data["keywords"]
    lines = ["KEYWORDS = {"]
    
    # Групиране по категории за по-добра организация
    for kw in keywords:
        keyword = normalize_nfc(kw["keyword"])
        token = kw["token"]
        alternatives = kw.get("alternatives", [])
        
        # Основна дума
        lines.append(f'    "{keyword}": "{token}",')
        
        # Алтернативни варианти
        for alt in alternatives:
            alt_normalized = normalize_nfc(alt)
            lines.append(f'    "{alt_normalized}": "{token}",  # алтернатива на {keyword}')
    
    lines.append("}")
    return "\n".join(lines)


def generate_rust_keywords(keywords_data: dict) -> str:
    """Генерира Rust код с ключови думи."""
    keywords = keywords_data["keywords"]
    lines = [
        "// Auto-generated from keywords.yaml",
        "// DO NOT EDIT MANUALLY",
        "",
        "use std::collections::HashMap;",
        "",
        "impl BulgarianKeywords {",
        "    pub fn new() -> Self {",
        "        let mut keywords = HashMap::new();",
        "",
    ]
    
    # Генериране на insert statements
    for kw in keywords:
        keyword = normalize_nfc(kw["keyword"])
        token = kw["token"]
        alternatives = kw.get("alternatives", [])
        
        # Основна дума
        lines.append(f'        keywords.insert("{keyword}".to_string(), "{token}".to_string());')
        
        # Алтернативни варианти
        for alt in alternatives:
            alt_normalized = normalize_nfc(alt)
            lines.append(f'        keywords.insert("{alt_normalized}".to_string(), "{token}".to_string());  // алтернатива на {keyword}')
    
    lines.extend([
        "",
        "        Self {",
        "            keywords,",
        "            word_operators: HashMap::new(),  // TODO: генерирай от отделна таблица",
        "            unicode_symbols: HashMap::new(),  // TODO: генерирай от отделна таблица",
        "        }",
        "    }",
        "}",
    ])
    
    return "\n".join(lines)


def generate_cpp_keywords(keywords_data: dict) -> str:
    """Генерира C++ код с ключови думи за normalize_keyword функция."""
    keywords = keywords_data["keywords"]
    lines = [
        "// Auto-generated from keywords.yaml",
        "// DO NOT EDIT MANUALLY",
        "",
        "TokenKind Lexer::normalize_keyword(const std::string& value) {",
    ]
    
    # Групиране по токен за по-ефективен код
    token_groups = {}
    for kw in keywords:
        token = kw["token"]
        if token not in token_groups:
            token_groups[token] = []
        keyword = normalize_nfc(kw["keyword"])
        token_groups[token].append(keyword)
        for alt in kw.get("alternatives", []):
            alt_normalized = normalize_nfc(alt)
            token_groups[token].append(alt_normalized)
    
    # Генериране на if statements
    for token, keyword_list in sorted(token_groups.items()):
        if len(keyword_list) == 1:
            lines.append(f'    if (value == "{keyword_list[0]}") return TokenKind::{token};')
        else:
            conditions = " || ".join([f'value == "{kw}"' for kw in keyword_list])
            lines.append(f'    if ({conditions}) return TokenKind::{token};')
    
    lines.extend([
        "",
        "    return TokenKind::IDENTIFIER;",
        "}",
    ])
    
    return "\n".join(lines)


def generate_keywords_json(keywords_data: dict) -> str:
    """Генерира JSON файл с ключовите думи за справка."""
    keywords = keywords_data["keywords"]
    result = {}
    
    for kw in keywords:
        keyword = normalize_nfc(kw["keyword"])
        token = kw["token"]
        result[keyword] = {
            "token": token,
            "category": kw["category"],
            "alternatives": [normalize_nfc(alt) for alt in kw.get("alternatives", [])]
        }
    
    return json.dumps(result, ensure_ascii=False, indent=2)


def main():
    """Главна функция за генериране на всички файлове."""
    print("Зареждане на keywords.yaml...")
    keywords_data = load_keywords()
    
    print("Генериране на Python ключови думи...")
    python_code = generate_python_keywords(keywords_data)
    python_output = OUTPUT_DIR / "core" / "keywords_generated.py"
    with open(python_output, "w", encoding="utf-8") as f:
        f.write("# Auto-generated from keywords.yaml\n")
        f.write("# DO NOT EDIT MANUALLY\n\n")
        f.write(python_code)
        f.write("\n")
    print(f"✅ Генериран: {python_output}")
    
    print("Генериране на Rust ключови думи...")
    rust_code = generate_rust_keywords(keywords_data)
    rust_output = OUTPUT_DIR / "rust_core" / "src" / "keywords_generated.rs"
    with open(rust_output, "w", encoding="utf-8") as f:
        f.write(rust_code)
        f.write("\n")
    print(f"✅ Генериран: {rust_output}")
    
    print("Генериране на C++ ключови думи...")
    cpp_code = generate_cpp_keywords(keywords_data)
    cpp_output = OUTPUT_DIR / "core" / "native" / "cpp" / "keywords_generated.cpp"
    with open(cpp_output, "w", encoding="utf-8") as f:
        f.write(cpp_code)
        f.write("\n")
    print(f"✅ Генериран: {cpp_output}")
    
    print("Генериране на JSON файл...")
    json_data = generate_keywords_json(keywords_data)
    json_output = OUTPUT_DIR / "data" / "keywords.json"
    with open(json_output, "w", encoding="utf-8") as f:
        f.write(json_data)
        f.write("\n")
    print(f"✅ Генериран: {json_output}")
    
    print("\n✅ Всички файлове са генерирани успешно!")
    print(f"📝 Източник на истина: {KEYWORDS_YAML}")
    print("💡 За да обновиш лексерите, регенерирай файловете с: python scripts/generate_keywords.py")


if __name__ == "__main__":
    main()

