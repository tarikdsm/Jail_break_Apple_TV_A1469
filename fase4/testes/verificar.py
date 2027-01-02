#!/usr/bin/env python3
"""Verificacao offline das evidencias e do proximo ensaio da fase 4."""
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
    key = "sha256_log_sanitizado" if "sha256_log_sanitizado" in data else "sha256_log"
    require(data[key] == sha(log), f"hash do log: {log.name}")
    return data


require(sha(ROOT/"fase3/saida/sonda-thumb.bin") ==
        "0c25e26f0f893cad8feb736e7960150addc732e7b71dd916a2ff8eaca680adf4", "hash da sonda")
require(sha(ROOT/"fase2/saida/j33i/boot-bundle-s5l8947x-j33iap.bin") ==
        "027ef53e6c4f18bfd6b955b0b1579e5718eec70be5936fe949c962017f3d922a", "hash do bundle r2")
platform_probe = ROOT/"fase3/saida/plataforma-trampoline.bin"
require(platform_probe.stat().st_size == 14 and sha(platform_probe) ==
        "9cbf33a29eed2c4affdf64cb5cf50127201ed7b467bf8b763585d350e6600d4c",
        "sonda do endereco de plataforma tem 14 bytes e hash fixado")

pwn_path = ROOT/"fase4/registros/pwn-blackb0x-20261231T154705.322707Z.json"
pwn = report(pwn_path)
require(pwn["resultado"] == "aprovado" and pwn["pwnd_checkm8"], "primeiro PWND documentado")
require("PWND:[checkm8]" in pwn_path.with_suffix(".log").read_text(), "marcador PWND no log")

probe_path = ROOT/"fase3/registros/probe-20261231T154756.json"
probe = report(probe_path)
probe_log = probe_path.with_suffix(".log").read_text()
require(probe["resultado"] == "aprovado", "sonda aprovada no JSON")
require("EXEC retorno=0xb372c67b esperado=0xb372c67b" in probe_log and
        "SONDA_APROVADA" in probe_log, "execucao Thumb em SRAM")

compact_path = ROOT/"fase4/registros/ibss-compact-20261231T161949.895102Z.json"
report(compact_path)
compact = compact_path.with_suffix(".log").read_text()
require(compact.count("iBSS conferida:") == 5, "cinco blocos da iBSS conferidos")
require("IBSS_E_TRAMPOLINE_CONFERIDOS" in compact and
        "IBSS_SALTO_SOLICITADO" in compact, "transporte iBSS/trampoline separado do salto")
require("SONDA_APROVADA" not in compact, "transporte iBSS nao declarado como Linux")

direct_attempt_path = ROOT/"fase4/registros/ibss-direct-memcheck-20261231T164058.689101Z.json"
direct_attempt = report(direct_attempt_path)
direct_attempt_log = direct_attempt_path.with_suffix(".log").read_text()
require(direct_attempt["returncode"] == 1 and "MEMCHECK_EXEC" not in direct_attempt_log and
        "IBSS_SALTO_SOLICITADO" not in direct_attempt_log,
        "primeira tentativa direta parou sem salto e com causa indeterminada")
memcheck_attempt_path = ROOT/"fase4/registros/ibss-memcheck-20261231T164216.482684Z.json"
memcheck_attempt = report(memcheck_attempt_path)
require(memcheck_attempt["returncode"] == 1 and
        "iBSS conferida:" not in memcheck_attempt_path.with_suffix(".log").read_text(),
        "memcheck com canal bloqueado nao executou bloco ou salto")
abi_attempt_path = ROOT/"fase4/registros/ibss-memcheck-verificado-20261231T165510.163526Z.json"
abi_attempt = report(abi_attempt_path)
require(abi_attempt["returncode"] == 1 and
        "MEMCHECK_EXEC rc=-1" in abi_attempt_path.with_suffix(".log").read_text() and
        "IBSS_SALTO_SOLICITADO" not in abi_attempt_path.with_suffix(".log").read_text(),
        "falha de retorno USB do memcheck ficou separada de divergencia e salto")
memcheck_ok_path = ROOT/"fase4/registros/ibss-memcheck-abi-20261231T170412.614431Z.json"
memcheck_ok = report(memcheck_ok_path)
memcheck_ok_log = memcheck_ok_path.with_suffix(".log").read_text()
require(memcheck_ok["returncode"] == 0 and "MEMCHECK_EXEC rc=0 retorno=0x00000000" in memcheck_ok_log and
        "MEMMOVE_VERIFICADO" in memcheck_ok_log and "MEMCHECK_CONCLUIDO" in memcheck_ok_log and
        "IBSS_SALTO_SOLICITADO" not in memcheck_ok_log,
        "memmove de 73728 bytes comprovado sem salto pelo modo exclusivo")
