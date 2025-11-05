#!/usr/bin/env python3
"""
Опростени тестове за алгебра модула в ЖАР 1.9
"""
import os
import sys
import unittest

# Добавяме пътя към core модула
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


class TestAlgebraModule(unittest.TestCase):
    """Тестове за алгебра модула"""

    def test_algebra_module_exists(self):
        """Проверяваме че алгебра модулът съществува"""
        algebra_path = os.path.join(
            os.path.dirname(__file__), "..", "std", "алгебра.zhar"
        )
        self.assertTrue(os.path.exists(algebra_path), "Алгебра модулът не съществува")

    def test_algebra_module_content(self):
        """Проверяваме съдържанието на алгебра модула"""
        algebra_path = os.path.join(
            os.path.dirname(__file__), "..", "std", "алгебра.zhar"
        )

        with open(algebra_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Проверяваме ключови функции
        required_functions = [
            "НовПолином",
            "СъбериПолиноми",
            "УмножиПолиноми",
            "СтепенПолином",
            "НОД",
            "НОК",
            "РазширенНОД",
        ]

        for func in required_functions:
            self.assertIn(
                func, content, f"Функцията {func} не е намерена в алгебра модула"
            )

    def test_polynomial_functions_exist(self):
        """Тестваме че полиномните функции съществуват"""
        algebra_path = os.path.join(
            os.path.dirname(__file__), "..", "std", "алгебра.zhar"
        )

        with open(algebra_path, "r", encoding="utf-8") as f:
            content = f.read()

        polynomial_functions = [
            "НовПолином",
            "СъбериПолиноми",
            "ИзвадиПолиноми",
            "УмножиПолиноми",
        ]

        for func in polynomial_functions:
            self.assertIn(
                f"функция {func}", content, f"Полиномна функция {func} липсва"
            )

    def test_gcd_functions_exist(self):
        """Тестваме че НОД функциите съществуват"""
        algebra_path = os.path.join(
            os.path.dirname(__file__), "..", "std", "алгебра.zhar"
        )

        with open(algebra_path, "r", encoding="utf-8") as f:
            content = f.read()

        gcd_functions = ["НОД", "НОК", "РазширенНОД"]

        for func in gcd_functions:
            self.assertIn(f"функция {func}", content, f"НОД функция {func} липсва")

    def test_modular_functions_exist(self):
        """Тестваме че модулните функции съществуват"""
        algebra_path = os.path.join(
            os.path.dirname(__file__), "..", "std", "алгебра.zhar"
        )

        with open(algebra_path, "r", encoding="utf-8") as f:
            content = f.read()

        modular_functions = ["МодулнаСтепен", "МодулнаОбратна"]

        for func in modular_functions:
            self.assertIn(f"функция {func}", content, f"Модулна функция {func} липсва")


if __name__ == "__main__":
    unittest.main()
