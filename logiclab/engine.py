"""Safe expression parsing and core arithmetic operations."""

from __future__ import annotations

import ast
import math
import operator
from decimal import Decimal, InvalidOperation
from typing import Callable


def _factorial(value: float) -> int:
    if not float(value).is_integer():
        raise ValueError("Factorial requires an integer.")
    return math.factorial(int(value))


class CalculationError(ValueError):
    """A user-facing calculation error."""


def parse_number(value: str | float | int | Decimal) -> Decimal:
    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError) as error:
        raise CalculationError("Please enter a valid number.") from error
    if not number.is_finite():
        raise CalculationError("Please enter a finite number.")
    return number


def format_number(value: Decimal | float, precision: int = 12) -> str:
    if isinstance(value, float):
        value = Decimal(str(value))
    if not value.is_finite():
        return str(value)
    quantized = value.quantize(Decimal(1).scaleb(-precision))
    text = format(quantized.normalize(), "f")
    return text.rstrip("0").rstrip(".") if "." in text else text


class ExpressionEngine:
    """Evaluate a limited AST without unrestricted eval()."""

    _binary: dict[type[ast.operator], Callable[[float, float], float]] = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.FloorDiv: operator.floordiv,
    }
    _unary: dict[type[ast.unaryop], Callable[[float], float]] = {
        ast.UAdd: operator.pos,
        ast.USub: operator.neg,
    }
    _functions: dict[str, Callable[..., float]] = {
        "sqrt": math.sqrt,
        "cbrt": lambda x: math.copysign(abs(x) ** (1 / 3), x),
        "abs": abs,
        "reciprocal": lambda x: 1 / x,
        "sign": lambda x: (x > 0) - (x < 0),
        "percent": lambda x: x / 100,
        "floor": math.floor,
        "ceil": math.ceil,
        "round": round,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "asin": math.asin,
        "acos": math.acos,
        "atan": math.atan,
        "sinh": math.sinh,
        "cosh": math.cosh,
        "tanh": math.tanh,
        "asinh": math.asinh,
        "acosh": math.acosh,
        "atanh": math.atanh,
        "log": math.log10,
        "ln": math.log,
        "log2": math.log2,
        "logbase": math.log,
        "exp": math.exp,
        "pow10": lambda x: 10**x,
        "pow2": lambda x: 2**x,
        "antilog": lambda x: 10**x,
        "fact": _factorial,
        "gcd": math.gcd,
        "lcm": math.lcm,
        "deg": math.degrees,
        "rad": math.radians,
    }
    _constants = {
        "pi": math.pi,
        "e": math.e,
        "tau": math.tau,
        "phi": (1 + 5**0.5) / 2,
        "inf": math.inf,
    }

    def evaluate(self, source: str, angle_mode: str = "DEG") -> float:
        source = source.replace("×", "*").replace("÷", "/").replace("−", "-")
        source = source.replace("^", "**").replace("π", "pi")
        if len(source) > 300:
            raise CalculationError("Expression is too long.")
        try:
            tree = ast.parse(source, mode="eval")
            return self._eval_node(tree.body, angle_mode)
        except CalculationError:
            raise
        except (SyntaxError, TypeError, ValueError, OverflowError, ZeroDivisionError) as error:
            raise CalculationError("Invalid expression or mathematical input.") from error

    def _eval_node(self, node: ast.AST, angle_mode: str) -> float:
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.Name):
            if node.id in self._constants:
                return self._constants[node.id]
            raise CalculationError(f"Unknown symbol: {node.id}")
        if isinstance(node, ast.BinOp) and type(node.op) in self._binary:
            left = self._eval_node(node.left, angle_mode)
            right = self._eval_node(node.right, angle_mode)
            if isinstance(node.op, ast.Pow) and left < 0 and not float(right).is_integer():
                raise CalculationError("Negative base with fractional exponent is not real.")
            return self._binary[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in self._unary:
            return self._unary[type(node.op)](self._eval_node(node.operand, angle_mode))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            name = node.func.id
            if name not in self._functions:
                raise CalculationError(f"Unknown function: {name}")
            args = [self._eval_node(arg, angle_mode) for arg in node.args]
            if name in {"sin", "cos", "tan"} and angle_mode == "DEG":
                args[0] = math.radians(args[0])
            if name in {"asin", "acos", "atan"} and angle_mode == "DEG":
                result = self._functions[name](*args)
                return math.degrees(result)
            return self._functions[name](*args)
        raise CalculationError("Only numbers, operators, constants and approved functions are allowed.")
