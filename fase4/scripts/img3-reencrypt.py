#!/usr/bin/env python3
"""Recriptografa um payload IMG3 patchado, preservando container, KBAG e padding.

Uso exclusivo no preparo de estagios volateis de boot. Nao executa restore nem
escreve no aparelho. Requer pycryptodome.
"""
import argparse
import hashlib
import struct
from pathlib import Path

from Crypto.Cipher import AES

HEADER = 20


def tags(data: bytes):
    if data[:4] != b"3gmI":
        raise ValueError("template nao e IMG3")
    offset = HEADER
    while offset + 12 <= len(data):
        tag, total, length = struct.unpack_from("<4sII", data, offset)
        if total < 12 or offset + total > len(data):
            raise ValueError(f"tag IMG3 invalida em {offset:#x}")
        yield offset, tag, total, length
        offset += total
    if offset != len(data):
        raise ValueError("bytes residuais fora das tags IMG3")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("template", type=Path)
    parser.add_argument("patched", type=Path)
    parser.add_argument("iv")
    parser.add_argument("key")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    original = args.template.read_bytes()
    patched = args.patched.read_bytes()
    found = [entry for entry in tags(original) if entry[1] == b"ATAD"]
    if len(found) != 1:
        raise ValueError("template precisa ter exatamente uma tag DATA")
    offset, _tag, total, plain_length = found[0]
    cipher_length = total - 12
    if cipher_length % 16 or len(patched) != plain_length:
        raise ValueError("tamanho do payload patchado diverge do plaintext original")

    cipher = original[offset + 12:offset + 12 + cipher_length]
    iv, key = bytes.fromhex(args.iv), bytes.fromhex(args.key)
    padded_plain = bytearray(AES.new(key, AES.MODE_CBC, iv).decrypt(cipher))
    padded_plain[:plain_length] = patched
    encrypted = AES.new(key, AES.MODE_CBC, iv).encrypt(bytes(padded_plain))

    output = bytearray(original)
    output[offset + 12:offset + 12 + cipher_length] = encrypted
    if len(output) != len(original):
        raise ValueError("tamanho do container mudou")
    check = AES.new(key, AES.MODE_CBC, iv).decrypt(encrypted)
    if check[:plain_length] != patched or check[plain_length:] != padded_plain[plain_length:]:
        raise ValueError("verificacao da recriptografia falhou")

    args.output.write_bytes(output)
    print(f"wrote {args.output} ({len(output)} bytes)")
    print(f"sha256 {hashlib.sha256(output).hexdigest()}")


if __name__ == "__main__":
    main()
