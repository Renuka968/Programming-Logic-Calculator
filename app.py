"""LogicLab — a modular, responsive scientific and utility calculator."""

from __future__ import annotations

import math
from datetime import date
from decimal import Decimal
from pathlib import Path

import streamlit as st

from logiclab.engine import CalculationError, ExpressionEngine, format_number, parse_number
from logiclab.history import HistoryStore
from logiclab.operations import (
    bmi,
    bitwise,
    cagr,
    compound_interest,
    convert_unit,
    date_add,
    date_difference,
    emi,
    fraction_simplify,
    gst,
    number_convert,
    parse_dataset,
    roi,
    simple_interest,
    statistics_summary,
    temperature,
)


st.set_page_config(
    page_title="LogicLab Calculator",
    page_icon=":material/calculate:",
    layout="wide",
)

HISTORY_PATH = Path(".logiclab_history.json")
store = HistoryStore(HISTORY_PATH)
st.session_state.setdefault("history", store.load())
st.session_state.setdefault("memory", Decimal("0"))
st.session_state.setdefault("ans", Decimal("0"))
st.session_state.setdefault("precision", 12)
st.session_state.setdefault("angle_mode", "DEG")


def add_history(expression: str, result: str) -> None:
    st.session_state.history.insert(0, {"expression": expression, "result": result})
    st.session_state.history = st.session_state.history[:100]
    store.save(st.session_state.history)


def show_result(value: object, label: str = "Result") -> None:
    st.metric(label, str(value), border=True)


def run_expression(source: str) -> None:
    try:
        value = ExpressionEngine().evaluate(source, st.session_state.angle_mode)
        result = format_number(value, st.session_state.precision)
        st.session_state.ans = Decimal(result)
        add_history(source, result)
        show_result(result)
        st.code(result, language=None)
    except CalculationError as error:
        st.error(str(error), icon=":material/error:")


def standard_calculator() -> None:
    st.header("Standard calculator", icon=":material/calculate:")
    st.caption("Enter a complete expression. Operator precedence and parentheses are supported.")
    expression = st.text_input(
        "Expression",
        placeholder="25 + 5 × (10 - 2)",
        key="expression",
        help="Supported: + - * / % ^ ( ), sqrt, abs, floor, ceil, factorial functions.",
    )
    if st.button("Calculate", type="primary", icon=":material/equal:", width="stretch"):
        run_expression(expression)

    memory_cols = st.columns(5)
    memory_labels = ["MC", "MR", "M+", "M-", "MS"]
    for col, label in zip(memory_cols, memory_labels):
        with col:
            if st.button(label, width="stretch", key=f"memory_{label}"):
                if label == "MC":
                    st.session_state.memory = Decimal("0")
                elif label == "MR":
                    st.session_state.ans = st.session_state.memory
                    st.session_state["expression"] = format_number(st.session_state.memory)
                elif label == "M+":
                    st.session_state.memory += st.session_state.ans
                elif label == "M-":
                    st.session_state.memory -= st.session_state.ans
                else:
                    st.session_state.memory = st.session_state.ans
                st.toast(f"Memory: {format_number(st.session_state.memory)}")

    st.caption(f"Answer: {format_number(st.session_state.ans)}")


def scientific_calculator() -> None:
    st.header("Scientific calculator", icon=":material/function:")
    st.session_state.angle_mode = st.segmented_control(
        "Angle mode", ["DEG", "RAD"], default=st.session_state.angle_mode,
        key="angle_mode_control", width="content",
    )
    expression = st.text_input(
        "Scientific expression",
        placeholder="sin(30) + sqrt(16)",
        key="scientific_expression",
    )
    if st.button("Evaluate", type="primary", icon=":material/auto_graph:", width="stretch"):
        run_expression(expression)
    with st.expander("Available functions"):
        st.markdown(
            "`sin cos tan asin acos atan sinh cosh tanh asinh acosh atanh "
            "` `sqrt cbrt abs floor ceil round log ln log2 exp fact gcd lcm`"
        )


