"""
Тестове за българска интеграция в ЖАР
Тества новите функционалности: ключови думи, import, let, for statements
"""

import unittest
import sys
import os

# Добавяне на пътя към проекта
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from core.lexer import lex, KEYWORDS
from core.parser import Parser
from core.zhar_ast import Import, Let, For, Print, If, While, Function


class TestBulgarianKeywords(unittest.TestCase):
    """Тестове за български ключови думи"""
    
    def test_basic_keywords_recognized(self):
        """Тест: Основни ключови думи се разпознават"""
        keywords_to_test = [
            "ако", "иначе", "докато", "за", "в", "функция",
            "връщай", "край", "и", "или", "не"
        ]
        
        for keyword in keywords_to_test:
            with self.subTest(keyword=keyword):
                tokens = lex(keyword)
                self.assertEqual(len(tokens), 1)
                self.assertTrue(tokens[0].kind.startswith("KW_"))
                self.assertEqual(tokens[0].value, keyword)
    
    def test_extended_keywords_recognized(self):
        """Тест: Разширени ключови думи се разпознават"""
        extended_keywords = [
            "нека", "истина", "лъжа", "импортирай", "като",
            "прекъсни", "продължи", "опитай", "хвани", "накрая"
        ]
        
        for keyword in extended_keywords:
            with self.subTest(keyword=keyword):
                tokens = lex(keyword)
                self.assertEqual(len(tokens), 1)
                self.assertTrue(tokens[0].kind.startswith("KW_"))
    
    def test_type_keywords_recognized(self):
        """Тест: Ключови думи за типове се разпознават"""
        type_keywords = [
            "цяло", "реално", "низ", "булев", "списък",
            "речник", "множество", "кортеж"
        ]
        
        for keyword in type_keywords:
            with self.subTest(keyword=keyword):
                tokens = lex(keyword)
                self.assertEqual(len(tokens), 1)
                self.assertTrue(tokens[0].kind.startswith("KW_"))
    
    def test_keywords_count(self):
        """Тест: Броят на ключовите думи е достатъчен"""
        self.assertGreater(len(KEYWORDS), 50, 
                          "Трябва да има поне 50 ключови думи")
    
    def test_bulgarian_identifiers(self):
        """Тест: Български идентификатори се разпознават"""
        identifiers = ["променлива", "функция_тест", "обект123"]
        
        for ident in identifiers:
            with self.subTest(ident=ident):
                tokens = lex(ident)
                self.assertEqual(len(tokens), 1)
                # Lexer връща ID, не IDENT
                self.assertEqual(tokens[0].kind, "ID")
                self.assertEqual(tokens[0].value, ident)


class TestImportStatement(unittest.TestCase):
    """Тестове за import statement"""
    
    def test_import_string_literal(self):
        """Тест: Импортиране със string literal"""
        code = 'импортирай "тест"'
        tokens = lex(code)
        parser = Parser(tokens)
        ast = parser.parse()
        
        self.assertEqual(len(ast.statements), 1)
        self.assertIsInstance(ast.statements[0], Import)
        self.assertEqual(ast.statements[0].module, "тест")
        self.assertIsNone(ast.statements[0].alias)
    
    def test_import_with_alias(self):
        """Тест: Импортиране с псевдоним"""
        code = 'импортирай "модул" като м'
        tokens = lex(code)
        parser = Parser(tokens)
        ast = parser.parse()
        
        self.assertEqual(len(ast.statements), 1)
        self.assertIsInstance(ast.statements[0], Import)
        self.assertEqual(ast.statements[0].module, "модул")
        self.assertEqual(ast.statements[0].alias, "м")
    
    def test_import_identifier(self):
        """Тест: Импортиране с identifier (не се поддържа, само string)"""
        code = 'импортирай модул'
        tokens = lex(code)
        parser = Parser(tokens)
        
        # Import с identifier не се поддържа, очакваме грешка
        with self.assertRaises(SyntaxError):
            ast = parser.parse()


