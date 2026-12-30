#!/usr/bin/env bash
# Verificação separada com W=1 apenas das unidades de interesse.
set -euo pipefail
base="$(cd "$(dirname "$0")/../.." && pwd -P)"
log="$base/fase2/registros/avisos-$(date -u +%Y%m%dT%H%M%SZ).log"
echo "$log"
exec >"$log" 2>&1
date -u
for perfil in j33i bancada; do
    (
        cd "$base/.trabalho/fase2/$perfil"
        source ./scripts/ambiente.sh
        echo "Perfil $perfil"
        temp="$(mktemp -d "$AUX/avisos-XXXXXX")"
        trap 'rm -rf -- "$temp"' EXIT
        cp "$OBJ"/{.config,a1469.cpio} "$temp/"
        targets=(drivers/net/ethernet/apple/s5l_fe.o drivers/phy/phy-apple-s5l-usb.o
                 drivers/gpu/drm/s5l8947x/s5l8947x_drm.o arch/arm/mach-apple/wdt-dev.o
                 arch/arm/mach-apple/wdt-clocksource.o arch/arm/mach-apple/s5l8947x.o
                 drivers/irqchip/irq-apple-aic1.o drivers/clk/clk-s5l8940x-pmgr.o)
        for file in "${targets[@]}"; do test -r "$LINUX/${file%.o}.c" || { echo "Verifique $file"; exit 1; }; done
        nice -n 14 make -C "$LINUX" O="$temp" W=1 -j1 "${targets[@]}"
        cmp "$OBJ/.config" "$temp/.config"
        echo "Compilados ${#targets[@]} objetos ($perfil)."
    )
done
date -u