def advanced_mathematics() -> None:
    st.header("Advanced mathematics", icon=":material/neurology:")
    operation = st.selectbox(
        "Operation",
        ["Square root", "Cube root", "Nth root", "Factorial", "GCD", "LCM",
         "Fraction simplifier", "Decimal to fraction"],
    )
    if operation == "Fraction simplifier":
        c1, c2 = st.columns(2)
        numerator = c1.number_input("Numerator", value=0, step=1)
        denominator = c2.number_input("Denominator", value=1, step=1)
        if st.button("Simplify", type="primary"):
            try:
                show_result(fraction_simplify(int(numerator), int(denominator)))
            except CalculationError as error:
                st.error(str(error))
    elif operation == "Decimal to fraction":
        decimal = st.number_input("Decimal", value=0.5, format="%0.10g")
        if st.button("Convert", type="primary"):
            from fractions import Fraction
            show_result(str(Fraction(str(decimal)).limit_denominator(1_000_000)))
    elif operation == "Nth root":
        c1, c2 = st.columns(2)
        value = c1.number_input("Value", value=16.0)
        degree = c2.number_input("Degree", value=2.0)
        if st.button("Calculate", type="primary"):
            try:
                show_result(format_number(value ** (1 / degree)))
            except (ZeroDivisionError, ValueError):
                st.error("The root degree must be non-zero.")
    elif operation in {"GCD", "LCM"}:
        values = st.text_input("Integers", placeholder="12 18 30")
        if st.button("Calculate", type="primary"):
            try:
                numbers = [int(item) for item in values.replace(",", " ").split()]
                import math
                result = math.gcd(*numbers) if operation == "GCD" else math.lcm(*numbers)
                show_result(result)
            except (ValueError, TypeError):
                st.error("Enter valid integers.")
    else:
        value = st.number_input("Value", value=16.0)
        if st.button("Calculate", type="primary"):
            try:
                if operation == "Square root":
                    result = value**0.5
                elif operation == "Cube root":
                    result = value ** (1 / 3) if value >= 0 else -(abs(value) ** (1 / 3))
                else:
                    result = math.factorial(int(value)) if value >= 0 and value.is_integer() else None
                if result is None:
                    raise CalculationError("Factorial requires a non-negative integer.")
                show_result(format_number(result))
            except CalculationError as error:
                st.error(str(error))


def financial_calculator() -> None:
    st.header("Financial calculator", icon=":material/payments:")
    operation = st.selectbox(
        "Calculation",
        ["Simple interest", "Compound interest", "EMI", "GST / VAT", "ROI", "CAGR"],
    )
    if operation in {"Simple interest", "Compound interest"}:
        principal = st.number_input("Principal", min_value=0.0, value=10000.0)
        rate = st.number_input("Annual rate (%)", min_value=0.0, value=7.0)
        years = st.number_input("Years", min_value=0.0, value=5.0)
        if st.button("Calculate", type="primary"):
            result = simple_interest(principal, rate, years) if operation == "Simple interest" else compound_interest(principal, rate, years)
            st.dataframe(result, width="stretch")
    elif operation == "EMI":
        principal = st.number_input("Loan amount", min_value=0.0, value=500000.0)
        rate = st.number_input("Annual rate (%)", min_value=0.0, value=8.5)
        years = st.number_input("Years", min_value=0.0, value=20.0)
        if st.button("Calculate", type="primary"):
            st.dataframe(emi(principal, rate, years), width="stretch")
    elif operation == "GST / VAT":
        amount = st.number_input("Amount", min_value=0.0, value=1000.0)
        rate = st.number_input("Tax rate (%)", min_value=0.0, value=18.0)
        inclusive = st.toggle("Tax-inclusive amount")
        if st.button("Calculate", type="primary"):
            st.dataframe(gst(amount, rate, inclusive), width="stretch")
    elif operation == "ROI":
        profit = st.number_input("Profit", value=2500.0)
        investment = st.number_input("Investment", min_value=0.0, value=10000.0)
        if st.button("Calculate", type="primary"):
            try:
                show_result(f"{format_number(roi(profit, investment))}%")
            except CalculationError as error:
                st.error(str(error))
    else:
        start = st.number_input("Starting value", min_value=0.0, value=10000.0)
        end = st.number_input("Ending value", min_value=0.0, value=20000.0)
        years = st.number_input("Years", min_value=0.0, value=5.0)
        if st.button("Calculate", type="primary"):
            try:
                show_result(f"{format_number(cagr(start, end, years))}%")
            except CalculationError as error:
                st.error(str(error))


def statistics_calculator() -> None:
    st.header("Statistics", icon=":material/query_stats:")
    dataset = st.text_area("Dataset", placeholder="10, 20, 30, 40")
    operation = st.selectbox("Measure", ["Summary", "Mean", "Median", "Mode", "Minimum", "Maximum", "Range", "Variance", "Standard deviation"])
    if st.button("Calculate", type="primary"):
        try:
            values = parse_dataset(dataset)
            summary = statistics_summary(values)
            if operation == "Summary":
                st.dataframe(summary, width="stretch")
            else:
                key = {"Mean": "Mean", "Median": "Median", "Mode": "Mode",
                       "Minimum": "Minimum", "Maximum": "Maximum", "Range": "Range",
                       "Variance": "Population variance",
                       "Standard deviation": "Population standard deviation"}[operation]
                show_result(summary[key])
        except CalculationError as error:
            st.error(str(error))


def number_system_calculator() -> None:
    st.header("Number systems & bitwise", icon=":material/code:")
    mode = st.segmented_control("Mode", ["Conversion", "Bitwise"], default="Conversion")
    if mode == "Conversion":
        source = st.selectbox("From", ["DEC", "BIN", "OCT", "HEX"])
        target = st.selectbox("To", ["DEC", "BIN", "OCT", "HEX"], index=1)
        value = st.text_input("Value", placeholder="42")
        if st.button("Convert", type="primary"):
            try:
                show_result(number_convert(value, source, target))
            except CalculationError as error:
                st.error(str(error))
    else:
        left = st.number_input("Left integer", value=12, step=1)
        right = st.number_input("Right integer", value=10, step=1)
        operation = st.selectbox("Operation", ["AND", "OR", "XOR", "Left shift", "Right shift"])
        if st.button("Calculate", type="primary"):
            show_result(bitwise(int(left), int(right), operation))


