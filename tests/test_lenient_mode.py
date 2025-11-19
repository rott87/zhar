"""
Тест на lenient режим за type inference

В lenient режим, когато типът не може да се инференцира,
type checker-ът не хвърля TypecheckError, а използва fallback към "обект" тип.
"""

import unittest
from core.syntax.parser import Parser
from core.enhanced_type_checker import EnhancedTypeChecker, STRICT_TYPES


class TestLenientMode(unittest.TestCase):
    """Тестове за lenient режим на type checker"""
    
    def setUp(self):
        """Проверка че lenient режимът е активиран"""
        self.assertFalse(STRICT_TYPES, "STRICT_TYPES трябва да е False за lenient режим")
    
    def test_function_without_type_annotations(self):
        """Тест: функция без типови анотации не трябва да хвърля TypecheckError"""
        source = """функция сума(а, б)
    връщай а + б
край функция

печат сума(1, 2)
"""
        
        # Парсиране
        parser = Parser(source, use_error_handler=True)
        program = parser.parse()
        
        # Type checking в lenient режим
        checker = EnhancedTypeChecker(strict=False)
        errors = checker.check_program(program)
        
        # В lenient режим не трябва да има TypecheckError
        # (може да има други грешки, но не TypecheckError за липса на типове)
        typecheck_errors = [
            e for e in errors 
            if hasattr(e, 'error_type') and 'TYPE_INFERENCE' in str(e.error_type)
        ]
        
        self.assertEqual(
            len(typecheck_errors), 0,
            f"В lenient режим не трябва да има TypecheckError за липса на типове. "
            f"Намерени: {typecheck_errors}"
        )
    
    def test_assign_without_type_inference(self):
        """Тест: присвояване без типова инференция не трябва да хвърля TypecheckError"""
        source = """нека x = неизвестна_функция()
нека y = x + 5
"""
        
        parser = Parser(source, use_error_handler=True)
        program = parser.parse()
        
        checker = EnhancedTypeChecker(strict=False)
        errors = checker.check_program(program)
        
        # В lenient режим не трябва да има TypecheckError за липса на типова инференция
        typecheck_errors = [
            e for e in errors 
            if hasattr(e, 'error_type') and 'TYPE_INFERENCE' in str(e.error_type)
        ]
        
        self.assertEqual(
            len(typecheck_errors), 0,
            f"В lenient режим не трябва да има TypecheckError за липса на типова инференция. "
            f"Намерени: {typecheck_errors}"
        )
    
    def test_call_without_type_inference(self):
        """Тест: извикване на функция без типова инференция не трябва да хвърля TypecheckError"""
        source = """нека резултат = неизвестна_функция(аргумент1, аргумент2)
"""
        
        parser = Parser(source, use_error_handler=True)
        program = parser.parse()
        
        checker = EnhancedTypeChecker(strict=False)
        errors = checker.check_program(program)
        
        # В lenient режим не трябва да има TypecheckError за липса на типова инференция
        typecheck_errors = [
            e for e in errors 
            if hasattr(e, 'error_type') and 'TYPE_INFERENCE' in str(e.error_type)
        ]
        
        self.assertEqual(
            len(typecheck_errors), 0,
            f"В lenient режим не трябва да има TypecheckError за липса на типова инференция. "
            f"Намерени: {typecheck_errors}"
        )


if __name__ == "__main__":
    unittest.main()

