"""Interactive Streamlit calculator for learning programming logic."""

from decimal import Decimal

import streamlit as st

from calculator import Calculator, format_result


st.set_page_config(
    page_title="LogicLab Calculator",
    page_icon=":material/calculate:",
    layout="centered",
)

st.session_state.setdefault("history", [])
st.session_state.setdefault("last_result", None)
st.session_state.setdefault("last_expression", "")


def calculate(left: float, operator: str, right: float) -> tuple[str, str]:
    """Calculate a result and return its display value and expression."""
    display_operator = {"+": "+", "-": "-", "*": "×", "/": "÷"}[operator]
    left_decimal = Decimal(str(left))
    right_decimal = Decimal(str(right))
    result = Calculator().calculate(left_decimal, operator, right_decimal)
    formatted_result = format_result(result)
    expression = (
        f"{format_result(left_decimal)} {display_operator} "
        f"{format_result(right_decimal)}"
    )
    return formatted_result, expression


st.title("LogicLab Calculator", icon=":material/calculate:", text_alignment="center")
st.markdown(
    "A responsive calculator for mastering programming logic.",
    text_alignment="center",
)

with st.container(horizontal_alignment="center"):
    st.badge(
        "Decimal precision",
        icon=":material/verified:",
        color="blue",
    )

with st.container(border=True):
    with st.form("calculator_form", border=False):
        number_columns = st.columns(2)
        with number_columns[0]:
            left = st.number_input(
                "First number",
                value=None,
                step=1.0,
                format="%0.10g",
                placeholder="Type a number",
                required=True,
                icon=":material/looks_one:",
                key="first_number",
            )
        with number_columns[1]:
            right = st.number_input(
                "Second number",
                value=None,
                step=1.0,
                format="%0.10g",
                placeholder="Type a number",
                required=True,
                icon=":material/looks_two:",
                key="second_number",
            )

        operator = st.segmented_control(
            "Operation",
            options=["+", "-", "*", "/"],
            format_func=lambda option: {
                "+": "+",
                "-": "-",
                "*": "×",
                "/": "÷",
            }[option],
            default="+",
            required=True,
            key="operation",
            width="stretch",
            size="large",
        )

        submitted = st.form_submit_button(
            "Calculate",
            icon=":material/calculate:",
            type="primary",
            shortcut="Enter",
            width="stretch",
            size="large",
        )

    if submitted:
        if left is None or right is None:
            st.error(
                "Enter both numbers before calculating.",
                icon=":material/error:",
            )
        else:
            try:
                result, expression = calculate(left, operator, right)
                st.session_state.last_result = result
                st.session_state.last_expression = expression
                st.session_state.history.insert(
                    0,
                    {"expression": expression, "result": result},
                )
                st.session_state.history = st.session_state.history[:10]
            except ZeroDivisionError:
                st.error(
                    "Cannot divide by zero.",
                    icon=":material/error:",
                )
            except ValueError as error:
                st.error(str(error), icon=":material/error:")

st.metric(
    "Result",
    value=st.session_state.last_result or "—",
    help=st.session_state.last_expression or "Your result will appear here.",
    icon=":material/functions:",
    border=True,
)

with st.container(border=True):
    history_header = st.container(
        horizontal=True,
        vertical_alignment="center",
        horizontal_alignment="distribute",
    )
    with history_header:
        st.subheader("Recent calculations")
        if st.button(
            "Clear",
            icon=":material/delete_sweep:",
            width="content",
            key="clear_history",
        ):
            st.session_state.history.clear()

    if st.session_state.history:
        for item in st.session_state.history:
            st.markdown(
                f"**{item['expression']}**  =  `{item['result']}`",
            )
    else:
        st.caption("Your calculations will appear here.")

st.caption(
    "Tip: press Enter to calculate. Your history is kept for this browser session.",
)
