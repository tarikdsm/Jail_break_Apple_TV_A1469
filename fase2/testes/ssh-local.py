#!/usr/bin/python3
"""Testa a zImage j33i da segunda etapa e o initramfs em uma VExpress, sem acesso ao USB real."""
import datetime as dt
import argparse
import hashlib
import os
from pathlib import Path
import re
import socket
import subprocess as sp
import tempfile
import time

BASE = Path(__file__).resolve().parents[2]
WORK = BASE / '.trabalho'
OUT = BASE / 'fase2/saida/j33i'
BIN = WORK / 'host/usr'
NOW = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%d-%H%M%S')
LOGS = BASE / 'fase2/registros'
LOGS.mkdir(exist_ok=True)


def scrub(text):
    text = re.sub(r'\x1b\[[0-9;?]*[a-zA-Z]', '', text.replace('\r', ''))
    text = re.sub(r'(ssh-ed25519) AAA[\w+/=]+', r'\1 [chave pública omitida]', text)
    text = re.sub(r'SHA256:[^\s]+', '[impressão omitida]', text)
    return re.sub(r'(?i)(?:[0-9a-f]{2}:){5}[0-9a-f]{2}', '[MAC virtual omitido]', text)


def test():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--somente-console', action='store_true',
                     help='testa sem chave privada, sem encaminhar portas e sem conectar a VM à rede')
    console_only = cli.parse_args().somente_console
    status = LOGS / f'ssh-local-{NOW}.txt'
    logfile = LOGS / f'ssh-local-{NOW}.log'
    def record(line):
        print(line, flush=True)
        with status.open('a', encoding='utf-8') as stream:
            stream.write(line.rstrip() + '\n')
    record(f'Teste QEMU, sem Apple TV física. Início UTC {NOW}')
    record('SHA256 zImage = ' + hashlib.sha256((OUT/'zImage').read_bytes()).hexdigest())
    sp.run(['sha256sum', '--quiet', '-c', 'SHA256SUMS'], check=True, cwd=OUT)
    WORK.mkdir(exist_ok=True)
    port = None
    nic = 'none'
    if console_only:
        record('Somente console. Sem interface de rede e sem acesso à chave do projeto.')
    else:
        if not (WORK / 'chaves/cliente').is_file():
            raise SystemExit('Chave local ausente. Para testar a imagem arquivada, use --somente-console.')
        with socket.socket() as probe:
            probe.bind(('127.0.0.1', 0))
            port = probe.getsockname()[1]
        nic = f'user,model=lan9118,restrict=on,hostfwd=tcp:127.0.0.1:{port}-:22'
    exe = BIN / 'bin/qemu-system-arm'
    qemu = [str(exe), '-L', str(BIN/'share/qemu')] if exe.is_file() else ['qemu-system-arm']
    args = [
        *qemu,
        '-machine', 'vexpress-a9', '-cpu', 'cortex-a9', '-m', '512', '-smp', '1',
        '-display', 'none', '-audio', 'none', '-monitor', 'none', '-serial', 'stdio',
        '-nic', nic,
        '-kernel', str(OUT / 'zImage'), '-dtb', str(OUT / 'vexpress-v2p-ca9.dtb'),
        '-append', 'earlycon=pl011,mmio32,0x10009000 console=ttyAMA0,115200 rdinit=/init panic=-1 loglevel=7',
        '-no-reboot',
    ]
    env = dict(os.environ, LD_LIBRARY_PATH=str(BIN / 'lib/x86_64-linux-gnu'))
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        raw = Path(tmp) / 'serial'
        host = Path(tmp) / 'known_hosts'
        ssh = ['ssh', '-F', '/dev/null', '-p', str(port), '-i', str(WORK / 'chaves/cliente'),
               '-o', 'BatchMode=yes', '-o', 'IdentitiesOnly=yes', '-o', 'IdentityAgent=none',
               '-o', 'StrictHostKeyChecking=yes', '-o', 'ConnectTimeout=6',
               '-o', 'GlobalKnownHostsFile=/dev/null', '-o', f'UserKnownHostsFile={host}',
               'root@127.0.0.1']
        with raw.open('wb') as stream:
            start = time.monotonic()
            vm = sp.Popen(args, stdin=sp.PIPE, stdout=stream, stderr=sp.STDOUT, env=env)
            def serial():
                return raw.read_bytes().decode('utf-8','replace').replace('\r','')
            def wait_for(text, seconds):
                end = time.monotonic() + seconds
                while time.monotonic() < end:
                    if text in serial():
                        return
                    if vm.poll() is not None:
                        break
                    time.sleep(0.1)
                raise RuntimeError(f'Sem a mensagem {text!r} no console. Consulte {logfile.name}.')
            try:
                if console_only:
                    wait_for('a1469-ram#', 45)
                    record(f'Prompt em {time.monotonic()-start:.2f} s de tempo real do host.')
                    vm.stdin.write(b"""test "$(cat /run/placa)" = V2P-CA9 && test "$(uname -r)" = 7.3.11-a1469-r2 && test "$(uname -m)" = armv7l && test "$(cat /proc/sys/kernel/tainted)" = 0 && diagnostico && printf 'SERIAL_SOZINHA_%s\\n' OK\n""")
                    vm.stdin.flush()
                    wait_for('SERIAL_SOZINHA_OK', 15)
                    if any(w in serial() for w in ['WARNING:', 'Kernel panic', 'Oops:', 'Call trace:', 'BUG:']):
                        raise RuntimeError('O kernel emitiu um alerta')
                    vm.stdin.write(b'poweroff -f\n')
                    vm.stdin.flush()
                    if vm.wait(timeout=12) != 0 or 'Power down' not in serial():
                        raise RuntimeError('Falha ao desligar a máquina virtual')
                    record('OK. Console, CPU ARMv7, placa virtual, diagnóstico, desligamento sem usar SSH.')
                    return
                wait_for('SSH_PRONTO 10.0.2.15', 45)
                wait_for('a1469-ram#', 8)
                record(f'Boot até SSH e prompt em {time.monotonic()-start:.2f} s de tempo real do host.')
                pub = re.search(r'(ssh-ed25519 AAA[A-Za-z0-9+/=]+)', serial())
                if not pub:
                    raise RuntimeError('Console não informou a chave de host')
                host.write_text(f'[127.0.0.1]:{port} {pub[1]}\n')
                # O marcador é produzido pelo comando, nunca pelo eco da linha de entrada.
                vm.stdin.write(b"printf 'SERIAL_%s\\n' OK; uname -r\n")
                vm.stdin.flush()
                wait_for('SERIAL_OK', 12)
                record('Console serial interativo respondeu ao comando.')
                script = r'''set -eu
test "$(cat /run/placa)" = V2P-CA9
test "$(uname -m)" = armv7l
test "$(uname -r)" = 7.3.11-a1469-r2
test "$(id -u)" = 0
test ! -e /dev/mtd0
test ! -e /dev/nand0
test ! -e /sbin/teste-enlace
test ! -e /sbin/teste-mac
test ! -e /dev/ttyACM0
test "$(awk '/^processor/ {n++} END {print n}' /proc/cpuinfo)" = 1
test "$(awk '$2 == "/" {print $3}' /proc/mounts)" = rootfs
test "$(cat /proc/sys/kernel/tainted)" = 0
test "$(ps | grep -c '[[:space:]]/bin/sh -i$')" = 1
test -s /run/dropbear.pid
test -s /root/.ssh/authorized_keys
echo "Teste de escrita em RAM" >/tmp/prova
test "$(cat /tmp/prova)" = "Teste de escrita em RAM"
rm /tmp/prova
diagnostico
echo SSH_E_RAM_OK'''
                reply = sp.run(ssh+[script], capture_output=True, timeout=18, text=True)
                record(scrub(reply.stdout + reply.stderr))
                if reply.returncode != 0 or 'SSH_E_RAM_OK' not in reply.stdout:
                    raise RuntimeError(f'Comando remoto falhou ({reply.returncode})')
                time.sleep(2)
                if serial().count('Execute diagnostico para conferir o sistema.') != 1:
                    raise RuntimeError('O console está sendo reiniciado indevidamente')
                if any(w in serial() for w in ['WARNING:', 'Kernel panic', 'Oops:', 'Call trace:', 'BUG:']):
                    raise RuntimeError('O kernel emitiu um alerta')
                vm.stdin.write(b'poweroff -f\n')
                vm.stdin.flush()
                if vm.wait(timeout=12) != 0 or 'Power down' not in serial():
                    raise RuntimeError('Falha ao desligar a máquina virtual')
                record('OK. Um núcleo, um shell, nenhuma taint, SSH por chave, raiz em RAM e desligamento da VM.')
            except Exception as e:
                record(f'FALHOU. {e}')
                raise
            finally:
                if vm.poll() is None:
                    vm.terminate()
                    try:
                        vm.wait(timeout=3)
                    except sp.TimeoutExpired:
                        vm.kill()
                        vm.wait()
                logfile.write_text(scrub(serial()))
                record('Console em ' + str(logfile.relative_to(BASE)))


if __name__ == '__main__':
    test()
