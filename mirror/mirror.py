import os
import shutil
import subprocess
import sys
from pathlib import Path

from wifi import WifiError, connect_wifi  # type: ignore

SCRCPY_DIR = Path.home() / ".local" / "share" / "scrcpy"
WINDOW_HEIGHT = 1000
DISCONNECTED = 2


def notify(message):
    print(message, file=sys.stderr, flush=True)
    if shutil.which("notify-send"):
        subprocess.run(["notify-send", "Phone", message])


def show_screen():
    command = [
        str(SCRCPY_DIR / "scrcpy"),
        f"--serial={connect_wifi()}",
        "--window-title=Phone",
        f"--window-height={WINDOW_HEIGHT}",
        "--no-audio",
        "--stay-awake",
    ]
    return subprocess.run(command).returncode


def main():
    os.environ["PATH"] = f"{SCRCPY_DIR}{os.pathsep}{os.environ['PATH']}"
    try:
        code = show_screen()
        while code == DISCONNECTED:
            notify("Connection lost. Reconnecting...")
            code = show_screen()
    except (OSError, ValueError, WifiError) as error:
        notify(str(error))
        return 1
    if code != 0:
        notify("The phone screen closed unexpectedly.")
    return code


if __name__ == "__main__":
    sys.exit(main())
