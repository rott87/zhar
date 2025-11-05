#!/usr/bin/env python3
"""
Опростени тестове за математика модула в ЖАР 1.9
"""
import os
import sys
import unittest

# Добавяме пътя към core модула
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


class TestMathematicsModule(unittest.TestCase):
    """Тестове за математика модула"""

    def test_mathematics_module_exists(self):
        """Проверяваме че математика модулът съществува"""
        math_path = os.path.join(
            os.path.dirname(__file__), "..", "std", "математика.zhar"
        )
        self.assertTrue(os.path.exists(math_path), "Математика модулът не съществува")

    def test_mathematics_module_content(self):
        """Проверяваме съдържанието на математика модула"""
        math_path = os.path.join(
            os.path.dirname(__file__), "..", "std", "математика.zhar"
        )

        with open(math_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Проверяваме ключови функции
        required_functions = [
            "НоваМатрица",
            "УмножиМатрици",
            "Детерминанта",
            "ГаусовЕлиминация",
            "РешиСистема",
            "ОбратнаМатрица",
        ]

        for func in required_functions:
            self.assertIn(
                func, content, f"Функцията {func} не е намерена в математика модула"
            )

    def test_matrix_functions_exist(self):
        """Тестваме че матричните функции съществуват"""
        math_path = os.path.join(
            os.path.dirname(__file__), "..", "std", "математика.zhar"
        )

        with open(math_path, "r", encoding="utf-8") as f:
            content = f.read()

        matrix_functions = ["НоваМатрица", "УмножиМатрици"]

        for func in matrix_functions:
            self.assertIn(func, content, f"Матрична функция {func} липсва")

    def test_linear_algebra_functions_exist(self):
        """Тестваме че функциите за линейна алгебра съществуват"""
        math_path = os.path.join(
            os.path.dirname(__file__), "..", "std", "математика.zhar"
        )

        with open(math_path, "r", encoding="utf-8") as f:
            content = f.read()

        linear_functions = ["Детерминанта", "РешиСистема", "ОбратнаМатрица"]

        for func in linear_functions:
            self.assertIn(func, content, f"Линейна функция {func} липсва")

    def test_utility_functions_exist(self):
        """Тестваме че помощните функции съществуват"""
        math_path = os.path.join(
            os.path.dirname(__file__), "..", "std", "математика.zhar"
        )

        with open(math_path, "r", encoding="utf-8") as f:
            content = f.read()

        utility_functions = ["ТранспониранаМатрица"]

        for func in utility_functions:
            self.assertIn(func, content, f"Помощна функция {func} липсва")

    def test_basic_math_functions_exist(self):
        """Тестваме че основните математически функции съществуват"""
        math_path = os.path.join(
            os.path.dirname(__file__), "..", "std", "математика.zhar"
        )

        with open(math_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Проверяваме че съществуват основните математически операции
        basic_functions = ["Факториел", "Фибоначи", "НОД", "НОК"]

        found_functions = []
        for func in basic_functions:
            if func in content:
                found_functions.append(func)

        # Поне няколко основни функции трябва да съществуват
        self.assertGreater(
            len(found_functions), 2, f"Твърде малко основни функции: {found_functions}"
        )


if __name__ == "__main__":
    unittest.main()
