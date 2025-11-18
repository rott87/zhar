"""
Тестове за новата типова система
==================================

Тестове за TypeSystem, EnhancedTypeChecker и type_integration модулите.
"""

import unittest
from core.type_system import TypeSystem, get_type_system, reset_type_system
from core.type_unification import GenericType
from core.enhanced_type_checker import EnhancedTypeChecker
from core.type_integration import (
    ast_type_to_system_type,
    system_type_to_ast_annotation,
    register_record_from_ast,
    resolve_type_alias,
    validate_type_compatibility
)
from core.syntax.ast import TypeAnnotation


class TestTypeSystem(unittest.TestCase):
    """Тестове за TypeSystem."""
    
    def setUp(self):
        """Подготовка за всеки тест."""
        reset_type_system()
        self.ts = get_type_system()
    
    def test_primitive_types(self):
        """Тест за основните типове."""
        # Проверка за съществуващи типове
        self.assertIsNotNone(self.ts.get_type("число"))
        self.assertIsNotNone(self.ts.get_type("цяло"))
        self.assertIsNotNone(self.ts.get_type("реално"))
        self.assertIsNotNone(self.ts.get_type("низ"))
        self.assertIsNotNone(self.ts.get_type("булев"))
    
    def test_collection_types(self):
        """Тест за типовете колекции."""
        # Проверка за списък
        list_type = self.ts.get_type("списък")
        self.assertIsNotNone(list_type)
        self.assertEqual(list_type.generic_params, ["T"])
        
        # Проверка за речник
        dict_type = self.ts.get_type("речник")
        self.assertIsNotNone(dict_type)
        self.assertEqual(dict_type.generic_params, ["K", "V"])
    
    def test_define_record(self):
        """Тест за дефиниране на записи."""
        success = self.ts.define_record("Точка", {
            "x": "реално",
            "y": "реално"
        })
        self.assertTrue(success)
        
        # Проверка за регистрация
        point_type = self.ts.get_type("Точка")
        self.assertIsNotNone(point_type)
        self.assertEqual(point_type.category.value, "record")
        self.assertEqual(point_type.fields["x"], "реално")
        self.assertEqual(point_type.fields["y"], "реално")
    
    def test_define_alias(self):
        """Тест за дефиниране на alias-и."""
        success = self.ts.define_alias("ID", "цяло")
        self.assertTrue(success)
        
        # Проверка за разрешаване
        resolved = self.ts.resolve_alias("ID")
        self.assertEqual(resolved, "цяло")
    
    def test_nested_alias(self):
        """Тест за вложени alias-и."""
        self.ts.define_alias("ID", "цяло")
        self.ts.define_alias("ПотребителскиID", "ID")
        
        # Рекурсивно разрешаване
        resolved = self.ts.resolve_alias("ПотребителскиID")
        self.assertEqual(resolved, "цяло")
    
    def test_is_subtype(self):
        """Тест за проверка на подтипове."""
        # цяло < реално < число
        self.assertTrue(self.ts.is_subtype("цяло", "реално"))
        self.assertTrue(self.ts.is_subtype("реално", "число"))
        self.assertTrue(self.ts.is_subtype("цяло", "число"))
        
        # Не са подтипове
        self.assertFalse(self.ts.is_subtype("низ", "число"))
        self.assertFalse(self.ts.is_subtype("реално", "цяло"))
    
    def test_can_assign(self):
        """Тест за проверка на присвояване."""
        # Може да се присвои цяло към реално
        self.assertTrue(self.ts.can_assign("реално", "цяло"))
        
        # Не може да се присвои реално към цяло
        self.assertFalse(self.ts.can_assign("цяло", "реално"))
        
        # Еднакви типове
        self.assertTrue(self.ts.can_assign("низ", "низ"))
    
    def test_instantiate_generic(self):
        """Тест за инстанциране на generic типове."""
        list_type = GenericType("списък", ["T"])
        instantiated = self.ts.instantiate_generic(list_type, ["цяло"])
        
        self.assertIsNotNone(instantiated)
        self.assertIsInstance(instantiated, GenericType)
        self.assertEqual(instantiated.base, "списък")
        self.assertEqual(instantiated.params, ["цяло"])


class TestEnhancedTypeChecker(unittest.TestCase):
    """Тестове за EnhancedTypeChecker."""
    
    def setUp(self):
        """Подготовка за всеки тест."""
        reset_type_system()
        self.ts = get_type_system()
        self.checker = EnhancedTypeChecker(self.ts, strict=True)
    
    def test_checker_initialization(self):
        """Тест за инициализация на проверявача."""
        self.assertIsNotNone(self.checker.type_system)
        self.assertTrue(self.checker.strict)
        self.assertEqual(len(self.checker.errors), 0)


class TestTypeIntegration(unittest.TestCase):
    """Тестове за type_integration модула."""
    
    def setUp(self):
        """Подготовка за всеки тест."""
        reset_type_system()
        self.ts = get_type_system()
    
    def test_ast_type_to_system_type(self):
        """Тест за конверсия от AST към системен тип."""
        # Базов тип
        ast_ann = TypeAnnotation(0, 0, "цяло")
        system_type = ast_type_to_system_type(ast_ann)
        self.assertEqual(system_type, "цяло")
        
        # Generic тип (списък)
        list_ast = TypeAnnotation(0, 0, "списък", generic_args=[
            TypeAnnotation(0, 0, "цяло")
        ])
        list_type = ast_type_to_system_type(list_ast)
        self.assertIsInstance(list_type, GenericType)
        self.assertEqual(list_type.base, "списък")
        self.assertEqual(list_type.params, ["цяло"])
    
    def test_system_type_to_ast_annotation(self):
        """Тест за конверсия от системен тип към AST."""
        # Базов тип
        ast_ann = system_type_to_ast_annotation("цяло", 1, 2)
        self.assertEqual(ast_ann.type_name, "цяло")
        self.assertEqual(ast_ann.line, 1)
        self.assertEqual(ast_ann.col, 2)
        
        # Generic тип
        list_type = GenericType("списък", ["цяло"])
        ast_ann = system_type_to_ast_annotation(list_type, 1, 2)
        self.assertEqual(ast_ann.type_name, "списък")
        self.assertIsNotNone(ast_ann.generic_args)
        self.assertEqual(len(ast_ann.generic_args), 1)
    
    def test_register_record_from_ast(self):
        """Тест за регистрация на запис от AST."""
        fields = {
            "x": TypeAnnotation(0, 0, "реално"),
            "y": TypeAnnotation(0, 0, "реално")
        }
        success = register_record_from_ast(self.ts, "Точка", fields)
        self.assertTrue(success)
        
        # Проверка за регистрация
        point_type = self.ts.get_type("Точка")
        self.assertIsNotNone(point_type)
        self.assertEqual(point_type.fields["x"], "реално")
    
    def test_resolve_type_alias(self):
        """Тест за разрешаване на alias."""
        self.ts.define_alias("ID", "цяло")
        
        resolved = resolve_type_alias(self.ts, "ID")
        self.assertEqual(resolved, "цяло")
    
    def test_validate_type_compatibility(self):
        """Тест за валидация на съвместимост."""
        # Съвместими типове
        is_valid, error = validate_type_compatibility(self.ts, "реално", "цяло")
        self.assertTrue(is_valid)
        self.assertIsNone(error)
        
        # Несъвместими типове
        is_valid, error = validate_type_compatibility(self.ts, "цяло", "реално")
        self.assertFalse(is_valid)
        self.assertIsNotNone(error)


if __name__ == "__main__":
    unittest.main()

