#!/usr/bin/env bash
# Confere artefatos e ambiente antes de abrir a unidade USB.
set -euo pipefail
base="$(cd "$(dirname "$0")/../.." && pwd -P)"
test "$(uname -s)" = Darwin
for cmd in clang make xcrun python3; do command -v "$cmd" >/dev/null; done
for file in \
    "$base/fase3/saida/macos/gaster" \
    "$base/fase3/saida/macos/a1469-loader" \
    "$base/fase3/saida/sonda-thumb.bin" \
    "$base/fase2/saida/j33i/boot-bundle-s5l8947x-j33iap.bin"; do
    test -s "$file" || { echo "Artefato ausente: $file" >&2; exit 1; }
done
test "$(stat -f %z "$base/fase3/saida/sonda-thumb.bin")" = 14
test "$(stat -f %z "$base/fase2/saida/j33i/boot-bundle-s5l8947x-j33iap.bin")" = 4630176
shasum -a 256 "$base/fase3/saida/sonda-thumb.bin" "$base/fase2/saida/j33i/boot-bundle-s5l8947x-j33iap.bin"
printf 'MACOS_PRONTO: gaster, loader, sonda e bundle disponíveis. Nenhum dispositivo aberto.\n'
