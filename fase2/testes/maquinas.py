#!/usr/bin/python3
"""Executa um Linux ARM em QEMU sem USB físico, discos, rede externa ou firmware Apple."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import socket
import subprocess as sp
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT/'.trabalho'
PHASE = ROOT/'fase2'
REG = PHASE/'registros'
HOST = WORK/'host/usr'
Q = WORK/'fase2/qemu'
sys.path.insert(0, str(ROOT/'testes'))
from qemu import scrub


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('machine', choices=['j33i-lab', 'vexpress-a9'])
    arg.add_argument('profile', choices=['j33i', 'bancada'])
    arg.add_argument('--usb', action='store_true', help='CDC e ACM apenas com dummy_hcd')
    arg.add_argument('--duracao', type=int, default=2)
    arg.add_argument('--wdt', action='store_true', help='Usar o contador de 32 bits como relógio Linux')
    arg.add_argument('--falha-wdt', action='store_true', help='Simular -EBUSY no registro do watchdog da bancada')
    arg.add_argument('--ethernet', action='store_true', help='MAC interno ao modelo, sem acesso à LAN')
    arg.add_argument('--perder-irq', action='store_true', help='Suprimir as 127 primeiras conclusões no MAC de laboratório')
    arg.add_argument('--frequencias', action='store_true', help='Alternar frequências apenas no PMGR de laboratório')
    arg.add_argument('--partida', action='store_true', help='Executar entry-stub e carregador antes da zImage')
    a = arg.parse_args()
    if a.usb and a.profile != 'bancada':
        arg.error('USB simulado exige o perfil bancada')
    if a.perder_irq and (a.profile != 'bancada' or not a.ethernet):
        arg.error('A rajada exige --ethernet e bancada')
    if a.falha_wdt and (a.profile != 'bancada' or not a.wdt or a.ethernet):
        arg.error('A falha de registro exige bancada --wdt sem MAC')
    if not 1 <= a.duracao <= 1200:
        arg.error('a duração precisa estar entre 1 e 1200 segundos')
    model = a.machine == 'j33i-lab'
    if (a.wdt or a.frequencias or a.ethernet) and not model:
        arg.error('WDT e PMGR só existem na placa j33i-lab')
    if a.partida and (not model or a.profile != 'j33i' or
                      any((a.usb, a.wdt, a.falha_wdt, a.ethernet, a.perder_irq, a.frequencias))):
        arg.error('--partida exige j33i-lab j33i, sem instrumentos adicionais')
    dest = PHASE/'saida'/a.profile
    kernel = dest/'zImage'
    dtb = PHASE/'saida/virtual/j33i-lab.dtb' if model else dest/'vexpress-v2p-ca9.dtb'
    if a.ethernet:
        dtb = dtb.with_name('j33i-lab-fe.dtb')
    if a.falha_wdt:
        dtb = dtb.with_name('j33i-lab-wdt.dtb')
    boot_image = kernel
    bundle_lab = None
    if a.partida:
        # O DTB virtual só troca o console e os periféricos de laboratório.
        # A entrada e a zImage são as mesmas; o carregador de laboratório omite
        # somente o HDMI, pois RGBOUT e o transmissor não existem no modelo.
        bundle_lab = WORK/'fase2/partida-lab/boot-bundle-s5l8947x-j33iap.bin'
        env = dict(os.environ, BOOT_HDMI='0')
        sp.run([str(PHASE/'scripts/empacotar-j33i.sh'), str(dtb), str(bundle_lab)], check=True, env=env)
        boot_image = bundle_lab
    version = '7.3.11-a1469-' + ('lab' if a.profile == 'bancada' else 'r2')
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S.%fZ')
    log = REG/f'boot-{a.machine}-{a.profile}-{stamp}.log'
    REG.mkdir(exist_ok=True)
    WORK.mkdir(exist_ok=True)
    print(log, flush=True)
    for check in {dest, dtb.parent}:
        sp.run(['sha256sum', '--quiet', '-c', 'SHA256SUMS'], check=True, cwd=check)
    exe = Q/'build/qemu-system-arm' if model else HOST/'bin/qemu-system-arm'
    uart = '0x32500000' if model else '0x10009000'
    args = [str(exe), '-L', str(HOST/'share/qemu'), '-machine', a.machine, '-cpu', 'cortex-a9',
            '-m', '496' if model else '512', '-smp', '1', '-display', 'none', '-serial', 'stdio',
            '-nic', 'none']
    if a.partida:
        # Reproduzir a carga alta usada pelo carregador anterior. O atalho
        # -kernel usaria 0x80010000 e a autocópia sobrescreveria a entrada.
        args += ['-device', f'loader,file={boot_image},addr=0x8fe00000,cpu-num=0', '-no-reboot']
    else:
        args += ['-kernel', str(boot_image), '-dtb', str(dtb), '-no-reboot',
                 '-append', 'earlycon=pl011,mmio32,' + uart +
                 ' console=ttyAMA0,115200 rdinit=/init panic=-1 loglevel=7' +
                 ' g_cdc.host_addr=02:10:5a:33:00:01 g_cdc.dev_addr=02:10:5a:33:00:02']
    if a.ethernet:
        args[args.index('-machine')+1] += ',fe-loopback=on'
    if a.perder_irq:
        args[args.index('-machine')+1] += ',fe-lost-irq=on'
    if a.wdt:
        args[-1] += ' clocksource=apple-wdt-24m'
    if not model:
        args += ['-audio', 'none']
    lib = os.pathsep.join(str(d/'lib/x86_64-linux-gnu') for d in (Q/'deps/usr', HOST))
    env = dict(os.environ, LD_LIBRARY_PATH=lib)
    meta = {'data_utc': stamp, 'maquina': a.machine, 'perfil': a.profile, 'usb': a.usb,
            'duracao': a.duracao, 'resultado': 'falha', 'zImage': digest(kernel),
            'dtb': digest(dtb), 'qemu': digest(exe), 'versao': version,
            'wdt': a.wdt, 'frequencias': a.frequencias, 'ethernet':a.ethernet,
             'perder_irq':a.perder_irq, 'falha_wdt':a.falha_wdt, 'partida':a.partida}
    if a.partida:
        meta['bundle_laboratorio'] = digest(bundle_lab)
        meta['bundle_fisico'] = digest(dest/'boot-bundle-s5l8947x-j33iap.bin')
        meta['carga_inicial'] = '0x8fe00000'
        meta['hdmi_prekernel_laboratorio'] = False

    with tempfile.TemporaryDirectory(prefix='lab-', dir='/tmp') as temp:
        raw = Path(temp)/'serial'
        monitor = Path(temp)/'monitor'
        args += ['-monitor', f'unix:{monitor},server=on,wait=off' if model else 'none']
        with raw.open('wb') as stream:
            start = time.monotonic()
            vm = sp.Popen(args, stdin=sp.PIPE, stdout=stream, stderr=sp.STDOUT, env=env)
            def serial():
                return raw.read_bytes().decode('utf-8', 'replace').replace('\r', '')
            def emit(cmd):
                vm.stdin.write(cmd.encode() + b'\n')
                vm.stdin.flush()
            def wait_for(key, seconds):
                end = time.monotonic() + seconds
                while time.monotonic() < end:
                    out = serial()
                    if key in out:
                        return
                    if vm.poll() is not None or 'Kernel panic' in out or 'FALHA_COMANDO' in out:
                        break
                    time.sleep(0.10)
                raise RuntimeError('Sem confirmação ' + key)
            def check(cmd, token, limit=12):
                emit(cmd + " && printf 'APROVADO_%s\\n' " + token +
                     " || printf 'FALHA_%s\\n' COMANDO")
                wait_for('APROVADO_' + token, limit)
            def read_model(base=0x10000010, count=6):
                with socket.socket(socket.AF_UNIX) as mon:
                    mon.settimeout(3)
                    mon.connect(str(monitor))
                    mon.recv(1024)
                    mon.sendall(f'xp /{count}wx {base:#x}\n'.encode())
                    buf = b''
                    until = time.monotonic() + 3
                    while time.monotonic() < until:
                        frag = mon.recv(8192)
                        if not frag:
                            break
                        buf += frag
                        values = []
                        for row in re.findall(rb'(?m)^[a-fA-F0-9]{8,16}:((?: 0x[a-fA-F0-9]{8})+)', buf):
                            values.extend(int(n,16) for n in row.split())
                        if len(values) >= count:
                            return values[:count]
                raise RuntimeError('HMP sem os contadores do modelo')
            def sample():
                wdt = read_model(0x3f103020, 1)[0]
                low, _, high = read_model(0x3f200020, 3)
                count, lo, hi, now, _, nlo, nhi, wraps = read_model(0x10000060, 8)
                removed, restored = (hi << 32) | lo, (nhi << 32) | nlo
                meta.setdefault('amostras', []).append({
                    'host_s': round(time.monotonic()-start, 5), 'wdt': wdt,
                    'aic64': (high << 32) | low, 'espelho_wdt':now,
                    'escritas':count,'antigos':removed,'novos':restored,'voltas_naturais':wraps,
                    'wdt_compensado':now + removed - restored + (wraps << 32)})
            try:
                wait_for('a1469-ram#', 40)
                meta['prompt_s'] = round(time.monotonic()-start, 3)
                expected = 'J33i laboratorio QEMU' if model else 'V2P-CA9'
                check('test "$(cat /run/placa)" = "'+expected+'" && test "$(uname -r)" = '+version+
                      ' && test "$(uname -m)" = armv7l && diagnostico', 'IDENTIDADE')
                check('ls /dev/tty[A-Z]*; ls /sys/class/net; cat /proc/sys/kernel/tainted', 'INVENTARIO')
                taint = '262144' if a.profile == 'bancada' else '0'
                check('test "$(cat /proc/sys/kernel/tainted)" = '+taint, 'TAINT')
                if model:
                    cs = 'apple-wdt-24m' if a.wdt else 'apple-aic1-time'
                    check('test "$(cat /sys/devices/system/clocksource/clocksource0/current_clocksource)" = '+
                          cs + ' && test "$(cat /sys/devices/system/clockevents/clockevent0/current_device)"'
                          ' = apple-aic1-timer', 'RELOGIOS')
                    if a.falha_wdt:
                        if 'WDT_LAB_EBUSY' not in serial() or 'could not register /dev/watchdog: -16' not in serial():
                            raise RuntimeError('Falha de registro do watchdog não simulada')
                        check('test ! -e /dev/watchdog && test ! -e /dev/watchdog0', 'REGISTRO_WDT_AUSENTE')
                    else:
                        check('test -c /dev/watchdog && grep -qx 60 /sys/class/watchdog/watchdog0/timeout',
                              'REGISTRO_WDT')
                    if a.frequencias:
                        check('cd /sys/devices/system/cpu/cpu0/cpufreq && echo userspace > scaling_governor',
                              'GOVERNADOR')
                        for khz in ('212500', '425000', '850000'):
                            check('echo '+khz+' > scaling_setspeed && cat scaling_cur_freq && '
                                  'test "$(cat scaling_cur_freq)" = '+khz, 'PMGR_'+khz)
                        check('echo ondemand > scaling_governor && cd /root', 'RESTAURA_PMGR')
                    meta['antes'] = read_model()
                if a.usb:
                    check('teste-enlace', 'USB', 50)
                if a.ethernet:
                    meta['fe_inicio'] = read_model(0x10000028, 14)
                    check('test -e /sys/class/net/eth0 && ip link set dev eth0 up', 'MAC_UP')
                    check('for n in 1 2 3 4 5 6; do grep -qx 1 /sys/class/net/eth0/carrier && break; sleep 1; done; '
                          'for item in carrier speed duplex; do echo "$item"; cat /sys/class/net/eth0/$item; done; '
                          'grep -qx 1 /sys/class/net/eth0/carrier && grep -qx 100 /sys/class/net/eth0/speed && '
                          'grep -qx full /sys/class/net/eth0/duplex', 'LINK_100_FULL')
                    if a.profile == 'bancada':
                        check('teste-mac' + (' --rajada' if a.perder_irq else ''), 'FE_LOOPBACK', 40)
                    check('cat /proc/net/dev && cat /proc/interrupts', 'CONTADORES')
                    meta['fe_ativo'] = read_model(0x10000028, 14)
                    check('ip link set dev eth0 down && ip link set dev eth0 up && sleep 2 && '
                          'grep -qx 1 /sys/class/net/eth0/carrier', 'MAC_REABERTO')
                    if a.profile == 'bancada':
                        check('teste-mac', 'FE_SEGUNDA_PASSAGEM', 40)
                    meta['fe_final'] = read_model(0x10000028, 14)
                    meta['fe_suprimidos'] = read_model(0x10000070, 1)[0]
                    if meta['fe_suprimidos'] != (127 if a.perder_irq else 0):
                        raise RuntimeError('Contagem incorreta das notificações suprimidas')
                    check('ip link set dev eth0 down', 'MAC_DOWN')
                    counts = meta['fe_final']
                    if (counts[0] != 15 or not counts[1] or not counts[2] or
                        counts[5] or counts[6] or counts[11] or counts[12] or
                        (a.profile == 'bancada' and (counts[3] != counts[4] or
                         counts[3] != 1024 or counts[7] != counts[8] or not counts[13]))):
                        raise RuntimeError('Inconsistência nos contadores do MAC emulado')
                start_wait = time.monotonic()
                if a.wdt:
                    sample()
                    emit("cat /proc/uptime; sleep " + str(a.duracao) + "; cat /proc/uptime && printf 'APROVADO_%s\\n' TEMPO")
                    nxt = 1
                    while 'APROVADO_TEMPO' not in serial():
                        elapsed = time.monotonic() - start_wait
                        if vm.poll() is not None or elapsed > a.duracao + 15:
                            raise RuntimeError('Faltou terminar o teste do WDT')
                        if elapsed >= nxt:
                            sample()
                            nxt = elapsed + (.35 if meta['amostras'][-1]['wdt'] > 2**32 - 10*24000000 else 5)
                        time.sleep(.08)
                    sample()
                else:
                    check("cat /proc/uptime; sleep " + str(a.duracao) + "; cat /proc/uptime", 'TEMPO', a.duracao + 15)
                meta['intervalo_host_s'] = round(time.monotonic()-start_wait, 3)
                up = [float(x) for x in re.findall(r'^(\d+\.\d+) \d+\.\d+$', serial(), re.M)]
                if len(up) != 2 or not (a.duracao - .03 <= up[1] - up[0] < a.duracao + 2):
                    raise RuntimeError(f'Medição de tempo divergente {up}')
                meta['uptime_s'] = up
                if model:
                    meta['depois'] = read_model()
                    if a.wdt:
                        pairs = list(zip(meta['amostras'], meta['amostras'][1:]))
                        ticks = meta['amostras'][-1]['wdt_compensado'] - meta['amostras'][0]['wdt_compensado']
                        elapsed = ticks / 24000000
                        meta['intervalo_wdt_s'] = round(elapsed, 5)
                        meta['voltas_wdt'] = meta['amostras'][-1]['voltas_naturais'] - meta['amostras'][0]['voltas_naturais']
                        meta['rearmes'] = meta['amostras'][-1]['escritas'] - meta['amostras'][0]['escritas']
                        meta['quedas_observadas'] = sum(int(v['wdt'] < u['wdt']) for u,v in pairs)
                        meta['intervalo_aic_s'] = round((meta['amostras'][-1]['aic64'] -
                                                        meta['amostras'][0]['aic64']) / 24000000, 5)
                        expected_wraps = int((meta['amostras'][0]['espelho_wdt'] +
                                              elapsed * 24000000) // 2**32) if a.falha_wdt else 0
                        if (abs(elapsed - meta['intervalo_host_s']) > .4 or
                            abs(elapsed - meta['intervalo_aic_s']) > .03 or
                            any(v['wdt_compensado'] <= u['wdt_compensado'] for u,v in pairs) or
                            (a.falha_wdt and meta['rearmes'] != 0) or
                            (not a.falha_wdt and meta['rearmes'] < a.duracao // 30) or
                            meta['voltas_wdt'] != expected_wraps):
                            raise RuntimeError('Intervalo de WDT divergente')
                check('test ! -e /dev/mtd0 && test ! -e /dev/nand0', 'SEM_NAND')
                check('test "$(cat /proc/sys/kernel/tainted)" = '+taint, 'TAINT_FINAL')
                emit('reboot -f' if model else 'poweroff -f')
                meta['saida_qemu'] = vm.wait(timeout=12)
                data = serial()
                if meta['saida_qemu'] != 0 or re.search(r'Kernel panic|WARNING: CPU|BUG: |not ok \d+', data):
                    raise RuntimeError('Falha no Linux ou QEMU')
                if a.profile == 'bancada':
                    meta['kunit'] = {}
                    for suite,n in (('s5l-fe-a1469',5),('s5l-usb-phy-a1469',3),('s5l-video-a1469',4)):
                        if not re.search(r'ok \d+ '+suite, data) or (
                                f'# {suite}: pass:{n} fail:0 skip:0 total:{n}' not in data):
                            raise RuntimeError('KUnit incompleto em '+suite)
                        meta['kunit'][suite] = n
                elif 's5l-fe-a1469:' in data:
                    raise RuntimeError('KUnit no perfil incorreto')
                if model:
                    if meta['depois'][0] <= meta['antes'][0] or meta['depois'][4] <= meta['antes'][4]:
                        raise RuntimeError('Sem novos eventos AIC de timer ou UART')
                meta['resultado'] = 'aprovado'
            except Exception as ex:
                meta['erro'] = str(ex)
                if a.ethernet and vm.poll() is None:
                    try:
                        meta['fe_erro'] = read_model(0x10000028, 14)
                        meta['fe_suprimidos'] = read_model(0x10000070, 1)[0]
                    except (OSError, RuntimeError):
                        pass
                raise
            finally:
                if vm.poll() is None:
                    vm.terminate()
                    try:
                        vm.wait(timeout=3)
                    except sp.TimeoutExpired:
                        vm.kill()
                        vm.wait()
                meta['tempo_real_s'] = round(time.monotonic()-start, 3)
                log.write_text(scrub(serial()), encoding='utf-8')
                meta['sha256_log'] = digest(log)
                log.with_suffix('.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
                print({k:v for k,v in meta.items() if k != 'amostras'}, flush=True)


if __name__ == '__main__':
    run()
