#!/usr/bin/env python3
"""
Тестове за обектната система в ЖАР 1.9.1
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

import unittest
from core.objects import ZharObject, ZharClass, BUILTIN_CLASSES


class TestObjectSystem(unittest.TestCase):
    """Тестове за обектната система"""
    
    def test_zhar_object_creation(self):
        """Тест за създаване на ZharObject"""
        obj = ZharObject("TestClass", name="test", value=42)
        
        self.assertEqual(obj.class_name, "TestClass")
        self.assertEqual(obj.get_attr("name"), "test")
        self.assertEqual(obj.get_attr("value"), 42)
    
    def test_zhar_object_set_attr(self):
        """Тест за задаване на атрибути"""
        obj = ZharObject("TestClass")
        
        obj.set_attr("name", "new_name")
        obj.set_attr("value", 100)
        
        self.assertEqual(obj.get_attr("name"), "new_name")
        self.assertEqual(obj.get_attr("value"), 100)
    
    def test_zhar_object_has_attr(self):
        """Тест за проверка на съществуване на атрибут"""
        obj = ZharObject("TestClass", existing="value")
        
        self.assertTrue(obj.has_attr("existing"))
        self.assertFalse(obj.has_attr("nonexistent"))
    
    def test_zhar_object_methods(self):
        """Тест за методи на обекти"""
        obj = ZharObject("TestClass", name="test")
        
        def test_method(instance):
            return f"Method called on {instance.get_attr('name')}"
        
        obj.add_method("test_method", test_method)
        
        self.assertTrue(obj.has_attr("test_method"))
        method = obj.get_attr("test_method")
        self.assertTrue(callable(method))
    
    def test_zhar_class_creation(self):
        """Тест за създаване на ZharClass"""
        cls = ZharClass("TestClass")
        
        self.assertEqual(cls.name, "TestClass")
        self.assertIsNotNone(cls.constructor)
    
    def test_zhar_class_instance_creation(self):
        """Тест за създаване на инстанции от клас"""
        cls = ZharClass("TestClass")
        
        instance = cls.create_instance(name="test", value=42)
        
        self.assertIsInstance(instance, ZharObject)
        self.assertEqual(instance.class_name, "TestClass")
        self.assertEqual(instance.get_attr("name"), "test")
        self.assertEqual(instance.get_attr("value"), 42)
    
    def test_zhar_class_methods(self):
        """Тест за методи на класове"""
        cls = ZharClass("TestClass")
        
        def greet(instance):
            return f"Hello from {instance.get_attr('name')}"
        
        cls.add_method("greet", greet)
        
        instance = cls.create_instance(name="Test")
        
        self.assertTrue(instance.has_attr("greet"))
        greeting = instance.get_attr("greet")()
        self.assertEqual(greeting, "Hello from Test")
    
    def test_builtin_person_class(self):
        """Тест за вградения клас Човек"""
        person_class = BUILTIN_CLASSES["Човек"]
        
        self.assertEqual(person_class.name, "Човек")
        
        # Създаваме инстанция
        person = person_class(име="Петър", години=30)
        
        self.assertEqual(person.get_attr("име"), "Петър")
        self.assertEqual(person.get_attr("години"), 30)
        
        # Тестваме методи
        greeting = person.get_attr("представи_се")()
        self.assertIn("Петър", greeting)
        self.assertIn("30", greeting)
        
        # Тестваме стареене
        new_age = person.get_attr("стани_по_стар")(5)
        self.assertEqual(new_age, 35)
        self.assertEqual(person.get_attr("години"), 35)
    
    def test_builtin_point_class(self):
        """Тест за вградения клас Точка"""
        point_class = BUILTIN_CLASSES["Точка"]
        
        self.assertEqual(point_class.name, "Точка")
        
        # Създаваме точки
        point1 = point_class(x=0, y=0)
        point2 = point_class(x=3, y=4)
        
        self.assertEqual(point1.get_attr("x"), 0)
        self.assertEqual(point1.get_attr("y"), 0)
        
        # Тестваме разстоянието
        distance = point1.get_attr("разстояние_до")(point2)
        self.assertEqual(distance, 5.0)  # 3-4-5 триъгълник
        
        # Тестваме преместването
        new_pos = point1.get_attr("премести")(dx=1, dy=1)
        self.assertEqual(new_pos, (1, 1))
        self.assertEqual(point1.get_attr("x"), 1)
        self.assertEqual(point1.get_attr("y"), 1)
    
    def test_attribute_error_handling(self):
        """Тест за обработка на грешки с атрибути"""
        obj = ZharObject("TestClass", name="test")
        
        # Тестваме грешка при достъп до недефиниран атрибут
        with self.assertRaises(AttributeError) as cm:
            obj.get_attr("nonexistent")
        
        self.assertIn("TestClass", str(cm.exception))
        self.assertIn("nonexistent", str(cm.exception))
    
    def test_object_str_representation(self):
        """Тест за текстово представяне на обекти"""
        obj = ZharObject("TestClass", name="test", value=42)
        
        str_repr = str(obj)
        
        self.assertIn("TestClass", str_repr)
        self.assertIn("name=test", str_repr)
        self.assertIn("value=42", str_repr)


if __name__ == '__main__':
    unittest.main()