#!/usr/bin/env bash
# Cria diretórios isolados de fontes, objetos e resultados. Nenhum acesso USB.
set -euo pipefail
base="$(cd "$(dirname "$0")/../.." && pwd -P)"
f="$base/fase2"
perfil="${1:-}"
case "$perfil" in j33i|bancada) ;; *) echo 'Uso: construir.sh j33i|bancada' >&2; exit 2;; esac
d="$base/.trabalho/fase2/$perfil"
dest="$f/saida/$perfil"
mkdir -p "$f/registros" "$d/.trabalho/fontes" "$d/scripts" "$d/config" "$d/sistema" "$d/registros" "$dest"
log="$f/registros/build-$perfil-$(date -u +%Y%m%dT%H%M%SZ)"
exec 9>"$d/.lock"
flock -n 9 || { echo 'Compilação do mesmo perfil em andamento.'; exit 2; }
exec >"$log.log" 2>&1
finalizar() {
    rc=$?
    for dep in configurar kconfig; do
        if [[ -f "$d/registros/$dep.log" ]]; then cp "$d/registros/$dep.log" "$log-$dep.log"; fi
    done
    echo "Fim código $rc em $(date -u '+%FT%TZ')"
}
trap finalizar EXIT
date -u
cd "$base"
echo "Perfil $perfil. Trabalho local, sem USB."
(cd saida && sha256sum -c SHA256SUMS)
./scripts/pacotes-fixos.py --conferir
for named in host armhf fontes/velliangiri fontes/linux-7.3.11.tar.xz; do
    target="$d/.trabalho/$named"
    test -e "$base/.trabalho/$named"
    if [[ ! -e "$target" ]]; then ln -s "$base/.trabalho/$named" "$target"; fi
    test "$(realpath "$target")" = "$(realpath "$base/.trabalho/$named")"
