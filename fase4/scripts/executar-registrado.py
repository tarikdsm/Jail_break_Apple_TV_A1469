#!/usr/bin/env python3
"""Executa um comando, preserva log privado e publica versao sem ECID."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]


def main():
    if len(sys.argv) < 4:
        raise SystemExit("uso: executar-registrado.py ACAO TIMEOUT_S COMANDO [ARG ...]")
    action, timeout_text = sys.argv[1:3]
    command = sys.argv[3:]
    timeout = int(timeout_text)
    if not re.fullmatch(r"[a-z0-9-]+", action) or not 1 <= timeout <= 900:
        raise SystemExit("acao ou timeout invalido")
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    private = ROOT/".trabalho/fase4/registros"
    public = ROOT/"fase4/registros"
    private.mkdir(parents=True, exist_ok=True)
    public.mkdir(parents=True, exist_ok=True)
    report = {
        "data_utc": stamp,
        "executor": "Kimi K3.1 Pro",
        "acao": action,
        "comando": command,
        "timeout_s": timeout,
        "resultado": "falha",
    }
    try:
        process = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 timeout=timeout, env=os.environ.copy())
        output = process.stdout.decode("utf-8", "replace")
        report["returncode"] = process.returncode
        report["resultado"] = "retorno_zero" if process.returncode == 0 else "falha"
    except subprocess.TimeoutExpired as error:
        output = error.stdout or b""
        if isinstance(output, bytes):
            output = output.decode("utf-8", "replace")
        output += f"\nTIMEOUT_{timeout}S\n"
        report["erro"] = f"TimeoutExpired: comando excedeu {timeout} segundos"
    raw = private/f"{action}-{stamp}.raw.log"
    raw.write_text(output, encoding="utf-8")
    clean = re.sub(r"ECID:\s*(?:0x)?[0-9A-Fa-f]+", "ECID:[REDACTADO]", output)
    clean = re.sub(r"NONC:\s*(?:0x)?[0-9A-Fa-f]+", "NONC:[REDACTADO]", clean)
    clean = re.sub(r"SRNM:\s*(?:\[[^\]\r\n]*\]|[^\s]+)", "SRNM:[REDACTADO]", clean)
    clean = re.sub(r"\(\d{6,}\)", "([REDACTADO])", clean)
    log = public/f"{action}-{stamp}.log"
    log.write_text(clean, encoding="utf-8")
    report["fim_utc"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    report["sha256_log_sanitizado"] = hashlib.sha256(log.read_bytes()).hexdigest()
    report_path = public/f"{action}-{stamp}.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(clean, end="")
    print(report_path)
    return 0 if report["resultado"] == "retorno_zero" else 1


if __name__ == "__main__":
    raise SystemExit(main())
