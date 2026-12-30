#!/usr/bin/python3
"""Identificação estrita do A1469 em modo normal. Não muda seu modo de boot."""
import datetime as dt
import hashlib
import json
import os
import plistlib
import re
import subprocess as sp
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / '.trabalho'
OUT = ROOT / 'saida'
DTB = OUT / 's5l8947x-j33iap.dtb'
LOG = ROOT / 'registros'
LOG.mkdir(exist_ok=True)
ENV = os.environ.copy()
ENV['LC_ALL'] = 'C'
ENV['PATH'] = ':'.join([str(WORK / wd / 'usr/bin') for wd in ('usb', 'host')] + ['/usr/bin', '/bin'])
ENV['LD_LIBRARY_PATH'] = ':'.join(str(WORK / wd / 'usr/lib/x86_64-linux-gnu') for wd in ('usb', 'host'))
EXPECTED = {'ProductType':'AppleTV3,2', 'HardwareModel':'J33iAP',
            'HardwarePlatform':'s5l8947x', 'ChipID':0x8947, 'BoardId':0,
            'DeviceClass':'AppleTV', 'CPUArchitecture':'armv7f'}
ALLOWED = (*EXPECTED, 'ProductVersion', 'BuildVersion', 'FirmwareVersion', 'ModelNumber',
           'HostAttached', 'TrustedHostAttached', 'ProductionSOC')


def utc():
    return dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def run(*argv, data=None, timeout=15, cwd=ROOT):
    try:
        p = sp.run(argv, cwd=cwd, env=ENV, input=data, capture_output=True, timeout=timeout)
    except (OSError, sp.TimeoutExpired) as err:
        raise RuntimeError(f'Falhou {argv[0]} ({type(err).__name__})') from None
    if p.returncode:
        # Não mostrar saídas contendo o identificador único do aparelho.
        raise RuntimeError(f'Falhou {argv[0]} (código {p.returncode})')
    return p.stdout


def usb():
    devices = []
    for dev in Path('/sys/bus/usb/devices').glob('*'):
        def read(k):
            return (dev/k).read_text().strip() if (dev/k).is_file() else ''
        if read('idVendor') == '05ac' and read('idProduct') == '12a7':
            devices.append({'porta':dev.name, 'id':'05ac:12a7', 'velocidade_Mbps':read('speed')})
    if len(devices) != 1:
        raise RuntimeError('É preciso detectar uma única Apple TV USB em modo normal 05ac:12a7.')
    return devices[0]


def identify():
    link = usb()
    ids = run('idevice_id', '-l').decode().strip().splitlines()
    if len(ids) != 1 or not re.fullmatch(r'[a-fA-F0-9]{40}', ids[0]):
        raise RuntimeError('Esperado um único aparelho Apple no USB. Nenhum escolhido.')
    uid = ids[0]
    simple = plistlib.loads(run('ideviceinfo', '-u', uid, '-s', '-x'))
    if any(simple.get(k) != EXPECTED[k] for k in ('ProductType', 'HardwareModel', 'ChipID','BoardId')):
        raise RuntimeError('A identificação USB não é a da revisão A1469.')
    run('idevicepair', '-u', uid, 'validate')
    info = plistlib.loads(run('ideviceinfo', '-u', uid, '-x'))
    if any(info.get(k) != v for k, v in EXPECTED.items()) or info.get('TrustedHostAttached') is not True:
        raise RuntimeError('Placa inesperada ou host não pareado.')
    return uid, link, info


def cells(properties, name):
    raw = properties[name]
    if not isinstance(raw, bytes) or len(raw) % 4:
        raise ValueError(f'Formato inesperado de {name}')
    return [int.from_bytes(raw[i:i+4], 'little') for i in range(0, len(raw), 4)]


def prop(path, field, kind='x'):
    raw = run('fdtget', '-t', kind, str(DTB), path, field).decode().strip()
    return [int(x, 16) for x in raw.split()] if kind == 'x' else raw


