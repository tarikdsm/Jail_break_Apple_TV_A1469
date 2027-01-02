#!/usr/bin/env python3
"""Cria um kloader com endereço de wake configurável, sem acessar o aparelho."""
import argparse
import hashlib
from pathlib import Path

ORIGINAL_SHA256 = "e5a5625b758492930c5c51012731de20bb86c39fb5a78684b7485add40bdda33"
OLD = bytes.fromhex("c9f60070")
NEW = bytes.fromhex("c9f66070")


def movt_r0(endereco):
    imm = (endereco >> 16) & 0xFFFF
    half1 = 0xF6C0 | (imm >> 12) | ((imm >> 11) & 1) << 10
    half2 = ((imm >> 8) & 7) << 12 | (imm & 0xFF)
    return half1.to_bytes(2, "little") + half2.to_bytes(2, "little")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origem", type=Path)
    parser.add_argument("destino", type=Path)
    parser.add_argument("--endereco", type=lambda value: int(value, 0), default=0x9F600000)
    args = parser.parse_args()
    if args.endereco <= 0 or args.endereco & 0xFFFF:
        raise SystemExit("o endereço precisa ser alinhado a 64 KiB")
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
    new = NEW if args.endereco == 0x9F600000 else movt_r0(args.endereco)
    output = data[:0xAB8A] + new + data[0xAB8A + len(OLD):]
    args.destino.parent.mkdir(parents=True, exist_ok=True)
    args.destino.write_bytes(output)
    print(f"KLOADER_{args.endereco:X} sha256={hashlib.sha256(output).hexdigest()} offset=0xab8a")


if __name__ == "__main__":
    main()
