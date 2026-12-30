#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/ambiente.sh"
cd "$PROJETO"
OV="$AUX/overlay"
mkdir -p "$OV/scripts/patches" "$OBJ" "$PROJETO/registros"
test "$(git -C "$PORT" rev-parse HEAD)" = 51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d
git -C "$PORT" diff --exit-code HEAD -- arch drivers include sound config scripts
git -C "$PORT" archive HEAD arch drivers include sound scripts/apply-kernel-tree.py \
  'scripts/patches/000[1-6]-*.patch' | tar -xf - -C "$OV"
cat "$PROJETO/config/placa-ram.dtsi" >> "$OV/arch/arm/boot/dts/apple/s5l8947x-j33iap.dts"
# O 7.3.11 já declara ua_flags fora do bloco. Ajustar apenas o contexto
# da última seção do patch, mantendo a restauração de uaccess do upstream.
patch -s -d "$OV/scripts/patches" -p1 < "$PROJETO/config/adaptar-0004.diff"
python3 "$OV/scripts/apply-kernel-tree.py" --tree "$LINUX"
make -C "$LINUX" O="$OBJ" multi_v7_defconfig
cd "$OBJ"
# Não transformar os módulos opcionais de outras placas em drivers residentes.
sed -i -E 's/^(CONFIG_[[:alnum:]_]+)=m$/# \1 is not set/' .config
frags=("$PORT/config/s5l8947x.config" "$PORT/config/s5l8947x-trim.config" "$PROJETO/config/ram.config")
if [[ -s "$AUX/initramfs.cpio" ]]; then
    cp "$AUX/initramfs.cpio" "$OBJ/a1469.cpio"
    echo 'CONFIG_INITRAMFS_SOURCE="a1469.cpio"' > "$OBJ/initramfs.config"
    frags+=("$OBJ/initramfs.config")
fi
"$LINUX/scripts/kconfig/merge_config.sh" -m -O "$OBJ" .config "${frags[@]}" > "$PROJETO/registros/kconfig.log"
make -C "$LINUX" O="$OBJ" olddefconfig
for required in ARCH_APPLE_S5L APPLE_AIC1 S5L_FE ARCH_VEXPRESS SERIAL_AMBA_PL011_CONSOLE USB_DWC2 USB_CDC_COMPOSITE ARM_APPENDED_DTB SMSC911X DRM_S5L8947X DEVTMPFS BLK_DEV_INITRD; do
    if ! grep -qx "CONFIG_${required}=y" .config; then echo "Faltou CONFIG_$required" >&2; exit 1; fi
done
if grep -E '^CONFIG_(MTD|MTD_S5L8947X_FMI|MTD_S5L8947X_FTL|HFSPLUS_FS|MODULES|MMC|SCSI|ATA|DEVMEM|NETCONSOLE)=[ym]$' .config; then
    echo 'Opção incompatível com o perfil de diagnóstico em RAM.' >&2; exit 1
fi
grep -E '^CONFIG_(ARCH_APPLE_S5L|ARM_APPENDED_DTB|ARCH_VEXPRESS|INITRAMFS_SOURCE|S5L_FE|USB_CDC_COMPOSITE|LOCALVERSION)=' .config
