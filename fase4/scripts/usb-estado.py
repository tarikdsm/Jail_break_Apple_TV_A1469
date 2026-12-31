#!/usr/bin/env python3
"""Mostra o estado Apple no IOUSB sem ECID, NONC ou identificadores individuais."""
import argparse
import json
import plistlib
import re
import subprocess
import time


def snapshot():
    raw = subprocess.check_output(["ioreg", "-p", "IOUSB", "-a", "-l", "-w0"])
    root = plistlib.loads(raw)
    found = []

    def field(serial, name):
        match = re.search(rf"(?:^| ){re.escape(name)}:([^ ]+)", serial)
        return match.group(1) if match else None

    def walk(node):
        if isinstance(node, list):
            for item in node:
                walk(item)
        elif isinstance(node, dict):
            if node.get("idVendor") == 0x05AC:
                serial = node.get("kUSBSerialNumberString", "")
                srtg = field(serial, "SRTG")
                pwnd = field(serial, "PWND")
                found.append({
                    "nome": node.get("USB Product Name"),
                    "produto": f"05ac:{node.get('idProduct', 0):04x}",
                    "cpid": field(serial, "CPID"),
                    "bdid": field(serial, "BDID"),
                    "srtg": srtg.strip("[]") if srtg else None,
                    "pwnd": pwnd.strip("[]") if pwnd else None,
                })
            walk(node.get("IORegistryEntryChildren", []))

    walk(root)
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--esperar-srtg", metavar="VERSAO", help="Aguardar até 30 s pelo SRTG informado")
    args = parser.parse_args()
    for attempt in range(30 if args.esperar_srtg else 1):
        devices = snapshot()
        print(json.dumps(devices, ensure_ascii=False), flush=True)
        if args.esperar_srtg and any(item["srtg"] == args.esperar_srtg for item in devices):
            return 0
        if args.esperar_srtg and attempt < 29:
            time.sleep(1)
    return 1 if args.esperar_srtg or not devices else 0


if __name__ == "__main__":
    raise SystemExit(main())
