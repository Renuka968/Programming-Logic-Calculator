"""Tests for the calculator's core logic."""

import unittest
from decimal import Decimal

from calculator import Calculator, format_result, parse_number


class CalculatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.calculator = Calculator()

    def test_addition(self) -> None:
        self.assertEqual(
            self.calculator.calculate(Decimal("2"), "+", Decimal("3")),
            Decimal("5"),
        )

    def test_subtraction(self) -> None:
        self.assertEqual(
            self.calculator.calculate(Decimal("7"), "-", Decimal("2")),
            Decimal("5"),
        )

    def test_multiplication(self) -> None:
        self.assertEqual(
            self.calculator.calculate(Decimal("4"), "*", Decimal("3")),
            Decimal("12"),
        )

    def test_division(self) -> None:
        self.assertEqual(
            self.calculator.calculate(Decimal("8"), "/", Decimal("2")),
            Decimal("4"),
        )

    def test_division_by_zero(self) -> None:
        with self.assertRaises(ZeroDivisionError):
            self.calculator.calculate(Decimal("8"), "/", Decimal("0"))

    def test_unsupported_operator(self) -> None:
        with self.assertRaises(ValueError):
            self.calculator.calculate(Decimal("8"), "%", Decimal("2"))

    def test_invalid_number(self) -> None:
        with self.assertRaises(ValueError):
            parse_number("not a number")

    def test_infinite_number(self) -> None:
        with self.assertRaises(ValueError):
            parse_number("Infinity")

    def test_result_formatting(self) -> None:
        self.assertEqual(format_result(Decimal("12")), "12")
        self.assertEqual(format_result(Decimal("1.50")), "1.5")


if __name__ == "__main__":
    unittest.main()