class TestLetStatement(unittest.TestCase):
    """Тестове за let statement"""
    
    def test_let_simple_assignment(self):
        """Тест: Просто let присвояване"""
        code = 'нека х = 5'
        tokens = lex(code)
        parser = Parser(tokens)
        ast = parser.parse()
        
        self.assertEqual(len(ast.statements), 1)
        self.assertIsInstance(ast.statements[0], Let)
        self.assertEqual(ast.statements[0].name, "х")
        self.assertEqual(ast.statements[0].value.value, 5.0)
    
    def test_let_string_assignment(self):
        """Тест: Let присвояване със string"""
        code = 'нека име = "Иван"'
        tokens = lex(code)
        parser = Parser(tokens)
        ast = parser.parse()
        
        self.assertEqual(len(ast.statements), 1)
        self.assertIsInstance(ast.statements[0], Let)
        self.assertEqual(ast.statements[0].name, "име")
        self.assertEqual(ast.statements[0].value.value, "Иван")
    
    def test_let_expression_assignment(self):
        """Тест: Let присвояване с израз"""
        code = 'нека сума = 5 + 3'
        tokens = lex(code)
        parser = Parser(tokens)
        ast = parser.parse()
        
        self.assertEqual(len(ast.statements), 1)
        self.assertIsInstance(ast.statements[0], Let)
        self.assertEqual(ast.statements[0].name, "сума")


class TestForStatement(unittest.TestCase):
    """Тестове за for statement"""
    
    def test_for_loop_basic(self):
        """Тест: Основен for цикъл (с променлива като итеруем)"""
        code = 'за х в моя_списък печат(х) край'
        tokens = lex(code)
        parser = Parser(tokens)
        ast = parser.parse()
        
        self.assertEqual(len(ast.statements), 1)
        self.assertIsInstance(ast.statements[0], For)
        self.assertEqual(ast.statements[0].variable, "х")
        self.assertGreater(len(ast.statements[0].body), 0)
    
    def test_for_loop_with_multiple_statements(self):
        """Тест: For цикъл с множество statements"""
        code = 'за елемент в моя_списък нека удвоен = елемент * 2 печат(удвоен) край'
        tokens = lex(code)
        parser = Parser(tokens)
        ast = parser.parse()
        
        self.assertEqual(len(ast.statements), 1)
        self.assertIsInstance(ast.statements[0], For)
        self.assertGreater(len(ast.statements[0].body), 1)


class TestBulgarianSyntax(unittest.TestCase):
    """Тестове за български синтаксис"""
    
    def test_if_statement_bulgarian(self):
        """Тест: If statement на български"""
        code = '''ако х > 5
    печат("голямо")
иначе
    печат("малко")
край'''
        tokens = lex(code)
        parser = Parser(tokens)
        ast = parser.parse()
        
        self.assertEqual(len(ast.statements), 1)
        self.assertIsInstance(ast.statements[0], If)
    
    def test_while_statement_bulgarian(self):
        """Тест: While statement на български"""
        code = '''докато х < 10
    печат(х)
    нека х = х + 1
край'''
        tokens = lex(code)
        parser = Parser(tokens)
        ast = parser.parse()
        
        self.assertEqual(len(ast.statements), 1)
        self.assertIsInstance(ast.statements[0], While)
    
    def test_function_bulgarian(self):
        """Тест: Function на български"""
        code = '''функция събирай(а, б)
    нека резултат = а + б
    връщай резултат
край'''
        tokens = lex(code)
        parser = Parser(tokens)
        ast = parser.parse()
        
        self.assertEqual(len(ast.statements), 1)
        self.assertIsInstance(ast.statements[0], Function)
        self.assertEqual(ast.statements[0].name, "събирай")
        self.assertEqual(len(ast.statements[0].params), 2)
    
    def test_print_statement_bulgarian(self):
        """Тест: Print statement на български"""
        code = 'печат("Здравей, ЖАР!")'
        tokens = lex(code)
        parser = Parser(tokens)
        ast = parser.parse()
        
        self.assertEqual(len(ast.statements), 1)
        self.assertIsInstance(ast.statements[0], Print)
        self.assertEqual(ast.statements[0].expr.value, "Здравей, ЖАР!")


