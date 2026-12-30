#!/usr/bin/env bash
# Usa somente as ferramentas em modo de usuário extraídas no projeto.
AUX="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)/.trabalho"
export PATH="$AUX/usb/usr/bin:$AUX/host/usr/bin:$PATH"
export LD_LIBRARY_PATH="$AUX/usb/usr/lib/x86_64-linux-gnu:$AUX/host/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