def unit_converter() -> None:
    st.header("Unit converter", icon=":material/swap_horiz:")
    category = st.selectbox("Category", ["Temperature", "Length", "Weight", "Volume", "Area", "Speed", "Digital storage"])
    options = {
        "Temperature": ["C_to_F", "F_to_C", "C_to_K", "K_to_C", "F_to_K"],
        "Length": ["km_to_mi", "mi_to_km", "m_to_ft", "ft_to_m", "m_to_km", "cm_to_in", "in_to_cm"],
        "Weight": ["kg_to_lb", "lb_to_kg", "g_to_kg", "kg_to_g", "mg_to_g"],
        "Volume": ["l_to_gal", "gal_to_l", "ml_to_l", "l_to_ml"],
        "Area": ["m2_to_ft2", "ft2_to_m2", "acre_to_hectare", "hectare_to_acre"],
        "Speed": ["kmh_to_mph", "mph_to_kmh", "ms_to_kmh"],
        "Digital storage": ["bit_to_byte", "byte_to_kb", "kb_to_mb", "mb_to_gb", "gb_to_tb"],
    }
    conversion = st.selectbox("Conversion", options[category])
    value = st.number_input("Value", value=1.0)
    if st.button("Convert", type="primary"):
        if category == "Temperature":
            source, target = conversion.split("_to_")
            show_result(format_number(temperature(value, source.upper(), target.upper())))
        else:
            show_result(format_number(convert_unit(value, conversion)))
    if category == "Digital storage":
        st.caption("Storage conversions use decimal units (1 KB = 1000 bytes).")


def utilities() -> None:
    st.header("Utility calculators", icon=":material/build:")
    operation = st.selectbox("Utility", ["Date difference", "Date addition", "BMI"])
    if operation == "Date difference":
        start = st.date_input("Start date", value=date.today())
        end = st.date_input("End date", value=date.today())
        if st.button("Calculate", type="primary"):
            st.dataframe(date_difference(start, end), width="stretch")
    elif operation == "Date addition":
        start = st.date_input("Start date", value=date.today())
        days = st.number_input("Days to add", value=30, step=1)
        if st.button("Calculate", type="primary"):
            show_result(date_add(start, int(days)))
    else:
        weight = st.number_input("Weight (kg)", min_value=0.0, value=70.0)
        height = st.number_input("Height (m)", min_value=0.0, value=1.75)
        if st.button("Calculate", type="primary"):
            try:
                show_result(format_number(bmi(weight, height)))
            except CalculationError as error:
                st.error(str(error))


def history_page() -> None:
    st.header("Calculation history", icon=":material/history:")
    if st.button("Clear all history", icon=":material/delete_sweep:", type="secondary"):
        st.session_state.history.clear()
        store.save([])
    if not st.session_state.history:
        st.caption("No calculations yet.")
    for index, item in enumerate(st.session_state.history):
        with st.container(border=True):
            st.markdown(f"**{item['expression']}** = `{item['result']}`")
            col1, col2 = st.columns(2)
            if col1.button("Reuse", key=f"reuse_{index}", width="stretch"):
                st.session_state["expression"] = item["expression"]
                st.toast("Expression loaded.")
            if col2.button("Delete", key=f"delete_{index}", width="stretch"):
                st.session_state.history.pop(index)
                store.save(st.session_state.history)
                st.rerun()


def settings_page() -> None:
    st.header("Settings", icon=":material/settings:")
    precision = st.slider("Decimal precision", 2, 18, st.session_state.precision)
    st.session_state.precision = precision
    st.caption("Controls displayed precision. Calculation engines retain full available precision.")


with st.sidebar:
    st.title("LogicLab", icon=":material/calculate:")
    query = st.text_input("Search operations", placeholder="Search...")
    pages = ["Standard", "Scientific", "Advanced Math", "Financial", "Statistics",
             "Number Systems", "Unit Converter", "Utilities", "History", "Settings"]
    filtered = [page for page in pages if query.lower() in page.lower()]
    selected = st.radio("Calculator category", filtered or pages, label_visibility="collapsed")

    with st.expander("Quick operations"):
        st.markdown("**Arithmetic:** + − × ÷ % ^\n\n**Scientific:** sin cos log sqrt")

page_handlers = {
    "Standard": standard_calculator,
    "Scientific": scientific_calculator,
    "Advanced Math": advanced_mathematics,
    "Financial": financial_calculator,
    "Statistics": statistics_calculator,
    "Number Systems": number_system_calculator,
    "Unit Converter": unit_converter,
    "Utilities": utilities,
    "History": history_page,
    "Settings": settings_page,
}
page_handlers[selected]()
