#!/usr/bin/env python3
"""
Тестове за парсиране на достъп до атрибути в ЖАР 1.9.1
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

import unittest
from core.syntax.parser import Parser
from core.syntax.ast import AttributeAccess, Name


class TestAttributeParsing(unittest.TestCase):
    """Тестове за парсиране на достъп до атрибути"""
    
    def setUp(self):
        self.parser = Parser
    
    def parse_expr(self, source):
        """Помощна функция за парсиране на израз"""
        parser = self.parser(source)
        ast = parser.parse()
        self.assertEqual(len(ast.body), 1)
        return ast.body[0].expr
    
    def test_simple_attribute_access(self):
        """Тест за прост достъп до атрибут"""
        expr = self.parse_expr("obj.attr")
        
        self.assertIsInstance(expr, AttributeAccess)
        self.assertIsInstance(expr.obj, Name)
        self.assertEqual(expr.obj.id, "obj")
        self.assertEqual(expr.attr, "attr")
    
    def test_chained_attribute_access(self):
        """Тест за верижен достъп до атрибути"""
        expr = self.parse_expr("person.address.city")
        
        # Трябва да е AttributeAccess
        self.assertIsInstance(expr, AttributeAccess)
        self.assertEqual(expr.attr, "city")
        
        # Обектът трябва също да е AttributeAccess
        self.assertIsInstance(expr.obj, AttributeAccess)
        self.assertEqual(expr.obj.attr, "address")
        
        # Най-вътрешният обект трябва да е Name
        self.assertIsInstance(expr.obj.obj, Name)
        self.assertEqual(expr.obj.obj.id, "person")
    
    def test_bulgarian_attribute_names(self):
        """Тест за български имена на атрибути"""
        expr = self.parse_expr("човек.име")
        
        self.assertIsInstance(expr, AttributeAccess)
        self.assertIsInstance(expr.obj, Name)
        self.assertEqual(expr.obj.id, "човек")
        self.assertEqual(expr.attr, "име")
    
    def test_long_chain(self):
        """Тест за дълга верига от атрибути"""
        expr = self.parse_expr("a.b.c.d.e")
        
        # Проверяваме структурата отвътре навън
        current = expr
        expected_attrs = ["e", "d", "c", "b"]
        
        for attr in expected_attrs:
            self.assertIsInstance(current, AttributeAccess)
            self.assertEqual(current.attr, attr)
            current = current.obj
        
        # Най-вътрешният трябва да е Name с id="a"
        self.assertIsInstance(current, Name)
        self.assertEqual(current.id, "a")
    
    def test_attribute_with_numbers(self):
        """Тест за атрибути с числа в имената"""
        expr = self.parse_expr("obj.attr1")
        
        self.assertIsInstance(expr, AttributeAccess)
        self.assertEqual(expr.attr, "attr1")
    
    def test_mixed_cyrillic_latin(self):
        """Тест за смесени кирилски и латински имена"""
        expr = self.parse_expr("обект.name")
        
        self.assertIsInstance(expr, AttributeAccess)
        self.assertIsInstance(expr.obj, Name)
        self.assertEqual(expr.obj.id, "обект")
        self.assertEqual(expr.attr, "name")


if __name__ == '__main__':
    unittest.main()