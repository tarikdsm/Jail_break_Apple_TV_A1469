#!/usr/bin/env bash
# Reconstrução em diretório novo, usando somente a parte pública do material SSH.
# Fontes e pacotes previamente obtidos por scripts/fontes.sh e scripts/pacotes-fixos.py.
set -euo pipefail
base="$(cd "$(dirname "$0")/../.." && pwd -P)"
cd "$base"
mkdir -p .trabalho/fase2 fase2/registros
stamp="$(date -u +%Y%m%dT%H%M%SZ)"
tmp="$(mktemp -d "$base/.trabalho/fase2/limpo-XXXXXXXX")"
log="$base/fase2/registros/reproducao-$stamp"
finish() {
    rc=$?
    if [[ -d "$tmp/fase2/registros" ]]; then
        for item in "$tmp/fase2/registros/"*.log; do
            if [[ -f "$item" ]]; then cp "$item" "$log-$(basename "$item")"; fi
        done
    fi
    if ((rc == 0)); then
        rm -rf -- "$tmp"
    else
        echo "Falhou a reprodução, área de auditoria preservada em $tmp" >&2
    fi
}
trap finish EXIT
echo "$log.log"
exec >"$log.log" 2>&1
date -u
echo "Área limpa $tmp"
for p in saida fase2/saida/{bancada,j33i,virtual}; do
    (cd "$p" && sha256sum -c SHA256SUMS)
done
mkdir -p "$tmp/fase2" "$tmp/.trabalho/fontes" "$tmp/.trabalho/chaves"
cp -a config scripts sistema referencias saida "$tmp/"
cp -a fase2/{config,scripts,sistema,testes} "$tmp/fase2/"
for item in velliangiri linux-7.3.11.tar.xz; do
    test -e "$base/.trabalho/fontes/$item"
    ln -s "$base/.trabalho/fontes/$item" "$tmp/.trabalho/fontes/$item"
done
# Extrair de novo os binários armhf e de compilação, sem reaproveitar objetos.
"$tmp/scripts/pacotes-fixos.py" --cache "$base/.trabalho/pacotes" --offline
python3 - "$tmp/.trabalho/chaves/cliente.pub" <<'PY'
import lzma, re, sys
from pathlib import Path
z = Path('fase2/saida/j33i/zImage').read_bytes()
stream = z.index(b'\xfd7zXZ\x00\x00\x01')
xz = lzma.LZMADecompressor(memlimit=256<<20)
data = xz.decompress(z[stream:], max_length=64<<20)
pub = re.findall(rb'ssh-ed25519 [A-Za-z0-9+/=]+ diagnostico-a1469\n', data)
if not xz.eof or len(pub) != 1 or b'PRIVATE KEY-----' in data:
    raise ValueError('Material de diagnóstico inesperado')
Path(sys.argv[1]).write_bytes(pub[0])
PY
cd "$tmp"
export PYTHONDONTWRITEBYTECODE=1 JOBS="${JOBS:-5}"
pids=()
for p in j33i bancada; do
    ./fase2/scripts/construir.sh "$p" &
    pids+=("$!")
done
failure=0
for pid in "${pids[@]}"; do wait "$pid" || failure=1; done
if (( failure )); then echo 'Falhou ao compilar. Consulte os logs individuais.'; exit 1; fi
./fase2/scripts/arvore-lab.sh
diff -qr "$base/fase2/saida" "$tmp/fase2/saida"
for p in fase2/saida/*/*; do
    cmp "$p" "$base/$p"
    echo "Idêntico $p"
done
echo 'Reconstrução limpa conferida. Imagens, pacote de partida, configurações e DTBs recompilados em árvore independente.'
date -u
