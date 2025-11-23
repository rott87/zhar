#!/usr/bin/env python3
"""
Опростени тестове за гранични случаи в ЖАР 1.9
"""
import os
import sys
import unittest

# Добавяме пътя към core модула
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from core.bg_interpreter import Interpreter
from core.syntax.parser import parse


class TestZhar19EdgeCases(unittest.TestCase):
    """Тестове за гранични случаи в ЖАР 1.9"""

    def run_zhar_code(self, code):
        """Помощна функция за изпълнение на ЖАР код"""
        import contextlib
        from io import StringIO

        # Пренасочваме изхода
        captured_output = StringIO()
        try:
            with contextlib.redirect_stdout(captured_output):
                ast = parse(code)
                interpreter = Interpreter()
                interpreter.interpret(ast)
            return captured_output.getvalue()
        except Exception as e:
            return f"ГРЕШКА: {e}"

    def test_basic_math(self):
        """Основен математически тест"""
        code = """
        нека а = 5 + 3
        нека б = 10 - 2
        нека произведение = а * б
        Печат("Произведение:", произведение)

        ако произведение == 64 {
            Печат("Основен математически тест: УСПЕХ")
        } иначе {
            Печат("ГРЕШКА в основен математически тест")
        }
        """

        result = self.run_zhar_code(code)
        self.assertIn("УСПЕХ", result)

    def test_large_numbers(self):
        """Тест с големи числа"""
        code = """
        нека голямо = 999999
        нека много_голямо = голямо * голямо

        Печат("Голямо число:", много_голямо)

        # 999999 * 999999 = 999998000001, което е > 999999999999
        ако много_голямо >= 999998000000 {
            Печат("Тест големи числа: УСПЕХ")
        } иначе {
            Печат("ГРЕШКА в тест големи числа")
        }
        """

        result = self.run_zhar_code(code)
        self.assertIn("УСПЕХ", result)

    def test_string_operations(self):
        """Тест за операции с низове"""
        code = """
        нека име = "ЖАР"
        нека версия = "1.9"
        нека пълно = име + " " + версия

        Печат("Пълно име:", пълно)

        ако пълно == "ЖАР 1.9" {
            Печат("Тест операции с низове: УСПЕХ")
        } иначе {
            Печат("ГРЕШКА в тест операции с низове")
        }
        """

        result = self.run_zhar_code(code)
        self.assertIn("УСПЕХ", result)

    def test_conditional_logic(self):
        """Тест за условна логика"""
        code = """
        нека х = 10
        нека резултат = ""

        ако х > 5 {
            резултат = "голямо"
        } иначе {
            резултат = "малко"
        }

        Печат("Резултат:", резултат)

        ако резултат == "голямо" {
            Печат("Тест условна логика: УСПЕХ")
        } иначе {
            Печат("ГРЕШКА в тест условна логика")
        }
        """

        result = self.run_zhar_code(code)
        self.assertIn("УСПЕХ", result)

    def test_loops(self):
        """Тест за цикли"""
        code = """
        нека сума = 0
        нека i = 1

        докато i <= 5 {
            сума = сума + i
            i = i + 1
        }

        Печат("Сума:", сума)

        ако сума == 15 {
            Печат("Тест цикли: УСПЕХ")
        } иначе {
            Печат("ГРЕШКА в тест цикли")
        }
        """

        result = self.run_zhar_code(code)
        self.assertIn("УСПЕХ", result)


if __name__ == "__main__":
    unittest.main()
