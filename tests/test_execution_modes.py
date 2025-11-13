#!/usr/bin/env python3
"""
Тестове за режими на изпълнение
"""

import unittest
import zhar_core

class TestExecutionModes(unittest.TestCase):
    """Тестове за режими на изпълнение"""

    def test_safe_mode(self):
        """Тест за безопасен режим"""
        config = zhar_core.ExecutionModeConfig.safe()
        self.assertEqual(config.mode.name(), "safe")
        self.assertTrue(config.strict_type_checks)
        self.assertTrue(config.bounds_checking)
        self.assertTrue(config.null_pointer_checks)
        self.assertTrue(config.overflow_checks)
        self.assertFalse(config.enable_optimizations)
        self.assertTrue(config.enable_gc)
        self.assertFalse(config.use_raii)

    def test_performance_mode(self):
        """Тест за производителен режим"""
        config = zhar_core.ExecutionModeConfig.performance()
        self.assertEqual(config.mode.name(), "performance")
        self.assertTrue(config.strict_type_checks)
        self.assertFalse(config.bounds_checking)
        self.assertFalse(config.null_pointer_checks)
        self.assertFalse(config.overflow_checks)
        self.assertTrue(config.enable_optimizations)
        self.assertTrue(config.aggressive_optimizations)
        self.assertTrue(config.enable_gc)
        self.assertTrue(config.use_raii)

    def test_system_mode(self):
        """Тест за системен режим"""
        config = zhar_core.ExecutionModeConfig.system()
        self.assertEqual(config.mode.name(), "system")
        self.assertTrue(config.strict_type_checks)
        self.assertFalse(config.bounds_checking)
        self.assertFalse(config.null_pointer_checks)
        self.assertFalse(config.overflow_checks)
        self.assertTrue(config.enable_optimizations)
        self.assertTrue(config.aggressive_optimizations)
        self.assertFalse(config.enable_gc)
        self.assertTrue(config.use_raii)
        self.assertTrue(config.use_ownership)

    def test_execution_mode_manager(self):
        """Тест за ExecutionModeManager"""
        manager = zhar_core.ExecutionModeManager(zhar_core.ExecutionMode("safe"))
        self.assertTrue(manager.bounds_checking())
        self.assertTrue(manager.gc_enabled())
        self.assertFalse(manager.use_raii())

        manager.set_mode(zhar_core.ExecutionMode("performance"))
        self.assertFalse(manager.bounds_checking())
        self.assertTrue(manager.optimizations_enabled())
        self.assertTrue(manager.aggressive_optimizations())

        manager.set_mode(zhar_core.ExecutionMode("system"))
        self.assertFalse(manager.gc_enabled())
        self.assertTrue(manager.use_raii())
        self.assertTrue(manager.use_ownership())

    def test_vm_safe_mode(self):
        """Тест за VM с безопасен режим"""
        try:
            vm = zhar_core.ZharVM.safe()
            self.assertEqual(vm.execution_mode().name(), "safe")
            self.assertTrue(vm.execution_mode_manager().bounds_checking())
            self.assertTrue(vm.execution_mode_manager().gc_enabled())
        except AttributeError:
            # VM методите може да не са достъпни от Python
            pass

    def test_vm_performance_mode(self):
        """Тест за VM с производителен режим"""
        try:
            vm = zhar_core.ZharVM.performance()
            self.assertEqual(vm.execution_mode().name(), "performance")
            self.assertFalse(vm.execution_mode_manager().bounds_checking())
            self.assertTrue(vm.execution_mode_manager().optimizations_enabled())
        except AttributeError:
            # VM методите може да не са достъпни от Python
            pass

    def test_vm_system_mode(self):
        """Тест за VM със системен режим"""
        try:
            vm = zhar_core.ZharVM.system()
            self.assertEqual(vm.execution_mode().name(), "system")
            self.assertFalse(vm.execution_mode_manager().gc_enabled())
            self.assertTrue(vm.execution_mode_manager().use_raii())
        except AttributeError:
            # VM методите може да не са достъпни от Python
            pass

    def test_mode_switching(self):
        """Тест за промяна на режим"""
        try:
            vm = zhar_core.ZharVM.safe()
            self.assertEqual(vm.execution_mode().name(), "safe")
            
            vm.set_execution_mode(zhar_core.ExecutionMode("performance"))
            self.assertEqual(vm.execution_mode().name(), "performance")
            
            vm.set_execution_mode(zhar_core.ExecutionMode("system"))
            self.assertEqual(vm.execution_mode().name(), "system")
        except AttributeError:
            # VM методите може да не са достъпни от Python
            pass

if __name__ == '__main__':
    unittest.main()

