#!/usr/bin/env bash
# Reconstrói e compara. Não escreve na saída original e não usa a Apple TV.
set -euo pipefail
cd "$(dirname "$0")/.."
base=$PWD
mkdir -p .trabalho registros
nome="reconstrucao-$(date -u +%Y%m%dT%H%M%SZ)"
temp="$(mktemp -d "$base/.trabalho/reconstrucao-XXXXXXXX")"
fim() {
    rc=$?
    for log in configurar kconfig; do
        if [[ -f "$temp/registros/$log.log" ]]; then
            cp "$temp/registros/$log.log" "registros/$nome-$log.log"
        fi
    done
    if ((rc == 0)); then
        rm -rf -- "$temp"
    else
        echo "A reprodução falhou. Área de diagnóstico preservada em $temp" >&2
    fi
}
trap fim EXIT
(
    date -u
    echo 'Verificação da saída de referência'
    (cd saida && sha256sum -c SHA256SUMS)
    cp -a scripts config sistema "$temp/"
    mkdir -p "$temp/.trabalho/fontes" "$temp/registros"
    for name in linux-7.3.11.tar.xz velliangiri; do
        test -e "$base/.trabalho/fontes/$name"
        ln -s "$base/.trabalho/fontes/$name" "$temp/.trabalho/fontes/$name"
    done
    for kit in ferramentas:host ubuntu-armhf:armhf; do
        lista="$base/referencias/${kit%:*}.sha256"
        destino="$temp/.trabalho/${kit#*:}"
        mkdir -p "$destino"
        (cd .trabalho/pacotes && sha256sum -c --quiet "$lista")
        while read -r digest arquivo; do
            [[ "$arquivo" != */* && "$arquivo" = *.deb ]]
            dpkg-deb -x "$base/.trabalho/pacotes/$arquivo" "$destino"
        done < "$lista"
        echo "Pacotes verificados e extraídos em diretório novo (${kit%:*})"
    done
    # Reutilizar somente a chave pública já presente na imagem de referência.
    export CHAVE_PUBLICA="$temp/.trabalho/autorizada.pub"
    python3 - "$CHAVE_PUBLICA" <<'PY'
import lzma, re, sys
from pathlib import Path
z = Path('saida/zImage').read_bytes()
stream = z.index(b'\xfd7zXZ\x00\x00\x01')
xz = lzma.LZMADecompressor(memlimit=256<<20)
data = xz.decompress(z[stream:], max_length=64<<20)
pub = re.findall(rb'ssh-ed25519 [A-Za-z0-9+/=]+ diagnostico-a1469\n', data)
if not xz.eof or len(pub) != 1:
    raise ValueError('Não encontrei a chave de diagnóstico na imagem de referência.')
Path(sys.argv[1]).write_bytes(pub[0])
PY
    cd "$temp"
    ./scripts/fontes.sh
    export FONTE_DE_REFERENCIA="$base/.trabalho/fontes/linux-7.3.11"
    export KCFLAGS="-fdebug-prefix-map=$temp/.trabalho/obj=$base/.trabalho/obj"
    export KAFLAGS="$KCFLAGS"
    ./scripts/compilar.sh
    echo 'Comparação byte a byte dos cinco artefatos e do manifesto'
    for arq in zImage s5l8947x-j33iap.dtb kernel.config boot-bundle-s5l8947x-j33iap.bin vexpress-v2p-ca9.dtb SHA256SUMS; do
        cmp "saida/$arq" "$base/saida/$arq"
        echo "Idêntico $arq"
    done
    date -u
    echo 'Reconstrução limpa confirmada. Nenhum acesso USB.'
) 2>&1 | tee "registros/$nome.log"
