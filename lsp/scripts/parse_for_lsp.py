#!/usr/bin/env python3
"""Python скрипт за парсиране на ЖАР код за LSP.

Генерира JSON с tokens, errors, symbols и AST за използване от Rust LSP сървъра.
"""

import sys
import json
from pathlib import Path

# Добавяне на core към пътя
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from core.syntax.parser import Parser, ParseError
from core.syntax.lexer import tokenize, LexError
from core.typecheck_v3 import typecheck_v3, TypecheckError
from core.syntax.ast import Program, Function, Assign, Class, Parameter


def parse_code(code: str) -> dict:
    """Парсира код и връща tokens, errors, symbols и AST."""
    result = {
        "success": False,
        "tokens": [],
        "errors": [],
        "symbols": [],
        "ast": None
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
        prog: Program | None = None
        try:
            prog = parser.parse()
            result["success"] = True
            result["ast"] = ast_to_dict(prog)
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
        
        # Type checking (ако парсирането е успешно)
        if prog is not None:
            try:
                type_errors = typecheck_v3(prog, strict_mode=False, file_path=None, use_bulgarian=True)
                for err in type_errors:
                    error_info = {
                        "line": err.line if err.line is not None else 1,
                        "column": err.column if err.column is not None else 1,
                        "length": None,
                        "code": err.error_type,
                        "message": err.message,
                        "message_bg": err.message,
                        "suggestion": err.suggestion
                    }
                    result["errors"].append(error_info)
            except Exception as e:
                # Type checking грешка не трябва да спира процеса
                pass
        
        # Извличане на символи от AST
        if prog is not None:
            result["symbols"] = extract_symbols(prog)
    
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
    # Keyword types (both KW_ prefixed and short names from lexer)
    keywords = {
        # KW_ prefixed versions
        "KW_IF", "KW_ELSE", "KW_WHILE", "KW_FOR", "KW_FUNC", "KW_RETURN",
        "KW_LET", "KW_CONST", "KW_PRINT", "KW_END", "KW_IN", "KW_AND",
        "KW_OR", "KW_NOT", "KW_TRUE", "KW_FALSE", "KW_NULL", "KW_NONE",
        "KW_CLASS", "KW_BREAK", "KW_CONTINUE", "KW_IMPORT", "KW_FROM",
        "KW_AS", "KW_TRY", "KW_CATCH", "KW_FINALLY", "KW_THROW",
        # Short names (from lexer mapping)
        "IF", "ELSE", "ELIF", "WHILE", "FOR", "FUNC", "RETURN",
        "LET", "VAL", "CONST", "PRINT", "SHOW", "END", "IN", "AND",
        "OR", "NOT", "TRUE", "FALSE", "NULL", "NONE", "EMPTY",
        "CLASS", "METHOD", "INHERIT", "BREAK", "CONTINUE", "EXIT", "STOP",
        "IMPORT", "MODULE", "EXPORT", "AS", "ALL", "FROM", "TO", "STEP",
        "TRY", "CATCH", "FINALLY", "THROW", "ASSERT", "TEST", "VALIDATE",
        "THEN", "LOOP", "EACH", "WAIT", "ALSO", "EXCEPT",
        "PUBLIC", "PRIVATE", "PROTECTED", "STATIC"
    }
    
    # Type keywords
    type_keywords = {
        "KW_INT", "KW_FLOAT", "KW_STRING", "KW_BOOL", "KW_LIST", "KW_DICT",
        "KW_SET", "KW_TUPLE",
        # Short names
        "INT", "FLOAT", "STRING", "BOOL", "LIST", "DICT", "SET", "TUPLE", "OBJECT"
    }
    
    if kind in keywords:
        return "keyword"
    elif kind in type_keywords:
        return "type"
    elif kind in ("STRING", "STR"):
        return "string"
    elif kind in ("NUMBER", "NUM", "INT", "FLOAT"):
        return "number"
    elif kind == "IDENT":
        return "variable"
    elif kind in ("OP", "PLUS", "MINUS", "MUL", "DIV", "MOD", "POW", "EQ", "NE", "LT", "GT", "LE", "GE", "ASSIGN"):
        return "operator"
    elif kind in ("LPAREN", "RPAREN", "LBRACE", "RBRACE", "LBRACKET", "RBRACKET", "COMMA", "SEMICOLON", "COLON", "DOT", "ARROW",
                   "(", ")", "[", "]", "{", "}", ",", ";", ":", "DOUBLE_COLON"):
        return "punctuation"
    elif kind in ("COMMENT", "LINE_COMMENT", "BLOCK_COMMENT"):
        return "comment"
    elif kind == "EOF":
        return "punctuation"  # EOF is not really punctuation, but we don't want it as unknown
    else:
        return "unknown"


def ast_to_dict(prog: Program) -> dict:
    """Конвертира AST към dictionary за JSON сериализация."""
    # За сега връщаме празен dict
    # В бъдеще трябва да сериализираме AST структурата
    return {
        "type": "Program",
        "statements": []
    }


def extract_symbols(prog: Program) -> list:
    """Извлича символи от AST."""
    symbols = []
    
    # Обхождане на statements в Program
    for stmt in prog.body:
        # Функции
        if isinstance(stmt, Function):
            # Това е функция
            symbols.append({
                "name": stmt.name,
                "kind": "function",
                "line": stmt.line,
                "column": stmt.col,
                "length": len(stmt.name),
                "symbol_type": stmt.return_type.type_name if stmt.return_type else None,
                "documentation": None
            })
            
            # Параметри на функцията
            for param in stmt.params:
                if isinstance(param, Parameter):
                    symbols.append({
                        "name": param.name,
                        "kind": "parameter",
                        "line": param.line,
                        "column": param.col,
                        "length": len(param.name),
                        "symbol_type": param.type_annotation.type_name if param.type_annotation else None,
                        "documentation": None
                    })
                else:
                    # Параметър е низ (име)
                    symbols.append({
                        "name": param,
                        "kind": "parameter",
                        "line": stmt.line,
                        "column": stmt.col,
                        "length": len(param),
                        "symbol_type": None,
                        "documentation": None
                    })
        
        # Променливи (нека име = ...)
        elif isinstance(stmt, Assign):
            # Това е декларация (нека или константа)
            # В AST Assign е както декларация, така и присвояване
            # За сега третираме всички като променливи
            kind = "variable"
            # TODO: Разграничи декларация от присвояване
            # Може да се използва контекст или допълнителна информация
            
            symbols.append({
                "name": stmt.name,
                "kind": kind,
                "line": stmt.line,
                "column": stmt.col,
                "length": len(stmt.name),
                "symbol_type": stmt.type_annotation.type_name if stmt.type_annotation else None,
                "documentation": None
            })
        
        # Класове
        elif isinstance(stmt, Class):
            # Това е клас
            symbols.append({
                "name": stmt.name,
                "kind": "class",
                "line": stmt.line,
                "column": stmt.col,
                "length": len(stmt.name),
                "symbol_type": None,
                "documentation": None
            })
            
            # Методи на класа
            for method in stmt.methods:
                if isinstance(method, Function):
                    symbols.append({
                        "name": method.name,
                        "kind": "function",
                        "line": method.line,
                        "column": method.col,
                        "length": len(method.name),
                        "symbol_type": method.return_type.type_name if method.return_type else None,
                        "documentation": None
                    })
    
    return symbols


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(json.dumps({"success": False, "error": "No code provided"}))
        sys.exit(1)
    
    code = sys.argv[1]
    result = parse_code(code)
    print(json.dumps(result, ensure_ascii=False))

