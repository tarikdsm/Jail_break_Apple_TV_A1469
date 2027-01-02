#!/usr/bin/env bash
set -euo pipefail
base="$(cd "$(dirname "$0")/../.." && pwd -P)"
out="$base/fase5/saida/tfp0-probe"
tmp="$out.tmp.$$"
trap 'rm -f "$tmp"' EXIT

xcrun -sdk iphoneos clang -arch armv7 -marm -miphoneos-version-min=8.0 \
    -fno-stack-protector -nodefaultlibs \
    "$base/fase5/scripts/tfp0-probe.c" "$base/fase5/config/libSystem-arm7.tbd" -o "$tmp"
file "$tmp"
codesign --sign - --identifier tfp0-probe --entitlements "$base/fase5/config/tfp0.plist" --force "$tmp"
codesign -dv --entitlements :- "$tmp"
mv "$tmp" "$out"
shasum -a 256 "$out"
trap - EXIT
