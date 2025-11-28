#!/usr/bin/env python3
"""
Тестове за демо програмите в ЖАР 1.9
"""
import os
import sys
import unittest

# Добавяме пътя към core модула
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


class TestDemoPrograms(unittest.TestCase):
    """Тестове за демонстрационните програми"""

    def setUp(self):
        self.demo_dir = os.path.join(
            os.path.dirname(__file__), "..", "examples", "1_9_algebra_mathematics"
        )

    def test_all_demo_programs_exist(self):
        """Проверяваме че всички 10 демо програми съществуват"""
        expected_programs = [
            "01_polynomial_operations.zhar",
            "02_gcd_lcm_operations.zhar",
            "03_modular_arithmetic.zhar",
            "04_matrix_operations.zhar",
            "05_linear_systems.zhar",
            "06_determinants_analysis.zhar",
            "07_gaussian_elimination.zhar",
            "08_polynomial_interpolation.zhar",
            "09_numerical_roots.zhar",
            "10_network_analysis.zhar",
        ]

        for program in expected_programs:
            program_path = os.path.join(self.demo_dir, program)
            self.assertTrue(
                os.path.exists(program_path), f"Демо програма {program} липсва"
            )

    def test_demo_programs_are_not_empty(self):
        """Проверяваме че демо програмите не са празни"""
        for i in range(1, 11):
            filename = f"{i:02d}_*.zhar"
            import glob

            matches = glob.glob(os.path.join(self.demo_dir, filename))
            self.assertGreater(
                len(matches), 0, f"Не е намерена програма с номер {i:02d}"
            )

            # Проверяваме първия намерен файл
            with open(matches[0], "r", encoding="utf-8") as f:
                content = f.read().strip()
                self.assertGreater(
                    len(content), 10, f"Програма {matches[0]} е твърде къса"
                )

    def test_polynomial_demo_content(self):
        """Тестваме съдържанието на полиномната демо програма"""
        poly_file = os.path.join(self.demo_dir, "01_polynomial_operations.zhar")

        with open(poly_file, "r", encoding="utf-8") as f:
            content = f.read()

        # Проверяваме ключови елементи
        key_elements = ["импортирай", "алгебра", "полином", "НовПолином"]

        found_elements = []
        for element in key_elements:
            if element.lower() in content.lower():
                found_elements.append(element)

        self.assertGreater(
            len(found_elements),
            2,
            f"Твърде малко ключови елементи в полиномната програма: {found_elements}",
        )

    def test_matrix_demo_content(self):
        """Тестваме съдържанието на матричната демо програма"""
        matrix_file = os.path.join(self.demo_dir, "04_matrix_operations.zhar")

        with open(matrix_file, "r", encoding="utf-8") as f:
            content = f.read()

        # Проверяваме ключови елементи
        key_elements = ["импортирай", "математика", "матрица", "НоваМатрица"]

        found_elements = []
        for element in key_elements:
            if element.lower() in content.lower():
                found_elements.append(element)

        self.assertGreater(
            len(found_elements),
            2,
            f"Твърде малко ключови елементи в матричната програма: {found_elements}",
        )

    def test_demo_session_exists(self):
        """Проверяваме че демо сесията съществува"""
        demo_session_path = os.path.join(
            os.path.dirname(__file__),
            "..",
            "examples",
            "1_9_demos",
            "demo_session_1_9.zhar",
        )
        self.assertTrue(os.path.exists(demo_session_path), "Демо сесията липсва")

        # Проверяваме че не е празна
        with open(demo_session_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
            self.assertGreater(len(content), 100, "Демо сесията е твърде къса")


if __name__ == "__main__":
    unittest.main()