done
cp -p scripts/{ambiente,fontes,configurar,placa-virtual,ramfs}.sh "$d/scripts/"
cp -p config/{adaptar-0004.diff,LEIA-ME-AFC.txt} "$d/config/"
cat config/placa-ram.dtsi "$f/config/placa.dtsi" > "$d/config/placa-ram.dtsi"
cat config/ram.config "$f/config/comum.config" "$f/config/$perfil.config" > "$d/config/ram.config"
cp -p sistema/{init,iniciar-rede,diagnostico,console-local} "$d/sistema/"
for s in "$f"/sistema/*; do
    if [[ -f "$s" ]]; then cp -p "$s" "$d/sistema/"; fi
done
# Modo da raiz e dos demais arquivos comuns. A raiz e o diretório .ssh continuam privados.
sed -i -e 's/^umask 0002/umask 0022/' -e 's|^install -m 755 sistema/{iniciar-rede,console-local,diagnostico} .*|for s in sistema/*; do [[ "$s" == sistema/init ]] \|\| install -m 755 "$s" "$dest/sbin/"; done|' "$d/scripts/ramfs.sh"
export CHAVE_PUBLICA="$base/.trabalho/chaves/cliente.pub"
test -f "$CHAVE_PUBLICA"
cd "$d"
./scripts/fontes.sh
source ./scripts/ambiente.sh
if [[ "$perfil" == bancada ]]; then
    arm-linux-gnueabihf-gcc --sysroot="$AUX/host" -Wall -Wextra -Werror -Os -s \
        -o sistema/teste-enlace "$f/testes/enlace.c"
    arm-linux-gnueabihf-gcc --sysroot="$AUX/host" -Wall -Wextra -Werror -Os -s \
        -o sistema/teste-mac "$f/testes/mac.c"
    file sistema/teste-{enlace,mac}
fi
./scripts/ramfs.sh
./scripts/configurar.sh > registros/configurar.log 2>&1 || { tail -n 20 registros/configurar.log; exit 1; }
# As alterações nos drivers são aplicadas apenas na cópia de compilação.
for p in "$f"/config/*.patch; do
    [[ -f "$p" ]] || continue
    if patch --batch --dry-run --forward --fuzz=0 -s -p1 -d "$LINUX" < "$p" &>/dev/null; then
        patch --batch --forward --fuzz=0 -p1 -d "$LINUX" < "$p"
    else
        patch --batch --dry-run --reverse --fuzz=0 -p1 -d "$LINUX" < "$p"
    fi
done
# As extensões de teste nunca entram na imagem para a placa.
if [[ "$perfil" = bancada ]]; then
    patch --batch --forward --fuzz=0 -p1 -d "$LINUX" < "$f/testes/registro-wdt.patch"
    cp "$f/testes/ethernet-kunit.inc" "$LINUX/drivers/net/ethernet/apple/a1469-kunit.inc"
    for spec in 'usb-phy:phy/phy-apple-s5l-usb' 'video:gpu/drm/s5l8947x/s5l8947x_drm'; do
        suite="${spec%:*}"
        src="$LINUX/drivers/${spec#*:}.c"
        inc="a1469-$suite-kunit.inc"
        cp "$f/testes/$suite-kunit.inc" "$(dirname "$src")/$inc"
        if ! grep -Fq "$inc" "$src"; then
            printf '\n#include "%s"\n' "$inc" >> "$src"
        fi
    done
fi
flags=(ARCH_APPLE_S5L APPLE_AIC1 USB_DWC2_PERIPHERAL USB_CDC_COMPOSITE USB_F_ECM USB_F_ACM S5L_FE PHY_APPLE_S5L_USB S5L8940X_PMGR_CLK MFD_APPLE_PMU_I2C REGULATOR_APPLE_PMU_PWRSW THERMAL_OF SENSORS_APPLE_PMU SERIAL_SAMSUNG SERIAL_DEV_BUS INPUT_S5L8947X_MCU DEBUG_INFO_NONE CC_OPTIMIZE_FOR_SIZE ARM_PAN CLK_SP810)
forbidden=(S5L8947X_CDMA I2C_CHARDEV DEVMEM MTD HFSPLUS_FS KEXEC SOUND BT WLAN MMC SCSI USB_STORAGE USB_EHCI_HCD)
flags+=(SMSC_PHY APPLE_S5L_WATCHDOG WATCHDOG_HANDLE_BOOT_ENABLED ARM_S5L8947X_CPUFREQ IKCONFIG IKCONFIG_PROC)
grep -qx 'CONFIG_WATCHDOG_OPEN_TIMEOUT=0' "$OBJ/.config"
testset=(USB_DUMMY_HCD USB_NET_CDCETHER USB_ACM KUNIT NET_NS)
if [[ "$perfil" = bancada ]]; then
    flags+=("${testset[@]}")
else
    forbidden+=(USB_DUMMY_HCD USB_ACM USB_NET_CDCETHER KUNIT)
fi
for symbol in "${flags[@]}"; do grep -qx "CONFIG_$symbol=y" "$OBJ/.config" || { echo "Ausente $symbol"; exit 1; }; done
for symbol in "${forbidden[@]}"; do if grep -Eq "^CONFIG_$symbol=[ym]$" "$OBJ/.config"; then echo "Inesperado $symbol"; exit 1; fi; done
echo 'Configuração conferida.'
nice -n 10 make -C "$LINUX" O="$OBJ" -j"${JOBS:-6}" zImage apple/s5l8947x-j33iap.dtb arm/vexpress-v2p-ca9.dtb
boot="$OBJ/arch/arm/boot"
cmp "$AUX/initramfs.cpio" "$OBJ/usr/initramfs_inc_data"
install -m 644 "$boot/zImage" "$boot/dts/apple/s5l8947x-j33iap.dtb" "$boot/dts/arm/vexpress-v2p-ca9.dtb" "$dest/"
./scripts/placa-virtual.sh "$dest/vexpress-v2p-ca9.dtb"
install -m 644 "$OBJ/.config" "$dest/kernel.config"
bundle=()
if [[ "$perfil" = j33i ]]; then
    "$base/fase2/scripts/empacotar-j33i.sh"
    bundle=(boot-bundle-s5l8947x-j33iap.bin)
fi
(cd "$dest" && sha256sum zImage s5l8947x-j33iap.dtb vexpress-v2p-ca9.dtb kernel.config "${bundle[@]}" > SHA256SUMS && sha256sum -c SHA256SUMS && wc -c zImage)
echo "Compilação $perfil pronta no servidor."