class TestRustBulgarianSupport(unittest.TestCase):
    """Тестове за Rust bulgarian_support модул"""
    
    def test_rust_module_import(self):
        """Тест: Rust модулът може да се импортира"""
        try:
            import sys
            import os
            # Добавяне на пътя към Rust модула
            rust_path = os.path.join(os.path.dirname(__file__), '..', 'rust_core', 'target', 'debug')
            if os.path.exists(rust_path):
                sys.path.insert(0, rust_path)
            import zhar_core
            self.assertTrue(hasattr(zhar_core, 'create_bulgarian_keywords'))
        except ImportError:
            # Rust модулът може да не е компилиран/инсталиран
            self.skipTest("Rust модулът не е наличен (трябва да се компилира)")
    
    def test_bulgarian_keywords_rust(self):
        """Тест: Rust модулът разпознава български ключови думи"""
        try:
            import sys
            import os
            # Добавяне на пътя към Rust модула
            rust_path = os.path.join(os.path.dirname(__file__), '..', 'rust_core', 'target', 'debug')
            if os.path.exists(rust_path):
                sys.path.insert(0, rust_path)
            import zhar_core
            bg = zhar_core.create_bulgarian_keywords()
            
            # Тестваме основни ключови думи
            self.assertTrue(bg.is_keyword("ако"))
            self.assertTrue(bg.is_keyword("функция"))
            self.assertTrue(bg.is_keyword("импортирай"))
            
            # Тестваме че не-ключови думи не се разпознават
            self.assertFalse(bg.is_keyword("променлива"))
            
            # Тестваме word operators
            self.assertTrue(bg.is_word_operator("плюс"))
            self.assertTrue(bg.is_word_operator("равно_на"))
            
        except ImportError:
            self.skipTest("Rust модулът не е наличен")
    
    def test_bulgarian_keywords_count_rust(self):
        """Тест: Rust модулът има достатъчно ключови думи"""
        try:
            import sys
            import os
            # Добавяне на пътя към Rust модула
            rust_path = os.path.join(os.path.dirname(__file__), '..', 'rust_core', 'target', 'debug')
            if os.path.exists(rust_path):
                sys.path.insert(0, rust_path)
            import zhar_core
            bg = zhar_core.create_bulgarian_keywords()
            
            keywords_count = bg.get_keywords_count()
            word_ops_count = bg.get_word_operators_count()
            
            self.assertGreater(keywords_count, 30, 
                            "Трябва да има поне 30 ключови думи")
            self.assertGreater(word_ops_count, 10, 
                            "Трябва да има поне 10 словни оператора")
            
        except ImportError:
            self.skipTest("Rust модулът не е наличен")


class TestIntegration(unittest.TestCase):
    """Интеграционни тестове"""
    
    def test_complex_bulgarian_program(self):
        """Тест: Комплексна програма на български"""
        code = 'импортирай "математика" нека сума = 0 нека числа = моя_списък за число в числа нека сума = сума + число край ако сума > 10 печат("Голяма сума") иначе печат("Малка сума") край'
        
        tokens = lex(code)
        parser = Parser(tokens)
        ast = parser.parse()
        
        # Проверяваме че програмата се парсира успешно
        self.assertIsNotNone(ast)
        self.assertGreater(len(ast.statements), 0)
        
        # Проверяваме че има import statement
        imports = [s for s in ast.statements if isinstance(s, Import)]
        self.assertGreater(len(imports), 0)
        
        # Проверяваме че има let statements
        lets = [s for s in ast.statements if isinstance(s, Let)]
        self.assertGreater(len(lets), 0)
        
        # Проверяваме че има for statement
        fors = [s for s in ast.statements if isinstance(s, For)]
        self.assertGreater(len(fors), 0)
        
        # Проверяваме че има if statement
        ifs = [s for s in ast.statements if isinstance(s, If)]
        self.assertGreater(len(ifs), 0)


if __name__ == '__main__':
    unittest.main()

