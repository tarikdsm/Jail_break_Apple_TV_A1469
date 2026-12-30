#!/usr/bin/env bash
# Conferência funcional do QEMU em pasta nova. Sem recompilar ou acessar a Apple TV.
set -euo pipefail
base="$(cd "$(dirname "$0")/../.." && pwd -P)"
cd "$base"
f="$base/fase2"
test -f .trabalho/fase2/qemu/cache/noble.InRelease
stamp="$(date -u +%Y%m%dT%H%M%SZ)"
id="emulador-limpo-$stamp"
tmp="$(mktemp -d "$base/.trabalho/fase2/qemu-limpo-XXXXXXXX")"
end() {
    rc=$?
    for name in "$tmp/fase2/registros/"*; do
        test -f "$name" || continue
        cp "$name" "$f/registros/$id-$(basename "$name")"
    done
    if ((rc==0)); then
        rm -rf -- "$tmp"
    else
        echo "Reprodução interrompida. Área local preservada em $tmp" >&2
    fi
}
trap end EXIT
echo "$f/registros/$id.log"
exec >"$f/registros/$id.log" 2>&1
date -u
mkdir -p "$tmp/fase2/registros" "$tmp/.trabalho/fase2/qemu"
cp -a fase2/{config,scripts,emulador,testes} "$tmp/fase2/"
cp -a .trabalho/fase2/qemu/cache "$tmp/.trabalho/fase2/qemu/"
ln -s "$base/.trabalho/host" "$tmp/.trabalho/host"
cd "$tmp"
./fase2/scripts/fonte-qemu.py
./fase2/scripts/compilar-emulador.sh
python3 fase2/testes/qtest.py --ram-mib 496 --fe-loopback --fe-lost-irq
for file in j33i-lab.c s5l-fe-lab.c s5l-fe-lab.h; do
    cmp "fase2/emulador/$file" ".trabalho/fase2/qemu/src/hw/arm/$file"
done
echo 'Modelo compilado desde o tarball e novamente testado em diretório separado.'
date -u
