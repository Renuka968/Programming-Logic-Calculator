"""Backward-compatible command-line calculator API."""

from decimal import Decimal

from logiclab.engine import CalculationError, parse_number as _parse_number


class Calculator:
    """Perform basic arithmetic operations."""

    def calculate(self, left: Decimal, operator: str, right: Decimal) -> Decimal:
        if operator == "+":
            return left + right
        if operator == "-":
            return left - right
        if operator == "*":
            return left * right
        if operator == "/":
            if right == 0:
                raise ZeroDivisionError("Cannot divide by zero.")
            return left / right
        if operator == "%":
            return left % right
        if operator == "^":
            return left ** right
        raise ValueError(f"Unsupported operator: {operator}")


def parse_number(value: str) -> Decimal:
    """Convert a user-entered number to a Decimal."""
    try:
        return _parse_number(value)
    except CalculationError as error:
        raise ValueError(str(error)) from error


def format_result(value: Decimal) -> str:
    """Return a concise, readable representation of a Decimal."""
    if value == value.to_integral():
        return str(value.quantize(Decimal("1")))
    return str(value.normalize())


def run() -> None:
    """Run the interactive calculator."""
    calculator = Calculator()
    print("Programming Logic Calculator")
    print("Operations: +, -, *, /")
    print("Type 'q' to quit.\n")

    while True:
        try:
            left_input = input("First number: ").strip()
            if left_input.lower() == "q":
                break
            left = parse_number(left_input)

            operator = input("Operator (+, -, *, /): ").strip()
            if operator.lower() == "q":
                break
            if operator not in {"+", "-", "*", "/"}:
                raise ValueError("Choose one of: +, -, *, /")

            right_input = input("Second number: ").strip()
            if right_input.lower() == "q":
                break
            right = parse_number(right_input)

            result = calculator.calculate(left, operator, right)
            print(f"Result: {format_result(result)}\n")
        except ValueError as error:
            print(f"Error: {error}\n")
        except ZeroDivisionError as error:
            print(f"Error: {error}\n")


if __name__ == "__main__":
    run()
