# LogicLab Advanced Calculator

A modular, responsive scientific and utility calculator built with Python and
Streamlit. It runs on phones, tablets, laptops, and desktop computers.

## Included calculators

- Standard expression calculator with safe AST parsing
- Scientific functions and degree/radian mode
- Advanced math: roots, factorial, GCD, LCM, fractions
- Financial: simple/compound interest, EMI, GST/VAT, ROI, CAGR
- Statistics: summary, mean, median, mode, range, variance, standard deviation
- Number systems and bitwise operations
- Unit conversion for temperature, length, weight, volume, area, speed, storage
- Date, BMI and other utilities
- Persistent calculation history, answer memory, precision settings

## Architecture

- `app.py` — responsive Streamlit interface and category navigation
- `logiclab/engine.py` — safe expression parser and core formatting
- `logiclab/operations.py` — specialized mathematical calculators
- `logiclab/history.py` — persistent JSON history
- `calculator.py` — backward-compatible command-line and existing API
- `test_calculator.py`, `test_logiclab.py` — unit and regression tests

## Run locally

The easiest Windows launch is:

```powershell
.\run.bat
```

The launcher asks whether to open in Desktop or Mobile mode, starts Streamlit,
and opens a browser window sized for that choice.

You can also choose a mode directly:

```powershell
.venv\Scripts\python.exe launch.py --device desktop
.venv\Scripts\python.exe launch.py --device mobile
```

For a manual launch:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\streamlit.exe run app.py
```

Open the local address shown by Streamlit. To use it from a phone or tablet,
connect the device to the same Wi-Fi network and open the Network URL shown
by Streamlit.

## Test

```powershell
.venv\Scripts\python.exe -m unittest -v
```

## Security

User expressions are parsed into a Python AST and evaluated only through an
allow-list of operators, constants, and functions. Arbitrary Python code,
attributes, imports, and unrestricted `eval()` are never accepted.

## Deployment

The project can be deployed on Streamlit Community Cloud by selecting this
repository and using `app.py` as the main file. `requirements.txt` contains
the runtime dependency.
