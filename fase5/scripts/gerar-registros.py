#!/usr/bin/env python3
import argparse
import hashlib
import json
import struct
import zlib
from pathlib import Path

MAGIC = b"A1469LR1"
PAGE = 4096
HEADER = 32
PAYLOAD = PAGE - HEADER


def main():
    parser = argparse.ArgumentParser(description="Gera registros de 4 KiB para pin/stage1")
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--header", type=Path, required=True)
    args = parser.parse_args()

    bundle = args.bundle.read_bytes()
    digest = hashlib.sha256(bundle).digest()
    build_id = digest[:8]
    total = (len(bundle) + PAYLOAD - 1) // PAYLOAD
    output = bytearray()
    for index in range(total):
        payload = bundle[index * PAYLOAD:(index + 1) * PAYLOAD]
        header = struct.pack("<8s8sIIII", MAGIC, build_id, index, len(payload),
                             zlib.crc32(payload) & 0xFFFFFFFF, total)
        output += header + payload + bytes(PAGE - len(header) - len(payload))

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    args.header.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(output)
    manifest = {
        "bundle": args.bundle.name,
        "sha256_bundle": digest.hex(),
        "build_id": build_id.hex(),
        "magic_hex": MAGIC.hex(),
        "record_size": PAGE,
        "header_size": HEADER,
        "payload_size": PAYLOAD,
        "records": total,
        "bundle_size": len(bundle),
        "bundle_crc32": f"{zlib.crc32(bundle) & 0xFFFFFFFF:08x}",
        "records_size": len(output),
        "sha256_records": hashlib.sha256(output).hexdigest(),
    }
    args.manifest.write_text(json.dumps(manifest, indent=2) + "\n")
    values = lambda data: ", ".join(f"0x{x:02x}" for x in data)
    args.header.write_text(
        "static const struct stage1_config stage1_generated_config = {\n"
        f"    .magic = {{{values(MAGIC)}}},\n"
        f"    .build_id = {{{values(build_id)}}},\n"
        f"    .records = {total}U,\n"
        f"    .bundle_size = {len(bundle)}U,\n"
        f"    .bundle_crc32 = 0x{zlib.crc32(bundle) & 0xFFFFFFFF:08x}U,\n"
        "};\n")
    print(json.dumps(manifest, ensure_ascii=False))


if __name__ == "__main__":
    main()
