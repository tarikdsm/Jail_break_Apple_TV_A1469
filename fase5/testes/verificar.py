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

kloader_safe = ROOT/"fase5/saida/kloader-9f800000"
require(sha(kloader_safe) == "9694998e07118416eb235bb92265a046a7d7873d9c2c45c92a177df9c64df9c2",
        "hash do kloader acima do topo XNU medido")
require(0x9F800000 + bundle.stat().st_size == 0x9FC6A6A0 and
        0x9F800000 >= 0x9F7AA000 and 0x9FC6A6A0 < 0xA0000000,
        "faixa de wake 9f800000 fica acima do topo XNU medido e dentro da RAM")
probe = ROOT/"fase5/saida/tfp0-probe"
require(probe.read_bytes()[:4] == b"\xce\xfa\xed\xfe", "sonda tfp0 contem Mach-O armv7")
require(sha(probe) == "2c02f59fc4432b565b373003eaa10eef860c3f0fdc216223b0b82784dcef2d2b",
        "hash da sonda tfp0 reconstruida pelo script")
for relative in ("fase5/scripts/tfp0-probe.c", "fase5/scripts/compilar-tfp0-probe.sh",
                 "fase5/config/libSystem-arm7.tbd", "fase5/config/tfp0.plist"):
    require((ROOT/relative).is_file(), f"artefato do preflight tfp0: {relative}")
reader = ROOT/"fase5/saida/tfp0-read"
require(reader.read_bytes()[:4] == b"\xce\xfa\xed\xfe", "sonda de leitura contem Mach-O armv7")
require(sha(reader) == "90b6e0455ee1cbcaf438220efc95c89875ea96de4418ab4fa101c2f909b71cb2",
        "hash da sonda de leitura A/B validada no aparelho")
for relative in ("fase5/scripts/tfp0-read.c", "fase5/scripts/compilar-tfp0-read.sh",
                 "fase5/scripts/mcu-version.c", "fase5/scripts/compilar-mcu-version.sh",
                 "fase5/saida/mcu-version"):
    require((ROOT/relative).is_file(), f"artefato de leitura/MCU: {relative}")

records_manifest = json.loads((ROOT/"fase5/saida/registros-r2.json").read_text())
require(records_manifest["records"] == 1140 and records_manifest["record_size"] == 4096 and
        records_manifest["bundle_size"] == 4630176, "manifesto pin/stage1 confere 1140 registros")
require(sha(ROOT/"fase5/saida/registros-r2.bin") == records_manifest["sha256_records"],
        "hash dos registros pin/stage1")
require(sha(ROOT/"fase5/saida/stage1-r2.bin") ==
        "850c19db4d508f3c727736338789de0680f040055939ec4ecebaf566b7561c75",
        "hash do stage1 HDMI/LED, sem NEON e com branch validado")
require((ROOT/"fase5/saida/stage1-r2.bin").stat().st_size == 8252,
        "stage1 HDMI tem 8252 bytes")
build_pin = (ROOT/"fase5/scripts/construir-pin-stage1.sh").read_text()
require("-mfpu=none" in build_pin and "-fno-vectorize" in build_pin and
        "STAGE1_SEM_NEON" in build_pin, "build do stage1 proibe instrucoes vetoriais")
require("STAGE1_MCU_FRAMES_OK" in build_pin and "crc16" in build_pin,
        "build confere presenca e CRC dos frames do LED")
require(sha(ROOT/"fase5/saida/kloader-stage1") ==
        "2d7b209928e66577f578fdc3244e65dfc26fdacace1aaa665fbe54713594efc0",
        "hash do kloader com readback de carga e hook")
for relative in ("fase5/scripts/pin.c", "fase5/scripts/construir-pin-stage1.sh",
                 "fase5/scripts/gerar-registros.py", "fase5/scripts/achatar-macho.py",
                 "fase5/scripts/kloader-a1469.c", "fase5/scripts/compilar-kloader-a1469.sh",
                 "fase5/saida/pin", "fase5/saida/kloader-stage1",
                 "fase5/config/IOKit-arm7.tbd", "fase5/config/CoreFoundation-arm7.tbd",
                 "fase5/config/ssh-a1469.conf", "fase5/boot/stage1-core.c",
                 "fase5/boot/stage1-core.h", "fase5/boot/stage1-start.S",
                 "fase5/boot/stage1.c", "fase5/boot/hdmi-boot.h"):
    require((ROOT/relative).is_file(), f"artefato da contingencia pin/stage1: {relative}")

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
    for value in re.findall(r"Serial Number:\s*(\S+)", text):
        require(value == "[REDACTADO]", f"numero de serie redigido: {log.name}")
    for value in re.findall(r"BSSID changed to\s+(\S+)", text):
        require(value == "[REDACTADO]", f"BSSID redigido: {log.name}")
    for value in re.findall(r"BTLE.*UUID\s+(\S+)", text):
        require(value.rstrip(".") == "[REDACTADO]", f"UUID Bluetooth redigido: {log.name}")
    for value in re.findall(r"receivedIPv6Address.*Received IPv6 addresses\s+(\S+)", text):
        require(value == "[REDACTADO]", f"IPv6 individual redigido: {log.name}")

readme = (ROOT/"fase5/README.md").read_text()
diary = (ROOT/"docs/DIARIO-5.md").read_text()
require("KERN_INVALID_ADDRESS" in readme and "pin`/`stage1" in readme and
        "PIN_PRONTO" in readme and "nenhum wake produziu evidência de Linux" in readme and
        "luz frontal" in readme and "Não reutilizar esse stage1" in readme,
        "guia de fase 5 registra vm_write e pin/stage1 sem Linux comprovado")
require((ROOT/"docs/DIARIO-6.md").is_file(), "diario da sessao root/tfp0 e wake presente")
require("acesso root não confirmado" in diary and "--tether-boot` diagnóstico" in diary and
        "Os quatro processos" in diary, "diario distingue envio da instalacao de acesso root")
for relative in ("fase5/scripts/preparar-kloader.py", "fase5/scripts/afc2-estado.c",
                 "fase5/scripts/afc2-arquivo.c", "fase5/saida/afc2-estado",
                 "fase5/saida/afc2-arquivo"):
    require((ROOT/relative).is_file(), f"artefato de retomada: {relative}")

print(f"FASE5_OK: {checks} verificacoes; stage1 de uma pagina e boot Linux fisico pendentes.")
