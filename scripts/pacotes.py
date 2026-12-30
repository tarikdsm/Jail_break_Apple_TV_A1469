#!/usr/bin/python3
"""Extrai pacotes Ubuntu em pastas privadas, sem alterar o APT nem executar postinst."""
import concurrent.futures
import hashlib
import lzma
import re
import subprocess
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parents[1] / '.trabalho'
IDX = WORK / 'indices'
IDX.mkdir(exist_ok=True, parents=True)
ARCHIVE = 'https://archive.ubuntu.com/ubuntu'
PORTS = 'https://ports.ubuntu.com/ubuntu-ports'
KEYRING = '/usr/share/keyrings/ubuntu-archive-keyring.gpg'


def fetch(url, target, digest=None):
    def valid(path):
        return path.is_file() and (not digest or hashlib.sha256(path.read_bytes()).hexdigest() == digest)
    if valid(target):
        return
    tmp = target.with_suffix(target.suffix + '.part')
    subprocess.run(['curl', '-fsSL', '--proto', '=https', '--max-time', '180',
                    '--retry', '3', '-o', tmp, url], check=True)
    if not valid(tmp):
        raise RuntimeError(f'Falha no SHA-256 de {target.name}')
    tmp.replace(target)


def index(task):
    base, suite, arch = task
    rel = IDX / f'{suite}.InRelease'
    fetch(f'{base}/dists/{suite}/InRelease', rel)
    subprocess.run(['gpgv', '--keyring', KEYRING, rel], check=True)
    body = rel.read_text()
    if f'Suite: {suite}\n' not in body or 'Origin: Ubuntu\n' not in body:
        raise ValueError(f'Metadados incorretos em {rel}')
    for section in ['main', 'universe']:
        path = f'{section}/binary-{arch}/Packages.xz'
        digest = re.search(r'^ ([a-f0-9]{64}) +\d+ ' + re.escape(path) + r'$', body, re.M)[1]
        target = IDX / f'{suite}-{section}-{arch}.xz'
        fetch(f'{base}/dists/{suite}/{path}', target, digest)
        print('Índice verificado', target.name, flush=True)


def prepare():
    with concurrent.futures.ThreadPoolExecutor(3) as executor:
        list(executor.map(index, [(PORTS, 'noble', 'armhf'), (PORTS, 'noble-updates', 'armhf'),
                                  (ARCHIVE, 'resolute', 'amd64')]))


def lookup(suites, arch, names):
    found = {}
    for suite in suites:
        for section in ['main', 'universe']:
            data = lzma.decompress((IDX / f'{suite}-{section}-{arch}.xz').read_bytes())
            for stanza in data.split(b'\n\n'):
                name = stanza.split(b'\n', 1)[0].removeprefix(b'Package: ').decode('ascii', 'replace')
                if name in names:
                    found[name] = dict(line.split(': ', 1) for line in stanza.decode().splitlines()
                                       if ': ' in line and not line.startswith(' '))
    return found


def unpack(base, target, pkgs):
    target.mkdir(parents=True, exist_ok=True)
    cache = WORK / 'pacotes'
    cache.mkdir(exist_ok=True)
    rows = []
    for name, p in sorted(pkgs.items()):
        src = p['Filename']
        dest = cache / Path(src).name
        fetch(f'{base}/{src}', dest, p['SHA256'])
        subprocess.run(['dpkg-deb', '-x', dest, target], check=True)
        print('SHA256 OK', dest.name, flush=True)
        rows.append(p['SHA256'] + '  ' + dest.name + '\n')
    (target / 'pacotes.sha256').write_text(''.join(rows))


if __name__ == '__main__':
    prepare()
    arm = set('busybox-static dropbear-bin libgmp10 libcrypt1 libtomcrypt1 libtommath1 libtommath1t64 libc6 zlib1g libgcc-s1'.split())
    usb = set('libimobiledevice-utils libimobiledevice-1.0-6 libimobiledevice6 libimobiledevice-glue-1.0-0 libplist-2.0-4 libusbmuxd-2.0-7 libusbmuxd-2.0-6 libtatsu0 libtatsu-1.0-0'.split())
    for arch, url, suites, names, where in [
            ('armhf', PORTS, ['noble', 'noble-updates'], arm, 'armhf'),
            ('amd64', ARCHIVE, ['resolute'], usb, 'usb')]:
        pkgs = lookup(suites, arch, names)
        for k, v in sorted(pkgs.items()):
            print(k, v['Version'], v.get('Depends', '')[:300], flush=True)
        if '--extrair' in sys.argv:
            unpack(url, WORK / where, pkgs)