direct_quiesce_path = ROOT/"fase4/registros/ibss-direct-quiesce-final-20261231T171239.657970Z.json"
direct_quiesce = report(direct_quiesce_path)
require(direct_quiesce["returncode"] == 0 and
        "R0=0x00000000" in direct_quiesce_path.with_suffix(".log").read_text(),
        "retorno zero do salto preservado sem declarar execucao da iBSS")
fresh_path = ROOT/"fase4/registros/ibss-direct-fresh-address-20261231T172304.998287Z.json"
report(fresh_path)
require("EXEC resposta rc=-1" in fresh_path.with_suffix(".log").read_text() and
        "DIRECT_PROGRESS" not in fresh_path.with_suffix(".log").read_text(),
        "endereco novo eliminou resposta obsoleta do segundo EXEC")
recovery_path = ROOT/"fase4/registros/consulta-pos-direct-fresh-20261231T172351.514480Z.json"
recovery = report(recovery_path)
recovery_log = recovery_path.with_suffix(".log").read_text()
require("MODE: Recovery" in recovery_log and "SRTG: N/A" in recovery_log and
        "SRNM:[REDACTADO]" in recovery_log and "sanitizacao_adicional" in recovery,
        "Recovery sem SRTG preservado com SRNM redigido")
platform_probe_path = ROOT/"fase4/registros/platform-probe-20261231T174142.903417Z.json"
report(platform_probe_path)
require("EXEC retorno=0x3402eb20 esperado=0x34000000" in
        platform_probe_path.with_suffix(".log").read_text(),
        "endereco real do trampoline de plataforma preservado")
reset_old_path = ROOT/"fase4/registros/ibss-reset-10b329a-20261231T175220.303896Z.json"
report(reset_old_path)
require("comparação Thumb dos 69632 bytes" in reset_old_path.with_suffix(".log").read_text() and
        "IBSS_SALTO_SOLICITADO" in reset_old_path.with_suffix(".log").read_text(),
        "memmove da iBSS 10B329a preservado sem declarar execucao")

source = (ROOT/"fase3/scripts/a1469-loader.c").read_text()
require("code, (uint32_t)length" in source, "sonda usa comprimento do arquivo")
require("platform-probe" in source and "true, config->loadaddr" in source,
        "sonda mede o retorno de platform_get_boot_trampoline")
require("#define TRAMPOLINE_ADDRESS 0x34012000U" in source and
        "#define DIRECT_TRAMPOLINE_ADDRESS 0x34012200U" in source and
        "#define IBSS_SCRATCH_ADDRESS 0x34016000U" in source, "mapa compacto DFU")
require("direct_jump ? DIRECT_TRAMPOLINE_ADDRESS : TRAMPOLINE_ADDRESS" in source,
        "salto usa endereco novo para evitar cache da sonda anterior")
require("MEMMOVE_VERIFICADO" in source and "ibss-direct" in source, "ensaio direto implementado")
require("memcpy(trampoline, ibss_direct_payload, sizeof(trampoline))" in source,
        "salto ARM repete memmove depois do EXEC")
require(source.index("MEMMOVE_VERIFICADO") < source.index("SALTO_DIRETO_CONFERIDO"),
        "memmove validado antes do salto direto")
memcheck_segment = source[source.index("uint32_t copy_result"):source.index("/* Repete o memmove")]
require("read_memory" not in memcheck_segment and "memcmp" not in memcheck_segment,
        "destino copiado nao e corrompido por releitura DFU")
require("memcpy(trampoline, ibss_memcheck_payload, marker)" in source and
        "copy_result != 0" in source, "comparacao Thumb interna decide o memmove")
require("ibss-memcheck" in source and "MEMCHECK_CONCLUIDO" in source and
        source.index("MEMCHECK_CONCLUIDO") < source.index("SALTO_DIRETO_CONFERIDO"),
        "modo somente memcheck termina antes do salto")

memcheck_text = (ROOT/"fase3/config/ibss-memcheck-payload-8947.h").read_text()
memcheck = bytes(int(value, 0) for value in re.findall(r"0x[0-9a-fA-F]+", memcheck_text))
require(len(memcheck) == 108, "sonda de memmove tem 108 bytes")
require(hashlib.sha256(memcheck).hexdigest() ==
        "94ee9223a97e3c39187966f4bbb7f98d2f192f81744095553205f089b624e636",
        "hash da sonda de memmove")
