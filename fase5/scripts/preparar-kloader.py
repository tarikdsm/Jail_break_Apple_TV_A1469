#!/usr/bin/env python3
"""Cria o kloader da rota de wake direto em 0x9f600000, sem acessar o aparelho."""
import argparse
import hashlib
from pathlib import Path

ORIGINAL_SHA256 = "e5a5625b758492930c5c51012731de20bb86c39fb5a78684b7485add40bdda33"
OLD = bytes.fromhex("c9f60070")
NEW = bytes.fromhex("c9f66070")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origem", type=Path)
    parser.add_argument("destino", type=Path)
    args = parser.parse_args()
    data = args.origem.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != ORIGINAL_SHA256:
        raise SystemExit(f"SHA-256 original divergente: {digest}")
    positions = []
    start = 0
    while True:
        index = data.find(OLD, start)
        if index < 0:
            break
        positions.append(index)
        start = index + 1
    if positions != [0xAB8A]:
        raise SystemExit(f"instrução esperada somente em 0xab8a; encontrada em {positions}")
    output = data[:0xAB8A] + NEW + data[0xAB8A + len(OLD):]
    args.destino.parent.mkdir(parents=True, exist_ok=True)
    args.destino.write_bytes(output)
    print(f"KLOADER_9F600000 sha256={hashlib.sha256(output).hexdigest()} offset=0xab8a")


if __name__ == "__main__":
    main()
