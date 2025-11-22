"""
Diagnostics - Единен тип за грешки
===================================

Единен тип за грешки от всички слоеве на компилатора:
- Parser (синтактични грешки)
- Semantic Analyzer (семантични грешки)
- Type Checker (типови грешки)
- IR Generator (IR грешки)

Този модул предоставя стабилен интерфейс за грешки, който може да се използва
от tooling, LSP и тестове без да зависи от конкретния слой на компилатора.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import List, Optional, Union


class DiagnosticSeverity(Enum):
    """Сериозност на диагностиката."""
    
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"
    HINT = "hint"


class DiagnosticCategory(Enum):
    """Категория на диагностиката."""
    
    SYNTAX = "syntax"           # Синтактични грешки (parser)
    SEMANTIC = "semantic"       # Семантични грешки (semantic analyzer)
    TYPE = "type"               # Типови грешки (type checker)
    IR = "ir"                   # IR грешки (IR generator)
    RUNTIME = "runtime"         # Runtime грешки (VM)


@dataclass
class Diagnostic:
    """Единен тип за диагностика (грешка/предупреждение) от всички слоеве.
    
    Този клас предоставя стабилен формат за грешки, който може да се използва
    от tooling, LSP и тестове без да зависи от конкретния слой на компилатора.
    
    Атрибути:
        message: Съобщение за грешката
        category: Категория на грешката (SYNTAX, SEMANTIC, TYPE, IR, RUNTIME)
        severity: Серйозност (ERROR, WARNING, INFO, HINT)
        file_path: Път до файла (опционално)
        line: Номер на ред (1-based, опционално)
        column: Номер на колона (1-based, опционално)
        end_line: Краен ред (опционално)
        end_column: Крайна колона (опционално)
        code: Код на грешката (опционално, напр. "UNEXPECTED_TOKEN")
        suggestion: Препоръка за поправка (опционално)
        related_info: Свързана информация (опционално)
    """
    
    message: str
    category: DiagnosticCategory
    severity: DiagnosticSeverity = DiagnosticSeverity.ERROR
    
    # Позиционна информация
    file_path: Optional[str] = None
    line: Optional[int] = None
    column: Optional[int] = None
    end_line: Optional[int] = None
    end_column: Optional[int] = None
    
    # Метаданни
    code: Optional[str] = None
    suggestion: Optional[str] = None
    related_info: Optional[str] = None
    
    def format(self) -> str:
        """Форматира диагностиката за изход.
        
        Returns:
            Форматиран низ с диагностиката
        """
        parts = []
        
        # Позиция
        location = self._format_location()
        if location:
            parts.append(location)
        
        # Серйозност и категория
        severity_str = self.severity.value.upper()
        category_str = self.category.value.upper()
        parts.append(f"{severity_str} ({category_str})")
        
        # Код (ако има)
        if self.code:
            parts.append(f"[{self.code}]")
        
        # Съобщение
        parts.append(self.message)
        
        result = ": ".join(parts)
        
        # Препоръка (ако има)
        if self.suggestion:
            result += f"\n  💡 Препоръка: {self.suggestion}"
        
        # Свързана информация (ако има)
        if self.related_info:
            result += f"\n  ℹ️  {self.related_info}"
        
        return result
    
    def _format_location(self) -> str:
        """Форматира позицията на диагностиката.
        
        Returns:
            Форматиран низ с позицията
        """
        parts = []
        
        if self.file_path:
            parts.append(self.file_path)
        
        if self.line is not None:
            if self.end_line is not None and self.end_line != self.line:
                # Диапазон от редове
                if self.column is not None and self.end_column is not None:
                    parts.append(f"{self.line}:{self.column}-{self.end_line}:{self.end_column}")
                else:
                    parts.append(f"{self.line}-{self.end_line}")
            elif self.column is not None:
                # Един ред с колона
                if self.end_column is not None and self.end_column != self.column:
                    parts.append(f"{self.line}:{self.column}-{self.end_column}")
                else:
                    parts.append(f"{self.line}:{self.column}")
            else:
                # Само ред
                parts.append(str(self.line))
        
        return ":".join(parts) if parts else ""
    
    def to_dict(self) -> dict:
        """Конвертира диагностиката към dict формат (за JSON сериализация).
        
        Returns:
            Dictionary с данните на диагностиката
        """
        return {
            "message": self.message,
            "category": self.category.value,
            "severity": self.severity.value,
            "file_path": self.file_path,
            "line": self.line,
            "column": self.column,
            "end_line": self.end_line,
            "end_column": self.end_column,
            "code": self.code,
            "suggestion": self.suggestion,
            "related_info": self.related_info,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> Diagnostic:
        """Създава Diagnostic от dict формат.
        
        Args:
            data: Dictionary с данните на диагностиката
            
        Returns:
            Diagnostic обект
        """
        return cls(
            message=data["message"],
            category=DiagnosticCategory(data["category"]),
            severity=DiagnosticSeverity(data.get("severity", "error")),
            file_path=data.get("file_path"),
            line=data.get("line"),
            column=data.get("column"),
            end_line=data.get("end_line"),
            end_column=data.get("end_column"),
            code=data.get("code"),
            suggestion=data.get("suggestion"),
            related_info=data.get("related_info"),
        )


# Helper функции за конвертиране от стари типове към Diagnostic

def from_semantic_error(error) -> Diagnostic:
    """Конвертира SemanticError към Diagnostic.
    
    Args:
        error: SemanticError обект
        
    Returns:
        Diagnostic обект
    """
    return Diagnostic(
        message=error.message,
        category=DiagnosticCategory.SEMANTIC,
        severity=DiagnosticSeverity.ERROR,
        file_path=error.file_path,
        line=error.line,
        column=error.column,
        code=error.error_type,
        suggestion=error.suggestion,
    )


def from_parse_error(error) -> Diagnostic:
    """Конвертира ParseError към Diagnostic.
    
    Args:
        error: ParseError обект
        
    Returns:
        Diagnostic обект
    """
    return Diagnostic(
        message=error.message,
        category=DiagnosticCategory.SYNTAX,
        severity=DiagnosticSeverity.ERROR,
        file_path=error.span.file_path if hasattr(error.span, 'file_path') else None,
        line=error.span.start_line,
        column=error.span.start_col,
        end_line=error.span.end_line,
        end_column=error.span.end_col,
        code=error.code.value if hasattr(error.code, 'value') else str(error.code),
        suggestion=error.suggestion,
    )


def from_typecheck_error(error) -> Diagnostic:
    """Конвертира TypecheckError към Diagnostic.
    
    Args:
        error: TypecheckError обект
        
    Returns:
        Diagnostic обект
    """
    return Diagnostic(
        message=error.message,
        category=DiagnosticCategory.TYPE,
        severity=DiagnosticSeverity.ERROR,
        file_path=error.file_path,
        line=error.line,
        column=error.column,
        code=error.error_type,
        suggestion=error.suggestion,
    )


def convert_to_diagnostics(errors: List) -> List[Diagnostic]:
    """Конвертира списък от различни типове грешки към списък от Diagnostic.
    
    Args:
        errors: Списък от грешки (SemanticError, ParseError, TypecheckError, или Diagnostic)
        
    Returns:
        Списък от Diagnostic обекти
    """
    result = []
    for error in errors:
        if isinstance(error, Diagnostic):
            result.append(error)
        else:
            # Опитваме се да конвертираме по име на класа
            error_type = type(error).__name__
            if error_type == "SemanticError":
                result.append(from_semantic_error(error))
            elif error_type == "ParseError":
                result.append(from_parse_error(error))
            elif error_type == "TypecheckError":
                result.append(from_typecheck_error(error))
            else:
                # Fallback: създаваме Diagnostic от низ или dict
                if isinstance(error, str):
                    result.append(Diagnostic(
                        message=error,
                        category=DiagnosticCategory.SEMANTIC,
                        severity=DiagnosticSeverity.ERROR,
                    ))
                elif isinstance(error, dict):
                    result.append(Diagnostic.from_dict(error))
                else:
                    # Последен опит: конвертираме към низ
                    result.append(Diagnostic(
                        message=str(error),
                        category=DiagnosticCategory.SEMANTIC,
                        severity=DiagnosticSeverity.ERROR,
                    ))
    return result

