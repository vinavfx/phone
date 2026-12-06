import json
import re
import time

from device import DeviceError, adb, connect  # type: ignore
from pay import CONFIG, PACKAGE, load_pin, open_app, wake  # type: ignore
from screen import back, find, nodes, tap_label, type_text, wait_for  # type: ignore

RESULT_TIMEOUT = 60
SUCCESS = r"^Transferencia exitosa$"
FAILURE = r"(incorrect|inválid|rechaz|no (se )?pudo|error|debes ingresar)"
CLEAR_KEYS = 12


class TransferError(DeviceError):
    pass


def money(amount):
    return "$" + f"{amount:,}".replace(",", ".")


def load_recipients():
    recipients = json.loads(CONFIG.read_text()).get("recipients", {})
    if not recipients:
        raise TransferError(f"No recipients configured in {CONFIG}.")
    return recipients


def find_recipient(alias):
    recipients = load_recipients()
    if alias.lower() not in recipients:
        names = ", ".join(sorted(recipients))
        raise TransferError(f"Unknown recipient '{alias}'. Known: {names}.")
    return recipients[alias.lower()]


def open_contact(name):
    tap_label("^TransferenciaTapBar$")
    wait_for("Desde qué cuenta quieres transferir")
    tap_label("^Todos$")
    tap_label("A quién deseas transferir")
    type_text(name)
    time.sleep(1.5)
    back()
    tap_label(f"^{re.escape(name)}, ")


def select_account(digits):
    screen = wait_for("(Cuánto deseas transferir|^Buscar$)")
    if screen.label() == "Buscar":
        tap_label(rf"\*{{4}}{digits}$")
    wait_for("Cuánto deseas transferir")


def enter_amount(amount):
    tap_label("^Ingresar monto$")
    time.sleep(1)
    tap_label("^Ingresar monto$")
    type_text(str(amount))
    back()
    wait_for("^" + re.escape(money(amount)[1:]) + "$")
    tap_label("^Siguiente$")


def confirmation(recipient, amount):
    summary = wait_for("^Se realizará una transferencia").label()
    destination = summary.split("cuenta destino")[-1].split(" por un monto")[0]
    account = re.sub(r"\D", "", destination)
    expected = [recipient["name"], money(amount)]
    matches = all(part.lower() in summary.lower() for part in expected)
    if not matches or not account.endswith(recipient["account"]):
        raise TransferError(f"Unexpected confirmation: {summary}")
    return summary


def authorize(code):
    if find("^AUTORIZAR CON DIGIPASS$"):
        tap_label("^AUTORIZAR CON DIGIPASS$")
    tap_label("^Digipass$")
    time.sleep(1.5)
    adb("shell", "input", "keyevent", *["KEYCODE_DEL"] * CLEAR_KEYS)
    type_text(code)
    back()
    wait_for("^" + "•" * len(code) + "$", timeout=5)
    tap_label("^AUTORIZAR$")


def result():
    deadline = time.monotonic() + RESULT_TIMEOUT
    while time.monotonic() < deadline:
        time.sleep(1)
        items = nodes()
        for pattern, ok in ((SUCCESS, True), (FAILURE, False)):
            node = find(pattern, items)
            if node:
                return ok, node.label()
    raise TransferError("Result screen not recognized; check Mi Banco.")


def prepare(alias, amount):
    recipient = find_recipient(alias)
    connect()
    pin = load_pin()
    wake()
    open_app(pin, "home")
    open_contact(recipient["name"])
    select_account(recipient["account"])
    enter_amount(amount)
    return confirmation(recipient, amount)


def send(code):
    connect()
    wake()
    if not find("(^AUTORIZAR CON DIGIPASS$|^Digipass$)"):
        raise TransferError("No prepared transfer on screen. Nothing was sent.")
    authorize(code)
    ok, message = result()
    adb("shell", "am", "force-stop", PACKAGE)
    if not ok:
        raise TransferError(message)
    return message
