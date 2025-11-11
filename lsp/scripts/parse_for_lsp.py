#!/usr/bin/env python3
"""Python скрипт за парсиране на ЖАР код за LSP.

Генерира JSON с tokens и errors за използване от Rust LSP сървъра.
"""

import sys
import json
from pathlib import Path

# Добавяне на core към пътя
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from core.syntax.parser import Parser, ParseError
from core.syntax.lexer import tokenize, LexError


def parse_code(code: str) -> dict:
    """Парсира код и връща tokens и errors."""
    result = {
        "success": False,
        "tokens": [],
        "errors": []
    }
    
    try:
        # Токенизиране
        tokens = list(tokenize(code))
        
        # Конвертиране на tokens
        for tok in tokens:
            token_info = {
                "line": tok.line,
                "column": tok.col,
                "length": len(tok.value),
                "kind": map_token_kind(tok.kind),
                "value": tok.value
            }
            result["tokens"].append(token_info)
        
        # Парсиране
        parser = Parser(code)
        try:
            prog = parser.parse()
            result["success"] = True
        except ParseError as e:
            # Парсер грешка
            error_info = {
                "line": getattr(e, 'line', 1),
                "column": getattr(e, 'col', 1),
                "length": None,
                "code": "PARSE_ERROR",
                "message": str(e),
                "message_bg": str(e)  # За сега същото съобщение
            }
            result["errors"].append(error_info)
        except Exception as e:
            # Други грешки
            error_info = {
                "line": 1,
                "column": 1,
                "length": None,
                "code": "UNKNOWN_ERROR",
                "message": str(e),
                "message_bg": str(e)
            }
            result["errors"].append(error_info)
        
        # Проверка за лексер грешки
        if hasattr(parser, 'errors') and parser.errors:
            for err in parser.errors:
                error_info = {
                    "line": getattr(err, 'line', 1),
                    "column": getattr(err, 'col', 1),
                    "length": None,
                    "code": "LEX_ERROR",
                    "message": str(err),
                    "message_bg": str(err)
                }
                result["errors"].append(error_info)
    
    except LexError as e:
        # Лексер грешка
        error_info = {
            "line": getattr(e, 'line', 1),
            "column": getattr(e, 'col', 1),
            "length": None,
            "code": "LEX_ERROR",
            "message": str(e),
            "message_bg": str(e)
        }
        result["errors"].append(error_info)
    except Exception as e:
        # Неочаквана грешка
        error_info = {
            "line": 1,
            "column": 1,
            "length": None,
            "code": "UNKNOWN_ERROR",
            "message": str(e),
            "message_bg": str(e)
        }
        result["errors"].append(error_info)
    
    return result


def map_token_kind(kind: str) -> str:
    """Мапира token kind към LSP semantic token type."""
    # Keyword types
    keywords = {
        "KW_IF", "KW_ELSE", "KW_WHILE", "KW_FOR", "KW_FUNC", "KW_RETURN",
        "KW_LET", "KW_CONST", "KW_PRINT", "KW_END", "KW_IN", "KW_AND",
        "KW_OR", "KW_NOT", "KW_TRUE", "KW_FALSE", "KW_NULL", "KW_NONE"
    }
    
    # Type keywords
    type_keywords = {
        "KW_INT", "KW_FLOAT", "KW_STRING", "KW_BOOL", "KW_LIST", "KW_DICT",
        "KW_SET", "KW_TUPLE"
    }
    
    if kind in keywords:
        return "keyword"
    elif kind in type_keywords:
        return "type"
    elif kind == "STRING":
        return "string"
    elif kind == "NUMBER":
        return "number"
    elif kind == "IDENT":
        return "variable"
    elif kind == "OP":
        return "operator"
    elif kind in ("LPAREN", "RPAREN", "LBRACE", "RBRACE", "LBRACKET", "RBRACKET", "COMMA", "SEMICOLON", "COLON", "DOT"):
        return "punctuation"
    else:
        return "unknown"


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(json.dumps({"success": False, "error": "No code provided"}))
        sys.exit(1)
    
    code = sys.argv[1]
    result = parse_code(code)
    print(json.dumps(result, ensure_ascii=False))

