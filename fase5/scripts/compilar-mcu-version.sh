#!/usr/bin/env bash
set -euo pipefail
base="$(cd "$(dirname "$0")/../.." && pwd -P)"
out="$base/fase5/saida/mcu-version"
tmp="$out.tmp.$$"
trap 'rm -f "$tmp"' EXIT

xcrun -sdk iphoneos clang -arch armv7 -marm -miphoneos-version-min=8.0 \
    -fno-stack-protector -nodefaultlibs \
    "$base/fase5/scripts/mcu-version.c" "$base/fase5/config/libSystem-arm7.tbd" -o "$tmp"
file "$tmp"
codesign --sign - --identifier mcu-version --entitlements "$base/fase5/config/tfp0.plist" --force "$tmp"
mv "$tmp" "$out"
shasum -a 256 "$out"
trap - EXIT
