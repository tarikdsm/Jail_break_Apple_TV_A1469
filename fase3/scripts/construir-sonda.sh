#!/usr/bin/env bash
# Compila somente a sonda Thumb; não acessa a Apple TV.
set -euo pipefail
base="$(cd "$(dirname "$0")/../.." && pwd -P)"
source "$base/scripts/ambiente.sh"
out="$base/fase3/saida"
work="$base/.trabalho/fase3/sonda"
mkdir -p "$out" "$work"
arm-linux-gnueabihf-gcc -march=armv7-a -mthumb -mfloat-abi=soft -ffreestanding -fno-builtin \
    -fno-stack-protector -c -o "$work/sonda.o" "$base/fase3/config/sonda-thumb.S"
arm-linux-gnueabihf-ld -z noexecstack -T "$base/fase3/config/sonda.ld" \
    -o "$work/sonda.elf" "$work/sonda.o"
arm-linux-gnueabihf-objcopy -O binary "$work/sonda.elf" "$out/sonda-thumb.bin"
arm-linux-gnueabihf-objdump -d "$work/sonda.elf" > "$out/sonda-thumb.objdump.txt"
test "$(stat -c %s "$out/sonda-thumb.bin")" = 14
(cd "$out" && sha256sum sonda-thumb.bin sonda-thumb.objdump.txt > SHA256SUMS && sha256sum -c SHA256SUMS)
