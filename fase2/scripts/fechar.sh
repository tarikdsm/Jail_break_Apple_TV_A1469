#!/usr/bin/env bash
# Somente arquivos locais. O comprovante externo evita incluir o hash do ZIP nele mesmo.
set -euo pipefail
umask 0022
cd "$(dirname "$0")/../.."
mkdir -p entrega
export PYTHONDONTWRITEBYTECODE=1
log="entrega/fechamento-$(date -u +%Y%m%dT%H%M%SZ).log"
echo "$log"
{
    echo 'Conferência de entrega da Apple TV A1469 em UTC'
    date -u '+%FT%TZ'
    echo 'Etapa 1 preservada'
    if [[ -f entrega/AppleTV-A1469-2026-12-30.zip ]]; then
        (cd entrega && sha256sum -c SHA256SUMS)
    fi
    echo 'Verificadores da pasta local'
    python3 -B testes/evidencias.py
    python3 -B fase2/testes/verificar.py
    echo 'Gerar e auditar arquivo cumulativo'
    python3 -B fase2/scripts/entrega.py
    echo 'Verificação do hash externo'
    (cd entrega && sha256sum -c AppleTV-A1469-fase2.zip.sha256)
    echo 'Comparar ZIP com o projeto e testar outra extração'
    python3 -B fase2/scripts/entrega.py --conferir
    echo 'Identificação dos arquivos entregues'
    sha256sum entrega/AppleTV-A1469-fase2.zip 00-RELATORIO.md docs/DIARIO.md docs/DIARIO-2.md \
        fase2/saida/j33i/{zImage,s5l8947x-j33iap.dtb} fase2/saida/bancada/zImage
    echo 'Conferências concluídas sem usar o dispositivo físico.'
    date -u '+%FT%TZ'
} 2>&1 | tee "$log"
