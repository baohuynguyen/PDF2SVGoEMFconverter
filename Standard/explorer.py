"""Opt-in, per-user PDF context menu."""
import argparse
import subprocess
import sys
from pathlib import Path
import winreg as reg

KEY = r"Software\Classes\SystemFileAssociations\.pdf\shell\PDF2SVGoEMFconverter"
HIVE = reg.HKEY_CURRENT_USER
APP = Path(__file__).resolve().with_name("app.pyw")


def command():
    exe = Path(sys.executable).with_name("pythonw.exe")
    if not exe.is_file():
        exe = Path(sys.executable)
    return subprocess.list2cmdline([str(exe), "-B", str(APP)]) + ' "%1"'


def change(action):
    if action == "preview":
        print(KEY, command(), sep="\n")
        return
    try:
        with reg.OpenKey(HIVE, KEY) as key:
            if reg.QueryValueEx(key, "OwnerPath")[0] != str(APP):
                raise RuntimeError("Menu belongs to another installation.")
    except FileNotFoundError:
        try:
            with reg.OpenKey(HIVE, KEY):
                raise RuntimeError("Existing menu has no owner.")
        except FileNotFoundError:
            if action == "remove":
                return
    if action == "install":
        with reg.CreateKey(HIVE, KEY) as key:
            for name, value in [("OwnerPath", str(APP)), ("MUIVerb", "PDF to SVG / EMF..."),
                                ("MultiSelectModel", "Single")]:
                reg.SetValueEx(key, name, 0, reg.REG_SZ, value)
            reg.SetValue(key, "command", reg.REG_SZ, command())
    else:
        reg.DeleteKey(HIVE, KEY + r"\command")
        reg.DeleteKey(HIVE, KEY)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["install", "remove", "preview"], default="preview", nargs="?")
    change(parser.parse_args().action)
