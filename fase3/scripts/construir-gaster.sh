#!/usr/bin/env bash
# Compila o gaster no commit fixado, sem instalar dependências globalmente.
set -euo pipefail
base="$(cd "$(dirname "$0")/../.." && pwd -P)"
src="$base/.trabalho/fase3/fontes/gaster"
out="$base/fase3/saida"
for name in payload_A9 payload_notA9 payload_notA9_armv7 payload_handle_checkm8_request payload_handle_checkm8_request_armv7; do
    (cd "$src" && xxd -iC "$name.bin" "$name.h")
done
gcc -Wall -Wextra -Wpedantic -Os -DHAVE_LIBUSB \
    -I"$base/.trabalho/fase3/libusb/usr/include" \
    -I"$base/.trabalho/fase3/libusb/usr/include/libusb-1.0" \
    -I"$base/.trabalho/fase3/libssl/usr/include" \
    -I"$base/.trabalho/fase3/libssl/usr/include/x86_64-linux-gnu" \
    "$src/gaster.c" "$src/lzfse.c" -o "$out/gaster" \
    -Wl,-l:libusb-1.0.so.0 -Wl,-l:libcrypto.so.3
(cd "$out" && sha256sum sonda-thumb.bin sonda-thumb.objdump.txt checkm8-payload-8947.bin checkm8-payload-8947-678.bin checkm8-native gaster > SHA256SUMS && sha256sum -c SHA256SUMS)
