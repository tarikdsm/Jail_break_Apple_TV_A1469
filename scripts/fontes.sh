#!/usr/bin/env bash
# O conteúdo do port é extraído a partir de um único commit.
set -euo pipefail
source "$(dirname "$0")/ambiente.sh"
mkdir -p "$AUX/fontes"
cd "$AUX/fontes"
commit=51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d
sha=8113b22d40f3b971283e134e5c666b3ad7f3874d9c1e9bbc0356ca3ff6cfc65e
tarball=linux-7.3.11.tar.xz
if [[ ! -d "$PORT/.git" ]]; then
    git clone --no-checkout --depth=1 https://github.com/codetiger/velliangiri.git "$PORT"
    if ! git -C "$PORT" cat-file -e "$commit^{commit}" 2>/dev/null; then
        git -C "$PORT" fetch --depth=1 origin "$commit"
    fi
    git -C "$PORT" checkout --detach "$commit"
fi
test "$(git -C "$PORT" rev-parse HEAD)" = "$commit"
git -C "$PORT" diff --exit-code HEAD -- arch drivers include sound config scripts
echo "Velliangiri $commit"
if [[ ! -f "$tarball" ]]; then
    curl -fsSL --proto '=https' --retry 3 -o "$tarball.part" "https://cdn.kernel.org/pub/linux/kernel/v7.x/$tarball"
    echo "$sha  $tarball.part" | sha256sum -c -
    mv "$tarball.part" "$tarball"
fi
echo "$sha  $tarball" | sha256sum -c -
if [[ ! -d "$LINUX" ]]; then
    tmp="$(mktemp -d "$AUX/fontes/linux-XXXXXX")"
    trap 'rm -rf -- "$tmp"' EXIT
    tar --no-same-owner --no-same-permissions --strip-components=1 -xf "$tarball" -C "$tmp"
    mv "$tmp" "$LINUX"
fi
grep -qx 'VERSION = 7' "$LINUX/Makefile"
grep -qx 'PATCHLEVEL = 3' "$LINUX/Makefile"
grep -qx 'SUBLEVEL = 11' "$LINUX/Makefile"
