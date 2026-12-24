# LogicLab Calculator

A responsive calculator for learning programming logic. It runs as a web app
on phones, tablets, laptops, and desktop computers.

## Run locally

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
