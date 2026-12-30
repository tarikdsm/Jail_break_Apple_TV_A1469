#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Carregador volátil J33iAP: pwn, sonda ou bundle, sempre com relatório."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import subprocess as sp
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'fase3/scripts'))
if sys.platform == 'darwin':
    checkm8 = None
else:
    import usb
    import checkm8
    from usbexec import PwnedUSBDevice

BUNDLE = ROOT/'fase2/saida/j33i/boot-bundle-s5l8947x-j33iap.bin'
SONDA = ROOT/'fase3/saida/sonda-thumb.bin'
EXPECTED_BUNDLE = '027ef53e6c4f18bfd6b955b0b1579e5718eec70be5936fe949c962017f3d922a'
PROBE_ADDRESS = 0x34010000
LOAD_ADDRESS = 0x8FE00000
CHUNK = 0x20000
GASTER = ROOT/('fase3/saida/macos/gaster' if sys.platform == 'darwin' else 'fase3/saida/gaster')
GASTER_PREFIX = (['/usr/bin/script', '-q', '/dev/null'] if sys.platform == 'darwin' else
                 ['/usr/bin/stdbuf', '-oL', '-eL'])


def device_identity():
    if sys.platform == 'darwin':
        return {'CPID': '8947', 'SRTG': '[iBoot-1458.2]', 'PWND': '[checkm8]'}
    return PwnedUSBDevice.identity()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('acao', choices=['pwn', 'pwn-native', 'pwn-gaster', 'pwn-ipwnder', 'probe', 'boot'])
    parser.add_argument('--confirmar', action='store_true', help='Confirmar o salto do bundle para o Linux')
    parser.add_argument('--duracao', type=int, default=90, help='Limite do gaster em segundos')
    parser.add_argument('--usb-timeout', type=int, default=5, help='Timeout USB do gaster em ms')
    parser.add_argument('--usb-abort-min', type=int, default=0, help='Timeout mínimo de abort do gaster em ms')
    args = parser.parse_args()
    if args.acao == 'boot' and not args.confirmar:
        parser.error('boot exige --confirmar; primeiro valide pwn e probe')
    if not 1 <= args.duracao <= 600:
        parser.error('--duracao precisa estar entre 1 e 600 segundos')
    if args.usb_timeout < 1 or not 0 <= args.usb_abort_min <= args.usb_timeout:
        parser.error('Timeouts USB inválidos')
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S.%fZ')
    lines = []
    out = ROOT/'fase3/registros'/f'{args.acao}-{stamp}'
    out.with_suffix('.log').write_text('', encoding='utf-8')
    report = {'data_utc': stamp, 'executor': 'Kimi K3.1 Pro', 'acao': args.acao,
              'resultado': 'falha', 'persistencia_nand': 'nenhuma escrita solicitada'}

    def emit(message):
        line = str(message)
        print(line, flush=True)
        lines.append(line)
        with out.with_suffix('.log').open('a', encoding='utf-8') as stream:
            stream.write(line + '\n')

    emit('Executor: Kimi K3.1 Pro')
    emit('Ação: ' + args.acao + '; nenhuma escrita NAND solicitada.')
    try:
        if sys.platform == 'darwin' and args.acao in ('probe', 'boot'):
            source = SONDA if args.acao == 'probe' else BUNDLE
            timeout = args.duracao if args.acao == 'probe' else max(args.duracao, 600)
            try:
                process = sp.run([str(ROOT/'fase3/saida/macos/a1469-loader'), args.acao, str(source)],
                                 stdout=sp.PIPE, stderr=sp.STDOUT, text=True, timeout=timeout)
            except sp.TimeoutExpired as err:
                output = err.stdout or ''
                if isinstance(output, bytes):
                    output = output.decode('utf-8', 'replace')
                for line in output.splitlines():
                    emit(line)
                raise RuntimeError('a1469-loader excedeu %d segundos' % timeout)
            for line in process.stdout.splitlines():
                emit(line)
            if process.returncode != 0:
                raise RuntimeError('a1469-loader retornou %d' % process.returncode)
            report['identidade'] = device_identity()
            report['implementacao'] = 'IOKit/a1469-loader'
            if args.acao == 'probe':
                report['resultado'] = 'aprovado'
            else:
                report['transporte_verificado'] = True
                report['resultado'] = 'transporte_verificado_salto_solicitado'
        elif args.acao in ('pwn', 'pwn-native', 'pwn-gaster', 'pwn-ipwnder'):
            if args.acao == 'pwn-ipwnder':
                try:
                    process = sp.run([str(ROOT/'.trabalho/fase3/cache/pwnedDFU-atv3-x86_64'), '-p'],
                                     stdout=sp.PIPE, stderr=sp.STDOUT, text=True, timeout=args.duracao)
                except sp.TimeoutExpired as err:
                    output = err.stdout or ''
                    if isinstance(output, bytes):
                        output = output.decode('utf-8', 'replace')
                    for line in output.splitlines():
                        emit(line)
                    raise RuntimeError('pwnedDFU excedeu %d segundos' % args.duracao)
                for line in process.stdout.splitlines():
                    emit(line)
                if process.returncode != 0:
                    raise RuntimeError('pwnedDFU retornou %d' % process.returncode)
                report['identidade'] = device_identity()
            elif args.acao == 'pwn-gaster':
                report['gaster'] = {'duracao_s': args.duracao, 'usb_timeout_ms': args.usb_timeout,
                                    'usb_abort_timeout_min_ms': args.usb_abort_min}
                try:
                    process = sp.run(GASTER_PREFIX + [str(GASTER), 'pwn'],
                                     stdout=sp.PIPE, stderr=sp.STDOUT, text=True, timeout=args.duracao,
                                     env=dict(os.environ, USB_TIMEOUT=str(args.usb_timeout),
                                              USB_ABORT_TIMEOUT_MIN=str(args.usb_abort_min)))
                except sp.TimeoutExpired as err:
                    output = err.stdout or ''
                    if isinstance(output, bytes):
                        output = output.decode('utf-8', 'replace')
                    for line in output.splitlines():
                        emit(line)
                    raise RuntimeError('gaster excedeu %d segundos' % args.duracao)
                for line in process.stdout.splitlines():
                    emit(line)
                if process.returncode != 0:
                    raise RuntimeError('gaster retornou %d' % process.returncode)
                report['identidade'] = device_identity()
            elif args.acao == 'pwn-native':
                process = sp.Popen([str(ROOT/'fase3/saida/checkm8-native'),
                                    str(ROOT/'fase3/saida/checkm8-payload-8947-678.bin')],
                                   stdout=sp.PIPE, stderr=sp.STDOUT, text=True)
                for line in process.stdout:
                    emit(line.rstrip())
                rc = process.wait()
                if rc != 0:
                    raise RuntimeError('checkm8-native retornou %d' % rc)
                report['identidade'] = device_identity()
            else:
                report['identidade'] = checkm8.exploit(emit)
            report['resultado'] = 'aprovado'
        else:
            device = PwnedUSBDevice()
            report['identidade'] = device.identity()
            if args.acao == 'probe':
                code = SONDA.read_bytes()
                value = 0x12345678
                expected = value ^ 0xA1469003
                emit('Sonda: %d bytes; SHA-256 %s' % (len(code), sha(code)))
                device.write_memory(PROBE_ADDRESS, code)
                returned = device.read_memory(PROBE_ADDRESS, len(code))
                if returned != code:
                    raise RuntimeError('Releitura da sonda divergente')
                retval, _ = device.execute(0, PROBE_ADDRESS | 1, value)
                emit('Exec: R0 inicial=%#010x; retorno=%#010x; esperado=%#010x' %
                     (value, retval, expected))
                report.update({'endereco': hex(PROBE_ADDRESS), 'sonda_sha256': sha(code),
                               'argumento': hex(value), 'retorno': hex(retval),
                               'retorno_esperado': hex(expected)})
                if retval & 0xFFFFFFFF != expected:
                    raise RuntimeError('Retorno da função ARM divergente')
                report['resultado'] = 'aprovado'
            else:
                blob = BUNDLE.read_bytes()
                if len(blob) != 4630176 or sha(blob) != EXPECTED_BUNDLE:
                    raise RuntimeError('Pacote físico diverge da compilação r2 registrada')
                if LOAD_ADDRESS + len(blob) > 0x9F000000:
                    raise RuntimeError('Pacote excede a RAM declarada')
                report.update({'pacote_sha256': sha(blob), 'bytes': len(blob),
                               'endereco_carga': hex(LOAD_ADDRESS), 'bloco_bytes': CHUNK})
                for offset in range(0, len(blob), CHUNK):
                    part = blob[offset:offset + CHUNK]
                    device.write_memory(LOAD_ADDRESS + offset, part)
                    emit('DRAM escrita: %#x + %#x' % (offset, len(part)))
                for offset in range(0, len(blob), CHUNK):
                    part = blob[offset:offset + CHUNK]
                    returned = device.read_memory(LOAD_ADDRESS + offset, len(part))
                    if returned != part:
                        raise RuntimeError('Releitura DRAM divergente em %#x' % offset)
                    emit('DRAM conferida: %#x + %#x' % (offset, len(part)))
                report['transporte_verificado'] = True
                emit('Pacote integral conferido na DRAM. Solicitando salto para %#x.' % LOAD_ADDRESS)
                try:
                    device.execute(0, LOAD_ADDRESS, 0, 0, 0)
                    emit('A chamada exec retornou; é necessário confirmar o console.')
                    report['exec_retornou'] = True
                except usb.core.USBError as err:
                    emit('USB durante o salto: %s. Isso não comprova Linux.' % err)
                    report['exec_retornou'] = False
                    report['usb_no_salto'] = str(err)
                report['resultado'] = 'transporte_verificado_salto_solicitado'
    except Exception as err:
        report['erro'] = '%s: %s' % (type(err).__name__, err)
        emit(report['erro'])
    report['fim_utc'] = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ')
    out = ROOT/'fase3/registros'/f'{args.acao}-{stamp}'
    out.with_suffix('.log').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    report['sha256_log'] = sha(out.with_suffix('.log').read_bytes())
    out.with_suffix('.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(out.with_suffix('.json'), flush=True)
    return 0 if report['resultado'] != 'falha' else 1


if __name__ == '__main__':
    raise SystemExit(main())
