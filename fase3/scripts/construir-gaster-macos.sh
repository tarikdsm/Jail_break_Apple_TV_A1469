#!/usr/bin/env bash
# Compila o gaster para macOS com IOKit, sem dependências externas.
set -euo pipefail
base="$(cd "$(dirname "$0")/../.." && pwd -P)"
test "$(uname -s)" = Darwin
command -v xcrun >/dev/null
command -v make >/dev/null
src="$base/.trabalho/fase3/fontes/gaster"
out="$base/fase3/saida/macos"
mkdir -p "$out"
make -C "$src" macos
install -m 755 "$src/gaster" "$out/gaster"
