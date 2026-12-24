"""Tests for safe expression evaluation and specialized calculators."""

import unittest
from datetime import date

from logiclab.engine import CalculationError, ExpressionEngine, format_number
from logiclab.operations import (
    bmi,
    bitwise,
    compound_interest,
    date_difference,
    emi,
    fraction_simplify,
    gst,
    number_convert,
    parse_dataset,
    statistics_summary,
)


class LogicLabTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = ExpressionEngine()

    def test_expression_precedence_and_parentheses(self) -> None:
        self.assertEqual(self.engine.evaluate("25 + 5 * (10 - 2)"), 65)

    def test_safe_expression_rejects_unapproved_code(self) -> None:
        with self.assertRaises(CalculationError):
            self.engine.evaluate("__import__('os').system('echo bad')")

    def test_scientific_functions_and_degrees(self) -> None:
        self.assertAlmostEqual(self.engine.evaluate("sin(30)", "DEG"), 0.5)

    def test_division_by_zero(self) -> None:
        with self.assertRaises(CalculationError):
            self.engine.evaluate("1 / 0")

    def test_number_conversion(self) -> None:
        self.assertEqual(number_convert("42", "DEC", "BIN"), "101010")
        self.assertEqual(number_convert("101010", "BIN", "DEC"), "42")

    def test_bitwise(self) -> None:
        self.assertEqual(bitwise(12, 10, "AND"), 8)

    def test_statistics(self) -> None:
        summary = statistics_summary(parse_dataset("1, 2, 3, 4"))
        self.assertEqual(summary["Mean"], 2.5)
        self.assertEqual(summary["Count"], 4)

    def test_financial_calculators(self) -> None:
        self.assertAlmostEqual(compound_interest(1000, 10, 1)["Total"], 1100)
        self.assertGreater(emi(100000, 8, 10)["Monthly payment"], 0)
        self.assertAlmostEqual(gst(100, 18)["Tax"], 18)

    def test_date_difference(self) -> None:
        result = date_difference(date(2025, 1, 1), date(2025, 1, 8))
        self.assertEqual(result["Days"], 7)

    def test_bmi_and_fraction(self) -> None:
        self.assertAlmostEqual(bmi(70, 1.75), 22.8571428571)
        self.assertEqual(fraction_simplify(8, 12), "2/3")

    def test_format_number(self) -> None:
        self.assertEqual(format_number(1.50), "1.5")


if __name__ == "__main__":
    unittest.main()
