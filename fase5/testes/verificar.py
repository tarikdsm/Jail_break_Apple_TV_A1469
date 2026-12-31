#!/usr/bin/env python3
"""Verificacao offline dos artefatos e do estado de retomada da fase 5."""
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
checks = 0


def require(condition, message):
    global checks
    if not condition:
        raise SystemExit(f"FALHA: {message}")
    checks += 1
    print(f"ok: {message}")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def report(path):
    data = json.loads(path.read_text())
    log = path.with_suffix(".log")
    require(log.is_file(), f"log presente: {log.name}")
    require(data["sha256_log_sanitizado"] == sha(log), f"hash do log: {log.name}")
    return data, log.read_text(errors="replace")


require(sha(ROOT/"fase5/saida/kloader-9f600000") ==
        "6c9cb477d2f580e42690b5d49753a2be192797545263407bb69ddabacaf2beec", "hash do kloader de wake direto")
require((ROOT/"fase5/saida/kloader-9f600000").read_bytes()[:4] == b"\xca\xfe\xba\xbe",
        "kloader universal contem ARMv7")
bundle = ROOT/"fase2/saida/j33i/boot-bundle-s5l8947x-j33iap.bin"
require(bundle.stat().st_size == 4630176 and sha(bundle) ==
        "027ef53e6c4f18bfd6b955b0b1579e5718eec70be5936fe949c962017f3d922a", "bundle r2 e tamanho fixados")
require(0x9F600000 + bundle.stat().st_size == 0x9FA6A6A0 and 0x9F600000 >= 0x9F570000 and
        0x9FA6A6A0 < 0xA0000000, "faixa de wake acima do teto do XNU e abaixo da RAM fisica")
patch = (ROOT/"fase5/scripts/preparar-kloader.py").read_text()
require('positions != [0xAB8A]' in patch and 'c9f60070' in patch and 'c9f66070' in patch,
        "patch do kloader limitado a uma instrucao em 0xab8a")

_, dry = report(ROOT/"fase5/registros/dry-run-blackb0x-20261231T181624Z.json")
require("Rebuilt a complete suite for AppleTV3,2 12H1006" in dry and
        "nothing was written to the device" in dry, "dry-run completo sem escrita no aparelho")
_, install = report(ROOT/"fase4/registros/instalar-etasonatv-20261231T181757.677966Z.json")
for component in ("iBSS sent", "iBEC sent", "RestoreLogo sent", "Ramdisk sent", "DeviceTree sent",
                  "KernelCache sent", "boot handoff succeeded"):
    require(component in install, f"instalacao confirma: {component}")
for value in re.findall(r"SRNM:\s*(\[[^]]*\]|[^\s]+)", install):
    require(value in ("[REDACTADO]", "N/A"), "SRNM sanitizado no log de instalacao")

for log in (ROOT/"fase5/registros").glob("*.log"):
    text = log.read_text(errors="replace")
    require(not re.search(r"(?:ECID|NONC):\s*(?:0x)?[0-9A-Fa-f]{6,}", text),
            f"sem ECID/NONC: {log.name}")
    require(not re.search(r"\(\d{6,}\)", text), f"sem identificador decimal: {log.name}")
    for value in re.findall(r"SRNM:\s*(\[[^]]*\]|[^\s]+)", text):
        require(value in ("[REDACTADO]", "N/A"), f"SRNM sanitizado: {log.name}")
    require(not re.search(r"\b[0-9a-fA-F]{40}\b", text), f"sem identificador de 40 hex: {log.name}")

readme = (ROOT/"fase5/README.md").read_text()
diary = (ROOT/"docs/DIARIO-5.md").read_text()
require("Pausa em 18:37 UTC" in readme and "tether-boot" in readme and "Não repetir" in readme,
        "guia de fase 5 registra pausa e retomada")
require("acesso root não confirmado" in diary and "--tether-boot` diagnóstico" in diary and
        "Os quatro processos" in diary, "diario distingue envio da instalacao de acesso root")
for relative in ("fase5/scripts/preparar-kloader.py", "fase5/scripts/afc2-estado.c",
                 "fase5/scripts/afc2-arquivo.c", "fase5/saida/afc2-estado",
                 "fase5/saida/afc2-arquivo"):
    require((ROOT/relative).is_file(), f"artefato de retomada: {relative}")

print(f"FASE5_OK: {checks} verificacoes; retomada com tether-boot pendente.")