def summary(uid, link, info):
    usage = plistlib.loads(run('ideviceinfo', '-u', uid, '-x', '-q', 'com.apple.disk_usage'))
    tree = plistlib.loads(run('idevicediagnostics', '-u', uid, 'ioreg', 'IODeviceTree'))['IORegistry']
    def child(n, key):
        found = [item for item in n['children'] if item['name'].split('@')[0] == key]
        if len(found) != 1:
            raise RuntimeError('Nó ausente ou ambíguo no diagnóstico: ' + key)
        return found[0]
    board = child(tree, 'device-tree')
    cpu = child(child(board,'cpus'),'cpu0')['properties']
    io = child(board, 'arm-io')
    soc = '/soc@30000000'
    if cells(io['properties'], 'ranges') != prop(soc,'ranges'):
        raise RuntimeError('Faixa de endereços de periféricos incompatível.')
    if not (b'J33iAP' in board['properties']['compatible'].split(b'\x00') and
            'apple,j33iap' in prop('/','compatible','s').split() and
            'arm,cortex-a9' == prop('/cpus/cpu@0','compatible','s') and
            b'ARM,cortex-a9' in cpu['compatible'].split(b'\x00')):
        raise RuntimeError('Incompatibilidade de placa ou CPU.')
    if cells(cpu,'timebase-frequency') != prop('/clock-24000000', 'clock-frequency'):
        raise RuntimeError('Frequência de referência diferente.')
    specs = {'aic':'interrupt-controller@f200000', 'gpio':'gpio@fa00000',
             'pmgr':'power-management@f100000', 'wdt':'timer@f103020',
             'cdma':'dma-controller@7000000', 'i2c0':'i2c@3200000', 'i2c2':'i2c@3400000',
             'otgphyctrl0':'phy@6000000', 'usb0-device':'usb@6100000',
             'ethernet':'ethernet@b000000'}
    specs.update({f'uart{i}':f'serial@{0x2500000+0x100000*i:x}' for i in range(5)})
    checks = []
    for name, node in specs.items():
        parent, offset = io, 0
        if name == 'usb0-device':
            parent = child(io,'usb0-complex')
            offset = cells(parent['properties'],'ranges')[1]
        props = child(parent, name)['properties']
        reg = cells(props, 'reg')[:2]
        reg[0] += offset
        dest = f'{soc}/{node}'
        dtreg = prop(dest, 'reg')[:2]
        irqs = cells(props,'interrupts') if 'interrupts' in props else None
        dtirq = prop(dest, 'interrupts') if irqs is not None else None
        if dtreg != reg or dtirq != irqs:
            raise RuntimeError(f'Divergência no bloco {name}. Revise a árvore antes de prosseguir.')
        checks.append({'bloco':name, 'no_linux':dest, 'base_relativa':hex(reg[0]),
                       'tamanho_primeira_faixa':hex(reg[1]), 'interrupcoes':irqs,
                       'primeira_faixa_confere':True, 'interrupcoes_conferem':True if irqs else None,
                       'estado_dtb':run('fdtget', '-t', 's', '-d', 'implícito', str(DTB), dest, 'status').decode().strip()})
    return {'utc':utc(), 'usb':link, 'cliente':run('ideviceinfo','--version').decode().strip(),
            'dispositivo':{k:info.get(k) for k in ALLOWED},
            'armazenamento_bytes':{k:usage.get(k) for k in ('TotalDiskCapacity','TotalDataCapacity','TotalSystemCapacity')},
            'cpu':{'tipo':'Cortex-A9', 'quantidade':len(child(board,'cpus')['children']),
                   'frequencia_hz':cells(cpu,'clock-frequency')[0],
                   'base_de_tempo_hz':cells(cpu,'timebase-frequency')[0]},
            'dtb_sha256':hashlib.sha256(DTB.read_bytes()).hexdigest(),
            'comparacao':'Primeira faixa de reg e IRQs informados, sem teste funcional dos drivers.',
            'blocos':checks}


if __name__ == '__main__':
    result = summary(*identify())
    stamp = result['utc'].replace(':','').replace('-','')
    dest = LOG / f'aparelho-{stamp}.json'
    dest.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    print(result['utc'], result['usb'])
    print(result['dispositivo'])
    print(result['cpu'])
    print('Blocos com primeira faixa conferida:', len(result['blocos']))
    print('Blocos com IRQs conferidos:', sum(x['interrupcoes_conferem'] is True for x in result['blocos']))
    print(dest.relative_to(ROOT))
