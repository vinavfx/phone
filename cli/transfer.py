import json
import re
import time

from device import DeviceError, adb, connect  # type: ignore
from pay import CONFIG, PACKAGE, load_pin, open_app, wake  # type: ignore
from screen import back, find, nodes, press, tap, tap_label, type_text  # type: ignore
from screen import wait_for  # type: ignore

RESULT_TIMEOUT = 60
SUCCESS = r"^Transferencia exitosa$"
FAILURE = r"(incorrect|inválid|rechaz|no (se )?pudo|error|expirad|bloquead)"
BUTTON = re.compile(r"^(Botón .*|[A-ZÁÉÍÓÚÑ ]+)$")
MIPASS_PACKAGE = "cl.bancochile.mi_pass2"
MIPASS_NOTICES = r"^(CONTINUAR|No permitir)$"
MIPASS_PROMPTS = r"^(CONTINUAR|No permitir|Ingresar Clave Mi Pass\.)$"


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
    if keyboard_shown():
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


def load_mipass_pin():
    pin = json.loads(CONFIG.read_text()).get("mipass_pin")
    if not pin:
        raise TransferError(f"No mipass_pin configured in {CONFIG}.")
    return pin


def keyboard_shown():
    return b"mInputShown=true" in adb("shell", "dumpsys", "input_method")


def open_mipass_prompt():
    tap_label("^AUTORIZAR CON MI PASS$")
    while True:
        prompt = wait_for(MIPASS_PROMPTS).label()
        if prompt == "Ingresar Clave Mi Pass.":
            return
        tap_label(f"^{prompt}$")
        time.sleep(1)


def authorize(pin):
    open_mipass_prompt()
    tap_label(r"^Ingresar Clave Mi Pass\.$")
    time.sleep(1)
    type_text(pin)
    wait_for("^" + "•" * len(pin) + "$", timeout=5)
    if keyboard_shown():
        back()
        time.sleep(1)
    press(wait_for("^Botón Autorizar$").center)


def result():
    deadline = time.monotonic() + RESULT_TIMEOUT
    while time.monotonic() < deadline:
        time.sleep(1)
        items = nodes()
        notice = find(MIPASS_NOTICES, items)
        if notice:
            tap(notice.center)
            time.sleep(1)
            press(wait_for("^Botón Autorizar$").center)
            continue
        items = [node for node in items if not BUTTON.match(node.label())]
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


def send():
    authorize(load_mipass_pin())
    ok, message = result()
    adb("shell", "am", "force-stop", PACKAGE)
    adb("shell", "am", "force-stop", MIPASS_PACKAGE)
    if not ok:
        raise TransferError(message)
    return message
