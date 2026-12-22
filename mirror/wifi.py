import asyncio
import subprocess
import time

from client import PhoneClient, load_config  # type: ignore

ADB_PORT = 5555
SCAN_PORTS = range(32768, 61000)
SCAN_LIMIT = 100
SCAN_TIMEOUT = 1
REPLY_TIMEOUT = 5
CONNECT_ATTEMPTS = 3


class WifiError(Exception):
    pass


def adb(*args):
    try:
        return subprocess.run(
            ["adb", *args], capture_output=True, text=True, timeout=REPLY_TIMEOUT
        )
    except subprocess.TimeoutExpired as error:
        return subprocess.CompletedProcess(error.cmd, 1, "", "adb timed out")


def responds(address):
    return adb("-s", address, "shell", "true").returncode == 0


def attach(address):
    if responds(address):
        return True
    adb("disconnect", address)
    adb("connect", address)
    return responds(address)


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
    found = await asyncio.gather(*(probe(host, port, limit) for port in SCAN_PORTS))
    return [port for port in found if port]


def enable_wireless_debugging(client):
    try:
        client.enable_adb()
    except OSError as error:
        raise WifiError(f"SMS Sync could not enable wireless debugging: {error}")
    time.sleep(2)


def find_address(client):
    host = client.host
    legacy = f"{host}:{ADB_PORT}"
    if attach(legacy):
        return legacy
    enable_wireless_debugging(client)
    for port in asyncio.run(scan(host)):
        address = f"{host}:{port}"
        if attach(address):
            return address
    return None


def connect_wifi():
    client = PhoneClient(load_config())
    if not client.probe(client.host):
        client.relocate()
    for _ in range(CONNECT_ATTEMPTS):
        address = find_address(client)
        if address:
            return address
        time.sleep(1)
    raise WifiError(
        f"Phone not reachable over Wi-Fi at {client.host}. "
        "Check that it is on the same network and SMS Sync is running."
    )
