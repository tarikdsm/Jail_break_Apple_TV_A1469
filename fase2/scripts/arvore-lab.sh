#!/usr/bin/env bash
# Um DTB exclusivo de emulação. Nenhuma referência a firmware ou USB do host.
set -euo pipefail
base="$(cd "$(dirname "$0")/../.." && pwd -P)"
source "$base/scripts/ambiente.sh"
out="$base/fase2/saida"
src="$out/j33i/s5l8947x-j33iap.dtb"
cmp "$src" "$out/bancada/s5l8947x-j33iap.dtb"
test "$(fdtget -t s "$src" / model)" = 'S5L8947X j33iap'
mkdir -p "$out/virtual"
tmp="$(mktemp "$out/virtual/lab.XXXXXXXX")"
trap 'rm -f -- "$tmp"' EXIT
cp "$src" "$tmp"
fdtput -t s "$tmp" / model "J33i laboratorio QEMU"
fdtput -t s "$tmp" / compatible laboratorio,j33i-virtual apple,j33iap apple,s5l8947x apple,s5l8940x
soc=/soc@30000000
serial="$soc/serial@2500000"
for n in $(fdtget -l "$tmp" "$soc"); do
    case "$n" in
        interrupt-controller@f200000|timer@f103020|clock-controller@f101008|serial@2500000) ;;
        *) fdtput -t s "$tmp" "$soc/$n" status disabled ;;
    esac
done
fdtput -r "$tmp" /thermal-zones /framebuffer@9e400000
fdtput -t s "$tmp" "$serial" compatible arm,pl011 arm,primecell
fdtput -t s "$tmp" "$serial" status okay
fdtput -t s "$tmp" "$serial" clock-names uartclk apb_pclk
osc="$(fdtget -t x "$tmp" /clock-24000000 phandle)"
pmgr="$(fdtget -t x "$tmp" "$soc/clock-controller@f101008" phandle)"
fdtput -t x "$tmp" "$serial" clocks "$osc" "$pmgr" 3c
fdtput -t s "$tmp" /aliases serial0 "$serial"
fdtput -t s "$tmp" /chosen stdout-path "serial0:115200n8"
fdtput -t s "$tmp" /chosen bootargs "earlycon=pl011,mmio32,0x32500000 console=ttyAMA0,115200 rdinit=/init panic=-1 loglevel=7"
test "$(fdtget -t x "$tmp" "$serial" interrupts)" = 15
test "$(fdtget -t x "$tmp" /memory@80000000 reg)" = '80000000 1f000000'
install -m 644 "$tmp" "$out/virtual/j33i-lab.dtb"
# Variante de teste exclusivamente virtual. Não existe esse caminho no kernel j33i.
fdtput "$tmp" / laboratorio,simula-falha-wdt
install -m 644 "$tmp" "$out/virtual/j33i-lab-wdt.dtb"
cp "$out/virtual/j33i-lab.dtb" "$tmp"
# Segunda variante. MAC sintético, sem backend. Retire apenas o vínculo à PMU
# física, não modelada. O controlador usa o relógio e o MDIO reais do DTB.
eth="$soc/ethernet@b000000"
fdtput -t s "$tmp" "$eth" status okay
fdtput -d "$tmp" "$eth" phy-supply
fdtput -t bx "$tmp" "$eth" local-mac-address 02 33 00 14 69 01
fdtput -t s "$tmp" / laboratorio,rede "loopback-interno"
install -m 644 "$tmp" "$out/virtual/j33i-lab-fe.dtb"
(cd "$out/virtual" && sha256sum j33i-lab.dtb j33i-lab-fe.dtb j33i-lab-wdt.dtb > SHA256SUMS && sha256sum -c SHA256SUMS)
