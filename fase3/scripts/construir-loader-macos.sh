#!/usr/bin/env bash
# Compila o carregador volátil para macOS com o lilirecovery fixado.
set -euo pipefail
base="$(cd "$(dirname "$0")/../.." && pwd -P)"
test "$(uname -s)" = Darwin
command -v clang >/dev/null
src="$base/.trabalho/fase3/fontes/checkm8_bootkit"
out="$base/fase3/saida/macos"
work="$base/.trabalho/fase3/sonda-macos"
mkdir -p "$out" "$work"
arm-none-eabi-as -mcpu=cortex-a9 -o "$work/plataforma-trampoline.o" \
    "$base/fase3/config/plataforma-trampoline-thumb.S"
arm-none-eabi-objcopy -O binary "$work/plataforma-trampoline.o" "$work/plataforma-trampoline.bin"
python3 -B -c 'from pathlib import Path; import sys; data=Path(sys.argv[1]).read_bytes(); Path(sys.argv[2]).write_bytes(data[:14])' \
    "$work/plataforma-trampoline.bin" "$base/fase3/saida/plataforma-trampoline.bin"
arm-none-eabi-objdump -d "$work/plataforma-trampoline.o" > "$base/fase3/saida/plataforma-trampoline.objdump.txt"
clang -O2 -I"$src/lilirecovery" -I"$src/src/libbootkit" -I"$base/fase3/config" \
    "$base/fase3/scripts/a1469-loader.c" \
    "$src/src/libbootkit/protocol.c" \
    "$src/src/libbootkit/dfu.c" \
    "$src/src/libbootkit/log.c" \
    "$src/lilirecovery/lilirecovery.c" \
    -o "$out/a1469-loader" \
    -framework IOKit -framework CoreFoundation -framework Foundation
