import getpass
import json
import os
import subprocess
import time
from pathlib import Path

from client import load_config  # type: ignore

PACKAGE = "cl.bancochile.mi_banco"
CONFIG = Path.home() / ".config" / "ph" / "config.json"
TIMEOUT = 40
WIFI_PORT = 5555

KEYPAD = {
    "1": (138, 787),
    "2": (359, 787),
    "3": (581, 787),
    "4": (138, 896),
    "5": (359, 896),
    "6": (581, 896),
    "7": (138, 1004),
    "8": (359, 1004),
    "9": (581, 1004),
    "0": (359, 1113),
}
PAY_WITH_QR = (596, 872)
CLOSE_BANNER = (679, 199)


class PayError(Exception):
    pass


def adb(*args):
    result = subprocess.run(["adb", *args], capture_output=True)
    if result.returncode != 0:
        raise PayError(result.stderr.decode().strip() or "adb failed")
    return result.stdout


def tap(point):
    adb("shell", "input", "tap", str(point[0]), str(point[1]))


def load_pin():
    if CONFIG.exists():
        return json.loads(CONFIG.read_text())["bank_pin"]
    pin = getpass.getpass("Mi Banco PIN: ").strip()
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    CONFIG.write_text(json.dumps({"bank_pin": pin}, indent=4) + "\n")
    CONFIG.chmod(0o600)
    return pin


def screen():
    raw = adb("exec-out", "screencap")
    width = int.from_bytes(raw[0:4], "little")
    height = int.from_bytes(raw[4:8], "little")
    header = len(raw) - width * height * 4

    def pixel(x, y):
        offset = header + (y * width + x) * 4
        end = offset + 3
        return tuple(raw[offset:end])

    return pixel


def near(color, target, tolerance=30):
    return all(abs(a - b) <= tolerance for a, b in zip(color, target))


def classify(pixel):
    navy = (2, 23, 62)
    if near(pixel(30, 1150), navy) and near(pixel(360, 1295), (255, 255, 255)):
        return "scanner"
    pin_dot = (93, 115, 160)
    if near(pixel(234, 432), pin_dot) and near(pixel(486, 432), pin_dot):
        return "pin"
    header = near(pixel(360, 160), (0, 40, 132))
    if header and near(pixel(596, 872), (252, 253, 255), 8):
        return "home"
    return "other"


def wake():
    adb("shell", "input", "keyevent", "KEYCODE_WAKEUP")
    adb("shell", "wm", "dismiss-keyguard")


def enter_pin(pin):
    for digit in pin:
        tap(KEYPAD[digit])
        time.sleep(0.3)


def open_scanner(pin):
    adb("shell", "am", "force-stop", PACKAGE)
    adb("shell", "monkey", "-p", PACKAGE, "-c", "android.intent.category.LAUNCHER", "1")
    deadline = time.monotonic() + TIMEOUT
    unknown = 0
    while time.monotonic() < deadline:
        time.sleep(1.5)
        state = classify(screen())
        unknown = unknown + 1 if state == "other" else 0
        if state == "scanner":
            return
        if state == "pin":
            enter_pin(pin)
            time.sleep(3)
        elif state == "home":
            tap(PAY_WITH_QR)
        elif unknown >= 2:
            tap(CLOSE_BANNER)
            unknown = 0
    raise PayError("Timed out waiting for the QR scanner.")


def connected():
    lines = adb("devices").decode().split("\n")[1:]
    serials = [line.split("\t")[0] for line in lines if line.endswith("\tdevice")]
    if serials:
        os.environ["ANDROID_SERIAL"] = serials[0]
    return bool(serials)


def connect():
    if connected():
        return
    address = f"{load_config()['host']}:{WIFI_PORT}"
    adb("connect", address)
    if not connected():
        raise PayError(
            f"Phone not reachable over adb at {address}. "
            f"Plug it in by USB once and run: adb tcpip {WIFI_PORT}"
        )


def run_pay():
    connect()
    pin = load_pin()
    wake()
    open_scanner(pin)
