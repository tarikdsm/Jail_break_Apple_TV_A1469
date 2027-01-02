#!/usr/bin/env bash
set -euo pipefail
base="$(cd "$(dirname "$0")/../.." && pwd -P)"
src="$base/.trabalho/fase4/fontes/Blackb0x-full"
libs=("$src/build/deps/lib/libirecovery-1.0.a" "$src/build/deps/lib/libimobiledevice-glue-1.0.a")

for f in "$src/src/bootkit.c" "$src/src/bootkit.h" \
    "$base/fase4/scripts/blackb0x-ibss.c" "$base/fase4/scripts/linux-direto.c" \
    "$src/build/deps/include/libirecovery.h" "${libs[@]}"; do
    test -f "$f"
done

build() {
    local source="$1"
    local out="$2"
    shift 2
    local tmp="$out.tmp.$$"
    rm -f "$tmp"
    "${CC:-clang}" -arch arm64 -std=c17 -O2 -Wall -Wextra -Werror -DIRECV_STATIC \
        -I"$src/src" -I"$src/build/deps/include" \
        "$source" "$@" "${libs[@]}" \
        -framework IOKit -framework CoreFoundation -o "$tmp"
    file "$tmp"
    otool -L "$tmp"
    mv "$tmp" "$out"
    shasum -a 256 "$out"
}

trap 'rm -f "$base/fase4/saida/blackb0x-ibss.tmp.$$" "$base/fase4/saida/linux-direto.tmp.$$"' EXIT
build "$base/fase4/scripts/blackb0x-ibss.c" "$base/fase4/saida/blackb0x-ibss" "$src/src/bootkit.c"
build "$base/fase4/scripts/linux-direto.c" "$base/fase4/saida/linux-direto"
trap - EXIT
