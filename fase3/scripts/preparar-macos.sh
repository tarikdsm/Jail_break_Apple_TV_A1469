#!/usr/bin/env bash
# Prepara somente as ferramentas macOS necessárias; não acessa a Apple TV.
set -euo pipefail
base="$(cd "$(dirname "$0")/../.." && pwd -P)"
test "$(uname -s)" = Darwin
for cmd in clang make xcrun python3; do
    command -v "$cmd" >/dev/null || { echo "Ausente: $cmd. Instale Xcode Command Line Tools." >&2; exit 1; }
done
mkdir -p "$base/fase3/registros"
log="$base/fase3/registros/macos-preparacao-$(date -u +%Y%m%dT%H%M%SZ).log"
exec > >(tee "$log") 2>&1
printf 'Executor: Kimi K3.1 Pro; preparação macOS sem acesso USB.\n'
"$base/fase3/scripts/construir-gaster-macos.sh"
"$base/fase3/scripts/construir-loader-macos.sh"
"$base/fase3/scripts/verificar-macos.sh"