memcheck_source = (ROOT/"fase3/config/ibss-memcheck-thumb.S").read_text()
require(memcheck_source.count("ldrb") == 2 and "bne.n .Lmismatch" in memcheck_source and
        "movs r0, #0" in memcheck_source and "movs r0, #1" in memcheck_source,
        "sonda compara cada byte e diferencia sucesso de divergencia")
require("push {r4, r5, lr}" in memcheck_source and memcheck_source.count("pop {r4, r5, pc}") == 2,
        "sonda preserva R4/R5 exigidos pelo handler Checkm8")
direct_text = (ROOT/"fase3/config/ibss-direct-payload-8947.h").read_text()
direct = bytes(int(value, 0) for value in re.findall(r"0x[0-9a-fA-F]+", direct_text))
require(len(direct) == 140, "trampoline direto tem 140 bytes")
require(hashlib.sha256(direct).hexdigest() ==
        "0bc1b581bccec27fabf828d123381690ec1cc6d381de7bade778f4961bb7f665",
        "hash do trampoline direto")
direct_source = (ROOT/"fase3/config/ibss-direct-thumb.S").read_text()
require(direct_source.index("blx r4") < direct_source.index("usb_quiesce_no_free") <
        direct_source.index("arch_cpu_quiesce") < direct_source.index("dsb sy") <
        direct_source.index("isb sy") < direct_source.index("cpsid if") <
        direct_source.index("bx r0"),
        "memmove, USB/CPU quiesce, DSB, ISB, CPSID if e BX R0 no salto")
require(direct_source.count("MARK ") == 4 and "DIRECT_PROGRESS" in source,
        "tres marcos instrumentam entrada, copia e salto")
require("platform_get_boot_trampoline" not in direct_source and
        "platform_bootprep" not in direct_source and "bx r0" in direct_source,
        "ensaio 10B329a entra diretamente no reset vector")

payload_text = (ROOT/"fase3/config/bootkit-payload-8947.h").read_text()
payload = bytes(int(value, 0) for value in re.findall(r"0x[0-9a-fA-F]+", payload_text))
require(len(payload) == 140, "trampoline tem 140 bytes")
require(hashlib.sha256(payload).hexdigest() ==
        "8eb4acc2df63dea58b8e9dcd560ee8d92801ae60089d8cc415deb4790e1b1358", "hash do trampoline")

for relative in ["fase3/saida/macos/a1469-loader", "fase3/saida/macos/gaster",
                 "fase4/saida/blackb0x-pwn", "fase4/saida/blackb0x-ibss",
                 "fase4/saida/linux-direto", "fase4/saida/checkm8_bootkit",
                 "fase4/saida/iBoot32Patcher"]:
    data = (ROOT/relative).read_bytes()
    require(data[:4] == b"\xcf\xfa\xed\xfe" and data[4:8] == b"\x0c\x00\x00\x01",
            f"Mach-O arm64: {relative}")

for relative in ["fase4/scripts/blackb0x-ibss.c", "fase4/scripts/linux-direto.c",
                 "fase4/scripts/compilar-blackb0x-ibss.sh"]:
    require((ROOT/relative).is_file(), f"fonte do boot direto: {relative}")

for log in (ROOT/"fase4/registros").glob("*.log"):
    text = log.read_text(errors="replace")
    require(not re.search(r"(?:ECID|NONC):\s*(?:0x)?[0-9A-Fa-f]{6,}", text),
            f"sem ECID/NONC exposto: {log.name}")
    for value in re.findall(r"SRNM:\s*(\[[^]]*\]|[^\s]+)", text):
        require(value in ("[REDACTADO]", "N/A"), f"SRNM sanitizado: {log.name}")

ci = ROOT/".trabalho/fase4/firmware-ci/iBSS-AppleTV3,2_12H1006"
if ci.is_file():
    require(sha(ci) == "dfa202b33c193500f9c754ab13211397022af49c93f1450d00743473d0b497ee",
            "iBSS local identica a referencia CI")
else:
    print("nota: artefato CI local ausente; ele nao e versionado e nao foi exigido.")

diary = (ROOT/"docs/DIARIO-4.md").read_text()
require("ibss-direct" in diary and "73.728 bytes" in diary, "diario cobre o estado final")
require((ROOT/"fase4/README.md").is_file(), "guia de retomada presente")
print(f"FASE4_OK: {checks} verificacoes; Linux fisico ainda nao declarado.")
