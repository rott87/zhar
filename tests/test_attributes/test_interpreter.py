#!/usr/bin/env python3
"""
Тестове за интерпретация на достъп до атрибути в ЖАР 1.9.1
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

import unittest
from core.syntax.parser import Parser
from core.bg_interpreter import Interpreter
from core.objects import ZharObject, ZharClass, BUILTIN_CLASSES


class TestAttributeInterpreter(unittest.TestCase):
    """Тестове за интерпретация на достъп до атрибути"""
    
    def setUp(self):
        self.interpreter = Interpreter()
    
    def eval_expr(self, source):
        """Помощна функция за изпълнение на израз"""
        parser = Parser(source)
        ast = parser.parse()
        return self.interpreter.visit(ast)
    
    def test_basic_attribute_access(self):
        """Тест за основен достъп до атрибут"""
        # Създаваме обект
        obj = ZharObject("TestObject", name="test", value=42)
        self.interpreter.variables["obj"] = obj
        
        # Тестваме достъпа
        result = self.eval_expr("obj.name")
        self.assertEqual(result, "test")
        
        result = self.eval_expr("obj.value")
        self.assertEqual(result, 42)
    
    def test_nested_attribute_access(self):
        """Тест за вложен достъп до атрибути"""
        # Създаваме вложени обекти
        inner = ZharObject("Inner", x=10, y=20)
        outer = ZharObject("Outer", inner=inner)
        self.interpreter.variables["obj"] = outer
        
        # Тестваме вложения достъп
        result = self.eval_expr("obj.inner.x")
        self.assertEqual(result, 10)
        
        result = self.eval_expr("obj.inner.y")
        self.assertEqual(result, 20)
    
    def test_builtin_person_class(self):
        """Тест за вградения клас Човек"""
        # Създаваме инстанция от клас Човек
        person_class = BUILTIN_CLASSES["Човек"]
        person = person_class(име="Георги", години=30)
        self.interpreter.variables["георги"] = person
        
        # Тестваме достъпа до атрибути
        result = self.eval_expr("георги.име")
        self.assertEqual(result, "Георги")
        
        result = self.eval_expr("георги.години")
        self.assertEqual(result, 30)
    
    def test_builtin_point_class(self):
        """Тест за вградения клас Точка"""
        # Създаваме инстанция от клас Точка
        point_class = BUILTIN_CLASSES["Точка"]
        point = point_class(x=5, y=10)
        self.interpreter.variables["точка"] = point
        
        # Тестваме достъпа до атрибути
        result = self.eval_expr("точка.x")
        self.assertEqual(result, 5)
        
        result = self.eval_expr("точка.y")
        self.assertEqual(result, 10)
    
    def test_method_access(self):
        """Тест за достъп до методи"""
        # Създаваме човек
        person_class = BUILTIN_CLASSES["Човек"]
        person = person_class(име="Мария", години=25)
        self.interpreter.variables["мария"] = person
        
        # Тестваме извикването на метод (достъпа до функцията)
        method = self.eval_expr("мария.представи_се")
        self.assertTrue(callable(method))
    
    def test_attribute_error(self):
        """Тест за грешка при недефиниран атрибут"""
        # Създаваме обект
        obj = ZharObject("TestObject", name="test")
        self.interpreter.variables["obj"] = obj
        
        # Тестваме достъп до недефиниран атрибут
        with self.assertRaises(AttributeError):
            self.eval_expr("obj.nonexistent")
    
    def test_three_level_nesting(self):
        """Тест за тристепенно влагане"""
        # Създаваме тристепенно влагане
        level3 = ZharObject("Level3", value="deep")
        level2 = ZharObject("Level2", level3=level3)
        level1 = ZharObject("Level1", level2=level2)
        self.interpreter.variables["root"] = level1
        
        # Тестваме дълбокия достъп
        result = self.eval_expr("root.level2.level3.value")
        self.assertEqual(result, "deep")
    
    def test_cyrillic_attributes(self):
        """Тест за кирилски имена на атрибути"""
        obj = ZharObject("БългарскиОбект", име="Тест", стойност=100)
        self.interpreter.variables["обект"] = obj
        
        result = self.eval_expr("обект.име")
        self.assertEqual(result, "Тест")
        
        result = self.eval_expr("обект.стойност")
        self.assertEqual(result, 100)


if __name__ == '__main__':
    unittest.main()