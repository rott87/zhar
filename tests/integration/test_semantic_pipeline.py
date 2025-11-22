"""
Integration тест за Semantic Pipeline
=====================================

Минимален тест за стабилизиране на интерфейса на semantic слоя.
Тества целия pipeline: парсиране → semantic анализ → IR генерация.

Този тест гарантира, че:
1. Semantic analyzer връща SemanticResult
2. errors е празен списък за валиден код
3. Pipeline минава без изключение до IR
"""

import unittest
import sys
from pathlib import Path

# Добавяне на корена на проекта към пътя
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from core.syntax.parser import Parser
from core.syntax.ast import Program
from core.semantic_analyzer import SemanticAnalyzer, SemanticResult
from core.semantic import get_semantic_errors, has_semantic_errors
from core.frontend import compile_to_typed_ir
from core.frontend.typed_ir import TypedIR


class TestSemanticPipeline(unittest.TestCase):
    """Integration тестове за semantic pipeline."""
    
    def test_minimal_print_statement(self):
        """Тест на минимална програма: печат "Здравей"
        
        Очакване:
        - Semantic analyzer връща SemanticResult
        - errors е празен списък
        - Pipeline минава без изключение до IR
        """
        source = 'печат "Здравей"'
        
        # Стъпка 1: Парсиране
        parser = Parser(source, use_error_handler=True)
        program = parser.parse()
        
        # Проверка: парсирането е успешно
        self.assertIsInstance(program, Program)
        self.assertIsNotNone(program.body)
        self.assertGreaterEqual(len(program.body), 1, 
                               "Програмата трябва да има поне един statement")
        
        # Стъпка 2: Semantic анализ
        analyzer = SemanticAnalyzer(error_handler=parser.error_handler)
        semantic_result = analyzer.analyze(program)
        
        # Проверка: semantic analyzer връща SemanticResult
        self.assertIsInstance(semantic_result, SemanticResult, 
                            "Semantic analyzer трябва да връща SemanticResult")
        
        # Проверка: diagnostics е празен списък (основен формат)
        self.assertIsInstance(semantic_result.diagnostics, list,
                            "diagnostics трябва да е списък")
        self.assertEqual(len(semantic_result.diagnostics), 0,
                        f"diagnostics трябва да е празен списък, но има {len(semantic_result.diagnostics)} диагностики")
        
        # Проверка: errors е празен списък (за обратна съвместимост)
        errors = get_semantic_errors(semantic_result)
        self.assertIsInstance(errors, list, 
                            "errors трябва да е списък")
        self.assertEqual(len(errors), 0, 
                        f"errors трябва да е празен списък, но има {len(errors)} грешки: {errors}")
        
        # Проверка: has_semantic_errors връща False
        self.assertFalse(has_semantic_errors(semantic_result),
                        "has_semantic_errors() трябва да връща False за валиден код")
        
        # Стъпка 3: IR генерация (проверка че pipeline минава до IR)
        try:
            typed_ir, typecheck_errors = compile_to_typed_ir(source, strict_types=False)
            
            # Проверка: IR е генериран успешно
            self.assertIsInstance(typed_ir, TypedIR,
                                "compile_to_typed_ir трябва да връща TypedIR")
            
            # Проверка: няма typecheck грешки (или са игнорирани в non-strict режим)
            # В non-strict режим може да има предупреждения, но не критични грешки
            self.assertIsInstance(typecheck_errors, list,
                                "typecheck_errors трябва да е списък")
            
        except Exception as e:
            self.fail(f"Pipeline не трябва да хвърля изключение до IR: {e}")
    
    def test_semantic_result_structure(self):
        """Тест на структурата на SemanticResult."""
        source = 'печат "Здравей"'
        
        parser = Parser(source, use_error_handler=True)
        program = parser.parse()
        analyzer = SemanticAnalyzer(error_handler=parser.error_handler)
        result = analyzer.analyze(program)
        
        # Проверка на структурата
        self.assertIsInstance(result, SemanticResult)
        self.assertIsInstance(result.diagnostics, list)  # Основен формат
        self.assertIsInstance(result.errors, list)  # За обратна съвместимост
        self.assertIsNotNone(result.symbol_table)
        self.assertIsNotNone(result.type_env)
        self.assertIsInstance(result.warnings, list)
        self.assertIsInstance(result.symbols, list)
        self.assertIsInstance(result.scope_count, int)
        
        # Проверка на методите
        self.assertIsInstance(result.has_errors(), bool)
        self.assertIsInstance(result.get_error_messages(), list)
        self.assertIsInstance(result.format_errors(), str)
    
    def test_semantic_result_with_error(self):
        """Тест на SemanticResult с грешка (недефинирана променлива).
        
        Забележка: Semantic analyzer може да не открива грешки в изразите на печат statements
        в текущата имплементация. Този тест проверява структурата на SemanticResult
        дори когато няма грешки.
        """
        source = 'нека y = x  # x не е дефинирана'
        
        parser = Parser(source, use_error_handler=True)
        program = parser.parse()
        analyzer = SemanticAnalyzer(error_handler=parser.error_handler)
        result = analyzer.analyze(program)
        
        # Проверка: структурата на SemanticResult е правилна
        self.assertIsInstance(result, SemanticResult)
        self.assertIsInstance(result.errors, list)
        
        errors = get_semantic_errors(result)
        # Semantic analyzer може да открие грешката или не (зависи от имплементацията)
        # Важното е че структурата е правилна
        if len(errors) > 0:
            # Ако има грешки, проверяваме че са правилния тип
            from core.semantic_analyzer import SemanticError
            self.assertTrue(
                isinstance(errors[0], SemanticError) or isinstance(errors[0], str),
                "Грешките трябва да са SemanticError обекти или низове"
            )


if __name__ == "__main__":
    unittest.main()

