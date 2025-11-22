"""
Error Handler за Core Syntax
=============================

Структурирана обработка на грешки по време на парсване с:
- Структурирани грешки с код и позиция
- Error recovery механизми
- Suggestions за поправка
- Error accumulation (не спира при първата грешка)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Tuple


class ParseErrorCode(Enum):
    """Кодове на синтактични грешки."""
    
    # Основни грешки
    UNEXPECTED_TOKEN = "unexpected_token"
    MISSING_TOKEN = "missing_token"
    UNEXPECTED_EOF = "unexpected_eof"
    INVALID_EXPRESSION = "invalid_expression"
    
    # Statement грешки
    INVALID_STATEMENT = "invalid_statement"
    MISSING_BLOCK_END = "missing_block_end"
    MISSING_FUNCTION_END = "missing_function_end"
    MISSING_IF_END = "missing_if_end"
    MISSING_LOOP_END = "missing_loop_end"
    
    # Expression грешки
    MISSING_OPERAND = "missing_operand"
    MISSING_OPERATOR = "missing_operator"
    INVALID_OPERATOR = "invalid_operator"
    MISSING_PARENTHESIS = "missing_parenthesis"
    MISSING_BRACKET = "missing_bracket"
    MISSING_BRACE = "missing_brace"
    
    # Type annotation грешки
    INVALID_TYPE_ANNOTATION = "invalid_type_annotation"
    MISSING_TYPE_ANNOTATION = "missing_type_annotation"
    
    # Function грешки
    MISSING_FUNCTION_PARAMS = "missing_function_params"
    MISSING_FUNCTION_BODY = "missing_function_body"
    DUPLICATE_PARAMETER = "duplicate_parameter"
    
    # Declaration грешки
    MISSING_VARIABLE_NAME = "missing_variable_name"
    MISSING_ASSIGNMENT = "missing_assignment"
    INVALID_DECLARATION = "invalid_declaration"


@dataclass
class Span:
    """Позиция в изходния код."""
    
    start_line: int
    start_col: int
    end_line: int
    end_col: int
    
    @classmethod
    def from_token(cls, token) -> Span:
        """Създава Span от токен."""
        return cls(
            start_line=token.line,
            start_col=token.col,
            end_line=token.line,
            end_col=token.col + len(token.value) if hasattr(token, 'value') else token.col
        )
    
    @classmethod
    def from_tokens(cls, start_token, end_token) -> Span:
        """Създава Span от два токена."""
        return cls(
            start_line=start_token.line,
            start_col=start_token.col,
            end_line=end_token.line,
            end_col=end_token.col + len(end_token.value) if hasattr(end_token, 'value') else end_token.col
        )
    
    def __str__(self) -> str:
        if self.start_line == self.end_line:
            return f"ред {self.start_line}, колона {self.start_col}-{self.end_col}"
        return f"редове {self.start_line}-{self.end_line}, колони {self.start_col}-{self.end_col}"


@dataclass
class ParseError:
    """Структурирана синтактична грешка."""
    
    code: ParseErrorCode
    span: Span
    message: str
    expected: Optional[str] = None
    received: Optional[str] = None
    suggestion: Optional[str] = None
    context: Optional[str] = None
    
    def __str__(self) -> str:
        """Форматиране на грешката."""
        parts = [f"[{self.code.value}] {self.message}"]
        if self.span:
            parts.append(f"На {self.span}")
        if self.expected:
            parts.append(f"Очаквано: {self.expected}")
        if self.received:
            parts.append(f"Получено: {self.received}")
        if self.suggestion:
            parts.append(f"Предложение: {self.suggestion}")
        return "\n".join(parts)


@dataclass
class ErrorContext:
    """Контекст за грешка."""
    
    source_lines: List[str]
    error_span: Span
    
    def get_error_line(self) -> str:
        """Връща реда с грешката."""
        if self.error_span.start_line <= len(self.source_lines):
            return self.source_lines[self.error_span.start_line - 1]
        return ""
    
    def get_error_pointer(self) -> str:
        """Връща указател към грешката."""
        line = self.get_error_line()
        if not line:
            return ""
        pointer = " " * (self.error_span.start_col - 1) + "^"
        if self.error_span.end_col > self.error_span.start_col:
            pointer += "~" * (self.error_span.end_col - self.error_span.start_col - 1)
        return pointer


class ErrorHandler:
    """Handler за обработка на грешки по време на парсване."""
    
    def __init__(self, source: str):
        """Инициализира error handler.
        
        Args:
            source: Изходният код
        """
        self.source = source
        self.source_lines = source.split("\n")
        self.errors: List[ParseError] = []
        self.warnings: List[ParseError] = []
        self.recovery_points: List[Tuple[str, int]] = []  # (token_kind, position)
    
    def add_error(
        self,
        code: ParseErrorCode,
        span: Span,
        message: str,
        expected: Optional[str] = None,
        received: Optional[str] = None,
        suggestion: Optional[str] = None
    ) -> None:
        """Добавя грешка.
        
        Args:
            code: Код на грешката
            span: Позиция на грешката
            message: Съобщение
            expected: Очаквано (опционално)
            received: Получено (опционално)
            suggestion: Предложение за поправка (опционално)
        """
        error = ParseError(
            code=code,
            span=span,
            message=message,
            expected=expected,
            received=received,
            suggestion=suggestion,
            context=self._get_context(span)
        )
        self.errors.append(error)
    
    def add_warning(
        self,
        code: ParseErrorCode,
        span: Span,
        message: str,
        suggestion: Optional[str] = None
    ) -> None:
        """Добавя предупреждение.
        
        Args:
            code: Код на предупреждението
            span: Позиция
            message: Съобщение
            suggestion: Предложение (опционално)
        """
        warning = ParseError(
            code=code,
            span=span,
            message=message,
            suggestion=suggestion,
            context=self._get_context(span)
        )
        self.warnings.append(warning)
    
    def unexpected_token(
        self,
        token,
        expected: Optional[str] = None,
        suggestion: Optional[str] = None
    ) -> None:
        """Добавя грешка за неочакван токен.
        
        Args:
            token: Токенът
            expected: Очакван токен (опционално)
            suggestion: Предложение (опционално)
        """
        span = Span.from_token(token)
        received = f"{token.kind}('{token.value}')" if hasattr(token, 'value') else str(token.kind)
        
        message = f"Неочакван токен: {received}"
        if expected:
            message += f", очаквано: {expected}"
        
        self.add_error(
            code=ParseErrorCode.UNEXPECTED_TOKEN,
            span=span,
            message=message,
            expected=expected,
            received=received,
            suggestion=suggestion
        )
    
    def missing_token(
        self,
        position: Tuple[int, int],
        expected: str,
        suggestion: Optional[str] = None
    ) -> None:
        """Добавя грешка за липсващ токен.
        
        Args:
            position: Позиция (line, col)
            expected: Очакван токен
            suggestion: Предложение (опционално)
        """
        line, col = position
        span = Span(line, col, line, col)
        
        message = f"Липсва токен: {expected}"
        
        self.add_error(
            code=ParseErrorCode.MISSING_TOKEN,
            span=span,
            message=message,
            expected=expected,
            suggestion=suggestion
        )
    
    def unexpected_eof(
        self,
        position: Tuple[int, int],
        expected: Optional[str] = None,
        suggestion: Optional[str] = None
    ) -> None:
        """Добавя грешка за неочакван край на файла.
        
        Args:
            position: Позиция (line, col)
            expected: Очаквано (опционално)
            suggestion: Предложение (опционално)
        """
        line, col = position
        span = Span(line, col, line, col)
        
        message = "Неочакван край на файла"
        if expected:
            message += f", очаквано: {expected}"
        
        self.add_error(
            code=ParseErrorCode.UNEXPECTED_EOF,
            span=span,
            message=message,
            expected=expected,
            suggestion=suggestion
        )
    
    def add_recovery_point(self, token_kind: str, position: int) -> None:
        """Добавя точка за error recovery.
        
        Args:
            token_kind: Вид на токена
            position: Позиция
        """
        self.recovery_points.append((token_kind, position))
    
    def get_recovery_points(self) -> List[Tuple[str, int]]:
        """Връща точките за recovery."""
        return self.recovery_points.copy()
    
    def has_errors(self) -> bool:
        """Проверява дали има грешки."""
        return len(self.errors) > 0
    
    def has_warnings(self) -> bool:
        """Проверява дали има предупреждения."""
        return len(self.warnings) > 0
    
    def get_errors(self) -> List[ParseError]:
        """Връща всички грешки."""
        return self.errors.copy()
    
    def get_warnings(self) -> List[ParseError]:
        """Връща всички предупреждения."""
        return self.warnings.copy()
    
    def get_diagnostics(self) -> List:
        """Връща списък от Diagnostic обекти.
        
        Returns:
            Списък от Diagnostic обекти (импортира се динамично за да избегнем circular imports)
        """
        from ..diagnostics import Diagnostic, DiagnosticCategory, DiagnosticSeverity, from_parse_error
        
        diagnostics = []
        # Конвертираме грешките
        for error in self.errors:
            diagnostics.append(from_parse_error(error))
        # Конвертираме предупрежденията
        for warning in self.warnings:
            diag = from_parse_error(warning)
            diag.severity = DiagnosticSeverity.WARNING
            diagnostics.append(diag)
        
        return diagnostics
    
    def format_errors(self) -> str:
        """Форматира всички грешки за показване."""
        if not self.errors:
            return ""
        
        lines = []
        for i, error in enumerate(self.errors, 1):
            lines.append(f"Грешка {i}: {error}")
            if error.context:
                ctx = ErrorContext(self.source_lines, error.span)
                error_line = ctx.get_error_line()
                pointer = ctx.get_error_pointer()
                if error_line:
                    lines.append(f"  {error_line}")
                    lines.append(f"  {pointer}")
        
        return "\n".join(lines)
    
    def _get_context(self, span: Span) -> str:
        """Връща контекст около грешката."""
        if span.start_line <= len(self.source_lines):
            return self.source_lines[span.start_line - 1]
        return ""
    
    def clear(self) -> None:
        """Изчиства всички грешки и предупреждения."""
        self.errors.clear()
        self.warnings.clear()
        self.recovery_points.clear()

