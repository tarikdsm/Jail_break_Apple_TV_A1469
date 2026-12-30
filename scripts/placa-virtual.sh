#!/usr/bin/env bash
set -euo pipefail
# Ajustes somente na placa virtual de um núcleo. Nunca toca no DTB da Apple TV.
dtb="$1"
test "$(fdtget -t s "$dtb" / model)" = V2P-CA9
cpu0="$(fdtget -t x "$dtb" /cpus/cpu@0 phandle)"
fdtput -t x "$dtb" /pmu interrupt-affinity "$cpu0"
fdtput -t i "$dtb" /pmu interrupts 0 60 4
fdtput -r "$dtb" /cpus/cpu@1 /cpus/cpu@2 /cpus/cpu@3
# A memória de teste é de 512 MiB. A placa física usa outro mapa.
fdtput -t x "$dtb" /memory@60000000 reg 60000000 20000000
# No modelo QEMU o SP810 não tem um barramento APB programável.
# Conservar os dois relógios dos temporizadores, desacoplar o DCC virtual.
mb=/bus@40000000/motherboard-bus@40000000
sp="$mb/iofpga@7,00000000/sysctl@1000"
read -r ref tim _ < <(fdtget -t x "$dtb" "$sp" clocks)
apb="$(fdtget -t x "$dtb" "$mb/clock-24000000" phandle)"
fdtput -t x "$dtb" "$sp" clocks "$ref" "$tim" "$apb"
