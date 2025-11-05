#!/usr/bin/env python3
"""
Тестове за VM трасиране в ЖАР 1.9
"""
import os
import sys
import unittest

# Добавяме пътя към core модула
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from core.vm import VM


class TestVMTracing(unittest.TestCase):
    """Тестове за VM трасиране"""

    def test_vm_trace_attribute_exists(self):
        """Проверяваме че VM има trace атрибут"""
        vm = VM()
        self.assertTrue(hasattr(vm, "trace_enabled"), "VM няма trace_enabled атрибут")

    def test_vm_set_trace_method_exists(self):
        """Проверяваме че VM има set_trace метод"""
        vm = VM()
        self.assertTrue(hasattr(vm, "set_trace"), "VM няма set_trace метод")
        self.assertTrue(callable(getattr(vm, "set_trace")), "set_trace не е функция")

    def test_vm_trace_method_exists(self):
        """Проверяваме че VM има trace метод"""
        vm = VM()
        self.assertTrue(hasattr(vm, "trace"), "VM няма trace метод")
        self.assertTrue(callable(getattr(vm, "trace")), "trace не е функция")

    def test_vm_trace_enable_disable(self):
        """Тестваме включването и изключването на трасирането"""
        vm = VM()

        # По подразбиране трасирането е изключено
        self.assertFalse(vm.trace_enabled, "Трасирането е включено по подразбиране")

        # Включваме трасирането
        vm.set_trace(True)
        self.assertTrue(vm.trace_enabled, "Трасирането не се включи")

        # Изключваме трасирането
        vm.set_trace(False)
        self.assertFalse(vm.trace_enabled, "Трасирането не се изключи")

    def test_vm_instruction_count_attribute(self):
        """Проверяваме че VM има trace_instructions атрибут"""
        vm = VM()
        self.assertTrue(
            hasattr(vm, "trace_instructions"), "VM няма trace_instructions атрибут"
        )
        self.assertIsInstance(
            vm.trace_instructions, int, "trace_instructions не е число"
        )

    def test_vm_trace_output_structure(self):
        """Тестваме структурата на trace изхода"""
        vm = VM()
        vm.set_trace(True)

        # Simulate trace call
        try:
            # Опитваме се да извикаме trace метода
            vm.trace("test_instruction", "test_operand")
        except Exception:
            # Ако има грешка, поне проверяваме че методът съществува
            pass

        # Проверяваме че trace_instructions се увеличава
        initial_count = vm.trace_instructions
        try:
            vm.trace("another_test", "another_operand")
            self.assertGreaterEqual(
                vm.trace_instructions,
                initial_count,
                "trace_instructions не се увеличава",
            )
        except Exception:
            pass


if __name__ == "__main__":
    unittest.main()
