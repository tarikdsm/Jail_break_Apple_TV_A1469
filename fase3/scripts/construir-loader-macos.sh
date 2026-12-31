#!/usr/bin/env bash
# Compila o carregador volátil para macOS com o lilirecovery fixado.
set -euo pipefail
base="$(cd "$(dirname "$0")/../.." && pwd -P)"
test "$(uname -s)" = Darwin
command -v clang >/dev/null
src="$base/.trabalho/fase3/fontes/checkm8_bootkit"
out="$base/fase3/saida/macos"
mkdir -p "$out"
clang -O2 -I"$src/lilirecovery" -I"$src/src/libbootkit" -I"$base/fase3/config" \
    "$base/fase3/scripts/a1469-loader.c" \
    "$src/src/libbootkit/protocol.c" \
    "$src/src/libbootkit/dfu.c" \
    "$src/src/libbootkit/log.c" \
    "$src/lilirecovery/lilirecovery.c" \
    -o "$out/a1469-loader" \
    -framework IOKit -framework CoreFoundation -framework Foundation
