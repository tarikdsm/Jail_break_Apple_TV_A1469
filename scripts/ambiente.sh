#!/usr/bin/env bash
# Alterações de ambiente limitadas ao processo de compilação.
PROJETO="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
AUX="$PROJETO/.trabalho"
USR="$AUX/host/usr"
LIBHOST="$USR/lib/x86_64-linux-gnu"
LINUX="$AUX/fontes/linux-7.3.11"
PORT="$AUX/fontes/velliangiri"
OBJ="$AUX/obj"
export PATH="$USR/bin:$PATH"
export LD_LIBRARY_PATH="$LIBHOST${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export BISON_PKGDATADIR="$USR/share/bison"
export M4="$USR/bin/m4"
export PKG_CONFIG_PATH="$LIBHOST/pkgconfig"
export HOSTCFLAGS="-I$USR/include -I$USR/include/x86_64-linux-gnu"
export HOSTLDFLAGS="-L$LIBHOST"
export ARCH=arm CROSS_COMPILE=arm-linux-gnueabihf-
export LC_ALL=C TZ=UTC KBUILD_BUILD_USER=linux KBUILD_BUILD_HOST=a1469
export KBUILD_BUILD_TIMESTAMP='2026-12-30 00:00:00 UTC' KBUILD_BUILD_VERSION=1
export SOURCE_DATE_EPOCH=1798588800
