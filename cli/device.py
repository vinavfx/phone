import asyncio
import os
import subprocess
import time

from client import PhoneClient, load_config  # type: ignore

LEGACY_PORT = 5555
SCAN_PORTS = range(32768, 61000)
SKIP_PORTS = {8765}
SCAN_LIMIT = 100
SCAN_TIMEOUT = 1
READY_ATTEMPTS = 10


class DeviceError(Exception):
    pass


def adb(*args):
    result = subprocess.run(["adb", *args], capture_output=True)
    if result.returncode != 0:
        raise DeviceError(result.stderr.decode().strip() or "adb failed")
    return result.stdout


def connected():
    lines = adb("devices").decode().split("\n")[1:]
    serials = [line.split("\t")[0] for line in lines if line.endswith("\tdevice")]
    if serials:
        os.environ["ANDROID_SERIAL"] = serials[0]
    return bool(serials)


def attach(address):
    subprocess.run(["adb", "disconnect", address], capture_output=True)
    try:
        adb("connect", address)
    except DeviceError:
        return False
    return connected()


def wait_ready(address):
    for _ in range(READY_ATTEMPTS):
        time.sleep(1.5)
        try:
            adb("-s", address, "shell", "true")
            return True
        except DeviceError:
            continue
    return False


async def probe(host, port, limit):
    async with limit:
        try:
            opening = asyncio.open_connection(host, port)
            _, writer = await asyncio.wait_for(opening, SCAN_TIMEOUT)
        except (OSError, asyncio.TimeoutError):
            return None
        writer.close()
        return port


async def scan(host):
    limit = asyncio.Semaphore(SCAN_LIMIT)
    ports = [port for port in SCAN_PORTS if port not in SKIP_PORTS]
    found = await asyncio.gather(*(probe(host, port, limit) for port in ports))
    return [port for port in found if port]


def attach_wireless_debugging(host):
    for port in asyncio.run(scan(host)):
        if attach(f"{host}:{port}"):
            adb("tcpip", str(LEGACY_PORT))
            time.sleep(2)
            if attach(f"{host}:{LEGACY_PORT}"):
                adb("disconnect", f"{host}:{port}")
                return wait_ready(f"{host}:{LEGACY_PORT}")
            return attach(f"{host}:{port}")
    return False


def enable_wireless_debugging(client):
    try:
        client.enable_adb()
    except OSError as error:
        raise DeviceError(f"SMS Sync could not enable wireless debugging: {error}")
    time.sleep(2)


def connect():
    if connected():
        return os.environ["ANDROID_SERIAL"]
    client = PhoneClient(load_config())
    if not client.probe(client.host):
        client.relocate()
    host = client.host
    if attach(f"{host}:{LEGACY_PORT}"):
        return os.environ["ANDROID_SERIAL"]
    enable_wireless_debugging(client)
    if attach_wireless_debugging(host):
        return os.environ["ANDROID_SERIAL"]
    raise DeviceError(
        f"Phone not reachable over adb at {host}. "
        "Check that it is on the same Wi-Fi and SMS Sync is running."
    )
