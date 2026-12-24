"""Launch LogicLab in a desktop or mobile-sized browser window."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen


PROJECT_DIR = Path(__file__).resolve().parent
APP_URL = "http://localhost:8501"
HEALTH_URL = f"{APP_URL}/_stcore/health"
DEVICE_SIZES = {
    "desktop": "1440,900",
    "mobile": "390,844",
}


def parse_device(value: str) -> str:
    normalized = value.strip().lower()
    aliases = {"desktop": "desktop", "pc": "desktop", "laptop": "desktop",
               "mobile": "mobile", "phone": "mobile"}
    if normalized not in aliases:
        raise ValueError("Choose desktop or mobile.")
    return aliases[normalized]


def choose_device() -> str:
    while True:
        try:
            return parse_device(input("Choose screen type (desktop/mobile): "))
        except ValueError as error:
            print(error)


def find_browser() -> str | None:
    candidates = [
        shutil.which("chrome"),
        shutil.which("msedge"),
        os.environ.get("PROGRAMFILES"),
        os.environ.get("PROGRAMFILES(X86)"),
        os.environ.get("LOCALAPPDATA"),
    ]
    browser_names = ("chrome.exe", "msedge.exe")
    for candidate in candidates:
        if not candidate:
            continue
        path = Path(candidate)
        if path.is_file():
            return str(path)
        for relative in (
            "Google/Chrome/Application/chrome.exe",
            "Microsoft/Edge/Application/msedge.exe",
            "Programs/Google/Chrome/Application/chrome.exe",
        ):
            browser_path = path / relative
            if browser_path.is_file():
                return str(browser_path)
    return None


def is_server_ready() -> bool:
    try:
        with urlopen(HEALTH_URL, timeout=1) as response:
            return response.status == 200
    except (URLError, TimeoutError, OSError):
        return False


def start_server() -> subprocess.Popen[bytes] | None:
    streamlit = PROJECT_DIR / ".venv" / "Scripts" / "streamlit.exe"
    command = (
        [str(streamlit), "run", "app.py", "--server.headless", "true",
         "--server.port", "8501", "--browser.gatherUsageStats", "false"]
        if streamlit.is_file()
        else [sys.executable, "-m", "streamlit", "run", "app.py",
              "--server.headless", "true", "--server.port", "8501",
              "--browser.gatherUsageStats", "false"]
    )
    process = subprocess.Popen(command, cwd=PROJECT_DIR)
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError("Streamlit exited before the app became ready.")
        if is_server_ready():
            return process
        time.sleep(0.25)
    process.terminate()
    raise RuntimeError("Timed out while starting Streamlit.")


def open_browser(device: str) -> None:
    browser = find_browser()
    if browser is None:
        import webbrowser

        webbrowser.open(APP_URL)
        print(f"Open {APP_URL} in your browser.")
        return

    profile = PROJECT_DIR / ".browser-profile" / device
    profile.mkdir(parents=True, exist_ok=True)
    subprocess.Popen([
        browser,
        "--new-window",
        f"--window-size={DEVICE_SIZES[device]}",
        "--force-device-scale-factor=1",
        f"--user-data-dir={profile}",
        f"--app={APP_URL}",
    ])


def main() -> int:
    parser = argparse.ArgumentParser(description="Launch LogicLab with a screen type.")
    parser.add_argument("--device", choices=("desktop", "mobile"), help="Browser window size.")
    args = parser.parse_args()
    device = args.device or choose_device()
    server = None
    try:
        if not is_server_ready():
            server = start_server()
        open_browser(device)
        print(f"LogicLab is running in {device} mode: {APP_URL}")
        if server is not None:
            print("Press Ctrl+C to stop the app.")
            server.wait()
    except KeyboardInterrupt:
        print("\nStopping LogicLab...")
    except (RuntimeError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    finally:
        if server is not None and server.poll() is None:
            server.terminate()
            server.wait(timeout=5)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
