#!/usr/bin/env bash
# Empacota a entrada autorrelocável sem acessar a Apple TV ou alterar sua partida.
set -euo pipefail
base="$(cd "$(dirname "$0")/../.." && pwd -P)"
dtb="${1:-$base/fase2/saida/j33i/s5l8947x-j33iap.dtb}"
destino="${2:-$base/fase2/saida/j33i/boot-bundle-s5l8947x-j33iap.bin}"
source "$base/scripts/ambiente.sh"
commit=51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d
test "$(git -C "$PORT" rev-parse HEAD)" = "$commit"
test -s "$base/fase2/saida/j33i/zImage"
test -s "$dtb"
fdtget -t s "$dtb" / model >/dev/null
work="$base/.trabalho/fase2/empacotar-j33i"
mkdir -p "$work/out" "$(dirname "$destino")"
exec 9>"$work/.lock"
flock 9
# Trabalhar sobre uma cópia dos fontes públicos fixados, nunca sobre o clone.
git -C "$PORT" archive "$commit" scripts/build-bundle.sh scripts/boot logo.svg | tar -xf - -C "$work"
case "${BOOT_HDMI:-1}" in
    0)
        # A J33i virtual não implementa RGBOUT/HDMI. Nunca aplicar esta
        # variante ao artefato físico: ela só testa a transferência ao Linux.
        export BOOT_SPLASH=0
        python3 - "$work/scripts/boot/boot-loader.c" <<'PY'
from pathlib import Path
import sys
p = Path(sys.argv[1])
s = p.read_text()
replacements = {
    '#include "hdmi-boot.h"': '/* Laboratório sem RGBOUT/HDMI. */',
    '\thdmi_boot_init();': '\t/* Continuar diretamente ao Linux no laboratório. */',
}
for old, new in replacements.items():
    if s.count(old) != 1:
        raise SystemExit('Inicialização HDMI inesperada no carregador')
    s = s.replace(old, new)
p.write_text(s)
PY
        ;;
    1) ;;
    *) echo 'BOOT_HDMI precisa ser 0 ou 1' >&2; exit 2 ;;
esac
install -m 644 "$base/fase2/saida/j33i/zImage" "$work/out/zImage"
install -m 644 "$dtb" "$work/out/s5l8947x-j33iap.dtb"
bash "$work/scripts/build-bundle.sh"
install -m 644 "$work/out/boot-bundle-s5l8947x-j33iap.bin" "$destino"
sha256sum "$destino"
