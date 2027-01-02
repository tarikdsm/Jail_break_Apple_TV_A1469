#!/usr/bin/env python3
import argparse
import hashlib
import struct
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Extrai seções de um Mach-O armv7 em binário flat")
    parser.add_argument("origem", type=Path)
    parser.add_argument("destino", type=Path)
    parser.add_argument("--base", type=lambda value: int(value, 0), required=True)
    parser.add_argument("--entry", type=lambda value: int(value, 0), required=True)
    args = parser.parse_args()
    data = args.origem.read_bytes()
    if len(data) < 28 or struct.unpack_from("<I", data)[0] != 0xFEEDFACE:
        raise SystemExit("Mach-O 32 bits esperado")
    ncmds = struct.unpack_from("<I", data, 16)[0]
    offset = 28
    sections = []
    for _ in range(ncmds):
        cmd, cmdsize = struct.unpack_from("<II", data, offset)
        if cmd == 1:
            fields = struct.unpack_from("<II16sIIIIIIII", data, offset)
            nsects = fields[9]
            for i in range(nsects):
                pos = offset + 56 + i * 68
                sec = struct.unpack_from("<16s16sIIIIIIIII", data, pos)
                addr, size, fileoff, flags = sec[2], sec[3], sec[4], sec[8]
                if size and addr >= args.base:
                    sections.append((addr, size, fileoff, flags & 0xFF))
        offset += cmdsize
    if not sections:
        raise SystemExit("nenhuma seção acima da base")
    end = max(addr + size for addr, size, _, _ in sections)
    output = bytearray(end - args.base)
    for addr, size, fileoff, flags in sections:
        if flags not in (1, 12):
            if fileoff + size > len(data):
                raise SystemExit("seção fora do arquivo")
            output[addr - args.base:addr - args.base + size] = data[fileoff:fileoff + size]
    delta = args.entry - args.base - 8
    if delta < 0 or delta % 4 or delta // 4 > 0xFFFFFF:
        raise SystemExit("entry fora do alcance do branch")
    branch = 0xEA000000 | (delta // 4)
    output[:4] = struct.pack("<I", branch)
    args.destino.write_bytes(output)
    print(f"FLAT_OK base={args.base:#x} entry={args.entry:#x} branch={branch:#x} tamanho={len(output)} sha256={hashlib.sha256(output).hexdigest()}")


if __name__ == "__main__":
    main()
