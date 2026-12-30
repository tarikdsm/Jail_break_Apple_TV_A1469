#!/usr/bin/env bash
# Apenas emulação de periféricos Linux. Nenhuma ligação a USB físico.
set -euo pipefail
base="$(cd "$(dirname "$0")/../.." && pwd -P)"
q="$base/.trabalho/fase2/qemu"
reg="$base/fase2/registros"
mkdir -p "$reg" "$q/build"
log="$reg/emulador-$(date -u +%Y%m%dT%H%M%SZ).log"
echo "$log"
exec >"$log" 2>&1
date -u
test -f "$q/src/VERSION" || "$base/fase2/scripts/fonte-qemu.py"
test "$(cat "$q/src/VERSION")" = 8.2.2
usr="$q/deps/usr"
lib="$usr/lib/x86_64-linux-gnu"
host="$base/.trabalho/host/usr"
for l in "$lib"/*.so; do
    # Os pacotes -dev trazem links para as bibliotecas da mesma versão do host.
    if [[ -L "$l" && ! -e "$l" ]]; then
        dep="$(readlink "$l")"
        if [[ "$dep" != */* && -e /usr/lib/x86_64-linux-gnu/"$dep" && ! -e "$lib/$dep" ]]; then
            ln -s "/usr/lib/x86_64-linux-gnu/$dep" "$lib/$dep"
        fi
    fi
done
export PATH="$usr/bin:$host/bin:/usr/bin:/bin"
export LC_ALL=C TZ=UTC
export LD_LIBRARY_PATH="$lib:$host/lib/x86_64-linux-gnu"
export LIBRARY_PATH="$lib"
export PKG_CONFIG_LIBDIR="$lib/pkgconfig:$usr/share/pkgconfig"
export PKG_CONFIG_SYSROOT_DIR="$q/deps"
export PYTHONPATH="$usr/lib/python3/dist-packages"
export PYTHONNOUSERSITE=1
export PIP_NO_INDEX=1
test -e "$q/src/configure"
# O orig.tar de Ubuntu +ds não leva os blobs EDK2. O Meson tenta
# descompactá-los mesmo com --disable-install-blobs no QEMU 8.2.2.
sed -i "s/^if unpack_edk2_blobs$/if unpack_edk2_blobs and get_option('install_blobs')/" "$q/src/pc-bios/meson.build"
pkg-config --modversion glib-2.0 pixman-1 zlib
meson --version
ninja --version
if [[ -f "$base/fase2/emulador/j33i-lab.c" && "${1:-}" != base ]]; then
    install -m 644 "$base/fase2/emulador/j33i-lab.c" "$q/src/hw/arm/"
    install -m 644 "$base/fase2/emulador/"s5l-fe-lab.{c,h} "$q/src/hw/arm/"
    if ! grep -q 'j33i-lab.c' "$q/src/hw/arm/meson.build"; then
        sed -i '2iarm_ss.add(files(\x27j33i-lab.c\x27))' "$q/src/hw/arm/meson.build"
    fi
    if ! grep -q 's5l-fe-lab.c' "$q/src/hw/arm/meson.build"; then
        sed -i '2iarm_ss.add(files(\x27s5l-fe-lab.c\x27))' "$q/src/hw/arm/meson.build"
    fi
fi
cd "$q/build"
if [[ ! -f build.ninja ]]; then
    "$q/src/configure" --target-list=arm-softmmu --disable-download --disable-docs --disable-install-blobs \
        --disable-guest-agent --disable-user --disable-tools --without-default-features --enable-tcg --enable-system \
        --enable-fdt=system --enable-pixman --disable-werror --python=/usr/bin/python3 \
        --extra-cflags="-I$usr/include -I$usr/include/x86_64-linux-gnu" --extra-ldflags="-L$lib"
fi
nice -n 12 ninja -j "${JOBS:-7}" qemu-system-arm
./qemu-system-arm --version
if [[ "${1:-}" != base ]]; then
    ./qemu-system-arm -machine help | grep -E '^j33i-lab'
fi
date -u
