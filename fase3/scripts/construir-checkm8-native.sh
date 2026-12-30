#!/usr/bin/env bash
# Compila o checkm8 nativo e confere o payload, sem acessar USB.
set -euo pipefail
base="$(cd "$(dirname "$0")/../.." && pwd -P)"
out="$base/fase3/saida"
mkdir -p "$out"
test "$(stat -c %s "$out/checkm8-payload-8947-678.bin")" = 678
test "$(sha256sum "$out/checkm8-payload-8947.bin" | cut -d' ' -f1)" = 30cbad92942a073778b56abe12a27e0b51817550795ac0653f53111e79a8b1e7
test "$(sha256sum "$out/checkm8-payload-8947-678.bin" | cut -d' ' -f1)" = 721bee6d686e26d827019b57789be97cfb6934b28fd5606b35f7755986844426
gcc -std=c11 -D_DEFAULT_SOURCE -Wall -Wextra -Werror -O2 \
    -I"$base/.trabalho/fase3/libusb/usr/include/libusb-1.0" \
    -o "$out/checkm8-native" "$base/fase3/scripts/checkm8-native.c" \
    -Wl,-l:libusb-1.0.so.0
(cd "$out" && sha256sum sonda-thumb.bin sonda-thumb.objdump.txt checkm8-payload-8947.bin checkm8-payload-8947-678.bin checkm8-native > SHA256SUMS && sha256sum -c SHA256SUMS)
