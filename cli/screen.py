import re
import time
import xml.etree.ElementTree as ElementTree

from device import DeviceError, adb  # type: ignore

DUMP_PATH = "/sdcard/ph_ui.xml"
BOUNDS = re.compile(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]")


class Node:
    def __init__(self, element):
        self.text = element.get("text", "")
        self.desc = element.get("content-desc", "")
        left, top, right, bottom = map(int, BOUNDS.findall(element.get("bounds"))[0])
        self.center = ((left + right) // 2, (top + bottom) // 2)

    def label(self):
        return self.text or self.desc


def nodes():
    adb("shell", "uiautomator", "dump", DUMP_PATH)
    root = ElementTree.fromstring(adb("shell", "cat", DUMP_PATH))
    return [Node(element) for element in root.iter("node")]


def find(pattern, items=None):
    regex = re.compile(pattern, re.IGNORECASE)
    for node in items if items is not None else nodes():
        if node.label() and regex.search(node.label()):
            return node
    return None


def tap(point):
    adb("shell", "input", "tap", str(point[0]), str(point[1]))


def press(point):
    x, y = str(point[0]), str(point[1])
    adb("shell", "input", "swipe", x, y, x, y, "150")


def tap_label(pattern):
    node = wait_for(pattern)
    tap(node.center)
    return node


def wait_for(pattern, timeout=20):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        node = find(pattern)
        if node:
            return node
        time.sleep(0.5)
    raise DeviceError(f"Screen element not found: {pattern}")


def type_text(text):
    adb("shell", "input", "text", text.replace(" ", "%s"))


def back():
    adb("shell", "input", "keyevent", "KEYCODE_BACK")
