#!/usr/bin/python3
"""Baixa pacotes verificados pelos índices do APT e extrai apenas no projeto."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import apt

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / '.trabalho'
CACHE = WORK / 'pacotes'
HOST = WORK / 'host'
TARGETS = ('gcc-arm-linux-gnueabihf libc6-dev-armhf-cross flex bison libelf-dev '
           'libssl-dev zlib1g-dev device-tree-compiler libimobiledevice-utils '
           'irecovery qemu-system-arm pkg-config avahi-utils').split()


def download(item):
    path, expected = item
    local = CACHE / Path(path).name
    if not local.exists() or sha256(local.read_bytes()).hexdigest() != expected:
        temp = local.with_suffix('.part')
        for site in ['archive.ubuntu.com/ubuntu', 'security.ubuntu.com/ubuntu']:
            url = f'https://{site}/{path}'
            rc = subprocess.run(['curl', '-fsSL', '--retry', '2', '--max-time', '180',
                                 '--proto', '=https', url, '-o', temp]).returncode
            if rc == 0 and sha256(temp.read_bytes()).hexdigest() == expected:
                temp.replace(local)
                break
        else:
            raise RuntimeError(f'Não foi possível verificar {path}')
    print(f'SHA256 OK  {local.name}', flush=True)
    return local


def main():
    CACHE.mkdir(exist_ok=True, parents=True)
    HOST.mkdir(exist_ok=True, parents=True)
    cache = apt.Cache()
    plan = subprocess.check_output(
        ['apt-get', '-s', '--no-install-recommends', 'install', *TARGETS],
        env={'LC_ALL': 'C', 'PATH': '/usr/bin:/bin'}, text=True)
    packages = set(TARGETS) | set(re.findall(r'^Inst (\S+)', plan, re.M))
    items = sorted((cache[n].candidate.filename, cache[n].candidate.sha256)
                   for n in packages)
    assert all('/' in path and re.fullmatch('[a-f0-9]{64}', digest)
               for path, digest in items)
    (WORK / 'pacotes.sha256').write_text(''.join(
        f'{digest}  {Path(path).name}\n' for path, digest in items))
    with ThreadPoolExecutor(max_workers=5) as pool:
        files = list(pool.map(download, items))
    for filename in files:
        subprocess.run(['dpkg-deb', '--extract', filename, HOST], check=True)
    print('Extração local concluída.')


if __name__ == '__main__':
    main()
