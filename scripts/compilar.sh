#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/ambiente.sh"
cd "$PROJETO"
mkdir -p registros saida
./scripts/ramfs.sh
./scripts/configurar.sh > registros/configurar.log 2>&1 || { tail -n 25 registros/configurar.log; exit 1; }
grep -q '^CONFIG_INITRAMFS_SOURCE="a1469.cpio"$' "$OBJ/.config"
grep -q '^CONFIG_CLK_SP810=y$' "$OBJ/.config"
if [[ -n "${FONTE_DE_REFERENCIA:-}" ]]; then
    # GCC 13 grava o caminho das fontes no DWARF, usado nos IDs do GNU ld.
    # Usar a pasta original só se a nova extração for idêntica. Os objetos,
    # o CPIO e a saída continuam em pastas novas e isoladas.
    echo 'Comparando a árvore recém-extraída e adaptada com as fontes originais.'
    diff -qr "$LINUX" "$FONTE_DE_REFERENCIA"
    LINUX=$FONTE_DE_REFERENCIA
    echo 'Árvores idênticas. Reutilizando apenas o caminho de fontes para os metadados de depuração.'
fi
nice -n 10 make -C "$LINUX" O="$OBJ" -j"${JOBS:-8}" zImage apple/s5l8947x-j33iap.dtb arm/vexpress-v2p-ca9.dtb
boot="$OBJ/arch/arm/boot"
cmp "$AUX/initramfs.cpio" "$OBJ/usr/initramfs_inc_data"
install -m 644 "$boot/zImage" "$boot/dts/apple/s5l8947x-j33iap.dtb" "$boot/dts/arm/vexpress-v2p-ca9.dtb" saida/
./scripts/placa-virtual.sh saida/vexpress-v2p-ca9.dtb
install -m 644 "$OBJ/.config" saida/kernel.config
# Empacotamento de boot ARM do projeto de origem, isolado da cópia Git.
bundle="$AUX/empacotar"
mkdir -p "$bundle/out"
git -C "$PORT" archive HEAD scripts/build-bundle.sh scripts/boot logo.svg | tar -xf - -C "$bundle"
cp saida/{zImage,s5l8947x-j33iap.dtb} "$bundle/out/"
bash "$bundle/scripts/build-bundle.sh"
install -m 644 "$bundle/out/boot-bundle-s5l8947x-j33iap.bin" saida/
(cd saida && sha256sum zImage s5l8947x-j33iap.dtb kernel.config boot-bundle-s5l8947x-j33iap.bin vexpress-v2p-ca9.dtb > SHA256SUMS && sha256sum -c SHA256SUMS)
