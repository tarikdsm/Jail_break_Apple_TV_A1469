#!/usr/bin/env bash
set -euo pipefail
base="$(cd "$(dirname "$0")/../.." && pwd -P)"
boot="$base/fase5/boot"
out="$base/fase5/saida"
work="$base/.trabalho/fase5-pin-stage1"
mkdir -p "$out" "$work"

python3 -B "$base/fase5/scripts/gerar-registros.py" \
    --bundle "$base/fase2/saida/j33i/boot-bundle-s5l8947x-j33iap.bin" \
    --out "$out/registros-r2.bin" --manifest "$out/registros-r2.json" \
    --header "$out/stage1-config.h"

"${CC:-clang}" -std=c11 -O2 -Wall -Wextra -Werror -I"$boot" \
    "$boot/stage1-core.c" "$base/fase5/testes/stage1-core-test.c" \
    -o "$work/stage1-core-test"
"$work/stage1-core-test" "$out/registros-r2.bin" \
    "$base/fase2/saida/j33i/boot-bundle-s5l8947x-j33iap.bin"

xcrun -sdk iphoneos clang -arch armv7 -marm -mcpu=cortex-a9 \
    -miphoneos-version-min=8.0 -fno-stack-protector -nodefaultlibs \
    "$base/fase5/scripts/pin.c" "$base/fase5/config/libSystem-arm7.tbd" -o "$work/pin"
codesign --sign - --identifier pin-a1469 --entitlements "$base/fase5/config/tfp0.plist" --force "$work/pin"
mv "$work/pin" "$out/pin"

common=(-arch armv7 -marm -mcpu=cortex-a9 -mfloat-abi=soft -mfpu=none \
    -miphoneos-version-min=8.0 -ffreestanding -fno-builtin -fno-stack-protector \
    -fno-vectorize -fno-slp-vectorize -fno-unwind-tables \
    -fno-asynchronous-unwind-tables -O2 -I"$boot" -I"$out")
xcrun -sdk iphoneos clang "${common[@]}" -c "$boot/stage1-start.S" -o "$work/stage1-start.o"
xcrun -sdk iphoneos clang "${common[@]}" -c "$boot/stage1.c" -o "$work/stage1.o"
xcrun -sdk iphoneos clang "${common[@]}" -c "$boot/stage1-core.c" -o "$work/stage1-core.o"
xcrun -sdk iphoneos clang -arch armv7 -marm -miphoneos-version-min=8.0 -nostdlib -static \
    -Wl,-no_pie -Wl,-image_base,0x9f000000 -Wl,-e,_start \
    "$work/stage1-start.o" "$work/stage1.o" "$work/stage1-core.o" -o "$work/stage1.macho"
python3 - "$work/stage1.macho" <<'PY'
import re
import subprocess
import sys
text = subprocess.check_output(["otool", "-arch", "armv7", "-tvV", sys.argv[1]], text=True)
neon = re.findall(r"\bv[a-z0-9.]+", text)
if neon:
    raise SystemExit(f"instruções vetoriais no stage1: {sorted(set(neon))}")
print("STAGE1_SEM_NEON")
PY
start_addr="$(python3 - "$work/stage1.macho" <<'PY'
import subprocess
import sys
text = subprocess.check_output(["nm", "-n", sys.argv[1]], text=True)
print(next(line.split()[0] for line in text.splitlines() if line.endswith(" _start")), end="")
PY
)"
python3 -B "$base/fase5/scripts/achatar-macho.py" "$work/stage1.macho" "$out/stage1-r2.bin" \
    --base 0x9f000000 --entry "0x$start_addr"
python3 - "$work/stage1.macho" "$out/stage1-r2.bin" <<'PY'
import pathlib
import struct
import subprocess
import sys
symbols = subprocess.check_output(["nm", "-n", sys.argv[1]], text=True)
start = [line for line in symbols.splitlines() if line.endswith(" _start")]
if not start:
    raise SystemExit("símbolo _start ausente")
raw = pathlib.Path(sys.argv[2]).read_bytes()
entry = int(start[0].split()[0], 16)
expected = 0xEA000000 | ((entry - 0x9F000000 - 8) // 4)
if raw[:4] != struct.pack("<I", expected):
    raise SystemExit("branch de entrada divergente")
size = len(raw)
if size > 0x10000:
    raise SystemExit(f"stage1 excede 64 KiB: {size}")
frames = (
    bytes.fromhex("53 74 04 01 00 01 03 7c 06"),
    bytes.fromhex("53 74 04 03 00 01 02 81 4f"),
    bytes.fromhex("53 74 04 05 00 01 01 96 b5"),
)
def crc16(data):
    value = 0xffff
    for byte in data:
        value ^= byte << 8
        for _ in range(8):
            value = ((value << 1) ^ 0x1021) & 0xffff if value & 0x8000 else (value << 1) & 0xffff
    return value
for frame in frames:
    if raw.count(frame) != 1 or crc16(frame[:-2]) != int.from_bytes(frame[-2:], "big"):
        raise SystemExit("frame MCU ausente, duplicado ou com CRC divergente")
print("STAGE1_MCU_FRAMES_OK")
print(f"STAGE1_LAYOUT_OK _start={start[0].split()[0]} tamanho={size}")
PY
xcrun -sdk iphoneos clang -arch armv7 -marm -miphoneos-version-min=8.0 \
    -fno-stack-protector -nodefaultlibs -DA1469_LOAD_ADDRESS=0x9f000000 \
    "$base/fase5/scripts/kloader-a1469.c" \
    "$base/fase5/config/libSystem-arm7.tbd" \
    "$base/fase5/config/IOKit-arm7.tbd" \
    "$base/fase5/config/CoreFoundation-arm7.tbd" -o "$work/kloader-stage1"
codesign --sign - --identifier kloader-stage1 --entitlements "$base/fase5/config/tfp0.plist" --force "$work/kloader-stage1"
python3 - "$work/kloader-stage1" <<'PY'
import subprocess
import sys
text = subprocess.check_output(["otool", "-arch", "armv7", "-tvV", sys.argv[1]], text=True)
if "9f00" not in text.lower():
    raise SystemExit("endereco 0x9f000000 ausente do kloader-stage1")
print("KLOADER_STAGE1_ENDERECO_9F000000_CONFIRMADO")
PY
mv "$work/kloader-stage1" "$out/kloader-stage1"
shasum -a 256 "$out/registros-r2.bin" "$out/stage1-r2.bin" "$out/pin" "$out/kloader-stage1"
