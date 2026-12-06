import argparse
import os
import sys
from datetime import datetime

from client import PhoneClient, load_config  # type: ignore
from codes import extract  # type: ignore
from device import DeviceError, connect  # type: ignore
from pay import run_pay  # type: ignore
from transfer import money, prepare, send  # type: ignore

COLOR = sys.stdout.isatty() and "NO_COLOR" not in os.environ
BOLD = "1"
DIM = "2"
GREEN = "1;32"
YELLOW = "1;33"
CYAN = "1;36"
MAGENTA = "35"
RED = "1;31"


def paint(text, style):
    return f"\033[{style}m{text}\033[0m" if COLOR else text


def ago(milliseconds):
    seconds = int(datetime.now().timestamp() - milliseconds / 1000)
    for unit, size in (("d", 86400), ("h", 3600), ("min", 60)):
        if seconds >= size:
            return f"{seconds // size} {unit} ago"
    return "just now"


def stamp(milliseconds):
    return datetime.fromtimestamp(milliseconds / 1000).strftime("%d/%m/%Y %H:%M")


def show_latest(code):
    print(paint(code["service"], CYAN), paint(code["kind"], MAGENTA))
    if code["amount"] is not None:
        print("Amount ", paint(money(code["amount"]), YELLOW))
    if code["rut"]:
        print("RUT    ", paint(code["rut"], BOLD))
    print("Code   ", paint(code["code"], GREEN))
    print(paint(f"{stamp(code['date'])} ({ago(code['date'])})", DIM))


def show_rows(codes):
    for code in codes:
        amount = money(code["amount"]) if code["amount"] is not None else ""
        print(
            paint(f"{stamp(code['date']):<17}", DIM),
            paint(f"{code['service']:<16}", CYAN),
            paint(f"{code['kind']:<21}", MAGENTA),
            paint(f"{code['code']:<9}", GREEN),
            paint(f"{amount:>12}", YELLOW),
        )


def latest_per_type(codes):
    found = {}
    for code in codes:
        found.setdefault((code["service"], code["kind"]), code)
    return list(found.values())


def run_status(client, root):
    client.call("/ping")
    print(paint("●", GREEN), "Phone connected at", paint(client.host, BOLD))
    print()
    root.print_help()
    return 0


def run_code(client, args):
    codes = extract(client.messages(0, limit=100000))
    if args.service:
        wanted = args.service.lower()
        codes = [code for code in codes if wanted in code["service"].lower()]
    if not codes:
        print("No verification codes found.", file=sys.stderr)
        return 1
    show_latest(codes[0])
    print()
    show_rows(codes if args.all else latest_per_type(codes))
    return 0


def adb_command(action, done):
    try:
        action()
    except (OSError, DeviceError) as error:
        print(paint(str(error), RED), file=sys.stderr)
        return 1
    print(paint("●", GREEN), done())
    return 0


def pay():
    print("Opening Mi Banco QR scanner...", flush=True)
    return adb_command(
        run_pay, lambda: "Scanner ready. Point the phone at the QR code."
    )


def transfer(args):
    print(f"Preparing transfer of {money(args.amount)} to {args.recipient}...")
    try:
        print(paint(prepare(args.recipient, args.amount), YELLOW))
        if args.prepare:
            print("Ready. Authorize with: ph authorize CODE")
            return 0
        code = input("Digipass code (empty to cancel): ").strip()
        if not code:
            print("Cancelled. Nothing was sent.")
            return 1
        print(paint("●", GREEN), send(code))
    except (OSError, DeviceError) as error:
        print(paint(str(error), RED), file=sys.stderr)
        return 1
    return 0


def authorize(args):
    try:
        print(paint("●", GREEN), send(args.code))
    except (OSError, DeviceError) as error:
        print(paint(str(error), RED), file=sys.stderr)
        return 1
    return 0


def adb_connect():
    return adb_command(
        connect, lambda: f"adb connected to {os.environ['ANDROID_SERIAL']}"
    )


ADB_COMMANDS = {"pay": pay, "connect": adb_connect}


def parser():
    root = argparse.ArgumentParser(prog="ph", description="Phone command line tools.")
    commands = root.add_subparsers(dest="command", title="commands", metavar="COMMAND")
    code = commands.add_parser(
        "code",
        help="Latest verification code and the latest of each type (-a all).",
        description="Show verification codes received by SMS.",
    )
    code.add_argument("service", nargs="?", help="Filter by service, e.g. whatsapp.")
    code.add_argument("-a", "--all", action="store_true", help="List every code.")
    code.set_defaults(handler=run_code)
    commands.add_parser(
        "pay",
        help="Open Mi Banco and start scanning a QR code to pay (adb).",
        description="Unlock Mi Banco over adb and open the QR payment scanner.",
    )
    send_money = commands.add_parser(
        "transfer",
        help="Transfer money to a saved recipient with Mi Banco (adb).",
        description="Transfer pesos to a recipient from ~/.config/ph/config.json.",
    )
    send_money.add_argument("recipient", help="Recipient alias, e.g. mama.")
    send_money.add_argument("amount", type=int, help="Amount in pesos.")
    send_money.add_argument(
        "--prepare",
        action="store_true",
        help="Stop at the confirmation screen; finish with ph authorize.",
    )
    send_money.set_defaults(handler=transfer)
    approve = commands.add_parser(
        "authorize",
        help="Authorize the prepared transfer with a Digipass code (adb).",
        description="Enter the Digipass code for a transfer left by --prepare.",
    )
    approve.add_argument("code", help="Digipass code.")
    approve.set_defaults(handler=authorize)
    commands.add_parser(
        "connect",
        help="Connect adb over Wi-Fi (finds the wireless debugging port).",
        description="Connect adb to the phone over Wi-Fi.",
    )
    return root


def main():
    root = parser()
    args = root.parse_args()
    if args.command in ("transfer", "authorize"):
        return args.handler(args)
    if args.command in ADB_COMMANDS:
        return ADB_COMMANDS[args.command]()
    try:
        client = PhoneClient(load_config())
    except (OSError, ValueError):
        print(paint("Phone not paired. Run sms/install.sh.", RED), file=sys.stderr)
        return 1
    try:
        if args.command is None:
            return run_status(client, root)
        return args.handler(client, args)
    except OSError as error:
        reason = getattr(error, "reason", error)
        message = f"Phone not reachable at {client.host}: {reason}"
        print(paint(message, RED), file=sys.stderr)
        print("Check that it is on and on the same Wi-Fi.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
