"""Financial, statistical, number-system, conversion and utility calculations."""

from __future__ import annotations

import math
import statistics
from datetime import date, timedelta
from fractions import Fraction
from typing import Iterable

from .engine import CalculationError


def parse_dataset(text: str) -> list[float]:
    try:
        values = [float(item.strip()) for item in text.replace(",", " ").split()]
        if not values:
            raise ValueError
        return values
    except ValueError as error:
        raise CalculationError("Enter a space- or comma-separated list of numbers.") from error


def statistics_summary(values: Iterable[float]) -> dict[str, float | int]:
    data = list(values)
    if not data:
        raise CalculationError("Enter at least one value.")
    result: dict[str, float | int] = {
        "Count": len(data), "Sum": sum(data), "Mean": statistics.mean(data),
        "Median": statistics.median(data), "Minimum": min(data), "Maximum": max(data),
        "Range": max(data) - min(data), "Population variance": statistics.pvariance(data),
        "Sample variance": statistics.variance(data) if len(data) > 1 else 0,
        "Population standard deviation": statistics.pstdev(data),
        "Sample standard deviation": statistics.stdev(data) if len(data) > 1 else 0,
    }
    try:
        result["Mode"] = statistics.mode(data)
    except statistics.StatisticsError:
        result["Mode"] = "No unique mode"
    return result


def simple_interest(principal: float, rate: float, years: float) -> dict[str, float]:
    interest = principal * rate / 100 * years
    return {"Interest": interest, "Total": principal + interest}


def compound_interest(principal: float, rate: float, years: float, periods: int = 1) -> dict[str, float]:
    amount = principal * (1 + rate / 100 / periods) ** (periods * years)
    return {"Interest": amount - principal, "Total": amount}


def emi(principal: float, annual_rate: float, years: float) -> dict[str, float]:
    monthly_rate = annual_rate / 100 / 12
    months = int(years * 12)
    if monthly_rate == 0:
        payment = principal / months
    else:
        payment = principal * monthly_rate * (1 + monthly_rate) ** months / ((1 + monthly_rate) ** months - 1)
    return {"Monthly payment": payment, "Total payment": payment * months, "Total interest": payment * months - principal}


def gst(amount: float, rate: float, inclusive: bool = False) -> dict[str, float]:
    if inclusive:
        base = amount * 100 / (100 + rate)
        tax = amount - base
    else:
        base = amount
        tax = amount * rate / 100
    return {"Tax": tax, "Base": base, "Total": base + tax}


def roi(profit: float, investment: float) -> float:
    if investment == 0:
        raise CalculationError("Investment cannot be zero.")
    return profit / investment * 100


def cagr(start: float, end: float, years: float) -> float:
    if start <= 0 or years <= 0:
        raise CalculationError("Start value and years must be positive.")
    return ((end / start) ** (1 / years) - 1) * 100


def number_convert(value: str, source: str, target: str) -> str:
    base = {"DEC": 10, "BIN": 2, "OCT": 8, "HEX": 16}[source]
    try:
        number = int(value.strip(), base)
    except ValueError as error:
        raise CalculationError(f"Invalid {source} value.") from error
    if target == "DEC":
        return str(number)
    if target == "BIN":
        return bin(number)[2:]
    if target == "OCT":
        return oct(number)[2:]
    if target == "HEX":
        return format(number, "X")
    raise CalculationError("Unsupported target system.")


def bitwise(left: int, right: int, operation: str) -> int:
    operations = {"AND": lambda: left & right, "OR": lambda: left | right,
                  "XOR": lambda: left ^ right, "Left shift": lambda: left << right,
                  "Right shift": lambda: left >> right}
    if operation not in operations:
        raise CalculationError("Unsupported bitwise operation.")
    return operations[operation]()


UNIT_FACTORS = {
    "km_to_mi": 0.621371, "mi_to_km": 1.609344,
    "m_to_ft": 3.28084, "ft_to_m": 0.3048,
    "m_to_km": 0.001, "cm_to_in": 0.393701, "in_to_cm": 2.54,
    "kg_to_lb": 2.20462, "lb_to_kg": 0.453592,
    "g_to_kg": 0.001, "kg_to_g": 1000, "mg_to_g": 0.001,
    "l_to_gal": 0.264172, "gal_to_l": 3.78541,
    "ml_to_l": 0.001, "l_to_ml": 1000,
    "m2_to_ft2": 10.7639, "ft2_to_m2": 0.092903,
    "acre_to_hectare": 0.404686, "hectare_to_acre": 2.47105,
    "kmh_to_mph": 0.621371, "mph_to_kmh": 1.609344,
    "ms_to_kmh": 3.6, "bit_to_byte": 0.125,
    "byte_to_kb": 0.001, "kb_to_mb": 0.001,
    "mb_to_gb": 0.001, "gb_to_tb": 0.001,
}


def convert_unit(value: float, conversion: str) -> float:
    if conversion not in UNIT_FACTORS:
        raise CalculationError("Unsupported unit conversion.")
    return value * UNIT_FACTORS[conversion]


def temperature(value: float, source: str, target: str) -> float:
    celsius = {"C": value, "F": (value - 32) * 5 / 9, "K": value - 273.15}[source]
    return {"C": celsius, "F": celsius * 9 / 5 + 32, "K": celsius + 273.15}[target]


def date_difference(start: date, end: date) -> dict[str, int]:
    days = abs((end - start).days)
    return {"Days": days, "Weeks": days // 7, "Remaining days": days % 7}


def date_add(start: date, days: int) -> date:
    return start + timedelta(days=days)


def bmi(weight_kg: float, height_m: float) -> float:
    if weight_kg <= 0 or height_m <= 0:
        raise CalculationError("Weight and height must be positive.")
    return weight_kg / height_m**2


def fraction_simplify(numerator: int, denominator: int) -> str:
    if denominator == 0:
        raise CalculationError("Denominator cannot be zero.")
    return str(Fraction(numerator, denominator))
