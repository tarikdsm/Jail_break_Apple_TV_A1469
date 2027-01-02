#!/usr/bin/env bash
set -euo pipefail
base="$(cd "$(dirname "$0")/../.." && pwd -P)"
out="$base/fase5/saida/kloader-a1469"
tmp="$out.tmp.$$"
trap 'rm -f "$tmp"' EXIT

xcrun -sdk iphoneos clang -arch armv7 -marm -miphoneos-version-min=8.0 \
    -fno-stack-protector -Wall -Wextra -nodefaultlibs \
    "$base/fase5/scripts/kloader-a1469.c" \
    "$base/fase5/config/libSystem-arm7.tbd" \
    "$base/fase5/config/IOKit-arm7.tbd" \
    "$base/fase5/config/CoreFoundation-arm7.tbd" -o "$tmp"
file "$tmp"
codesign --sign - --identifier kloader-a1469 --entitlements "$base/fase5/config/tfp0.plist" --force "$tmp"
python3 - "$tmp" <<'PY'
import subprocess
import sys
text = subprocess.check_output(["otool", "-arch", "armv7", "-tvV", sys.argv[1]], text=True)
if "9f80" not in text.lower():
    raise SystemExit("endereco 0x9f800000 ausente do kloader")
print("KLOADER_ENDERECO_9F800000_CONFIRMADO")
PY
mv "$tmp" "$out"
shasum -a 256 "$out"
trap - EXIT
