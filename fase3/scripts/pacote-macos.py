#!/usr/bin/env python3
"""Monta o pacote macOS sem binários x86_64 nem material privado."""
import hashlib
import os
from pathlib import Path
import re
import stat
import zipfile

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT/'fase3/saida/AppleTV-A1469-fase3-macos.zip'
PREFIX = 'AppleTV-A1469-fase3-macos'
EXCLUDE = {
    'fase3/saida/checkm8-native',
    'fase3/saida/gaster',
    'fase3/saida/AppleTV-A1469-fase3-macos.zip',
    'fase3/saida/AppleTV-A1469-fase3-macos.zip.sha256',
    '.trabalho/fase3/fontes/gaster/gaster',
}
ROOTS = [ROOT/'00-RELATORIO.md', ROOT/'docs/DIARIO-3.md', ROOT/'fase2/saida/j33i',
         ROOT/'fase3', ROOT/'.trabalho/fase3/fontes/gaster',
         ROOT/'.trabalho/fase3/fontes/checkm8_bootkit', ROOT/'.trabalho/fase3/fontes/ipwndfu']


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    files = {}
    for item in ROOTS:
        paths = [item] if item.is_file() else sorted(p for p in item.rglob('*') if p.is_file())
        for path in paths:
            name = path.relative_to(ROOT).as_posix()
            if name in EXCLUDE or '__pycache__' in path.parts or path.suffix in ('.pyc', '.pyo'):
                continue
            if path.is_symlink():
                raise ValueError('Link simbólico: ' + name)
            data = path.read_bytes()
            if re.search(rb'-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----', data):
                raise ValueError('Chave privada: ' + name)
            files[name] = data
    files['MANIFESTO.sha256'] = ''.join(f'{sha(data)}  {name}\n' for name, data in sorted(files.items())).encode()
    TARGET.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(TARGET, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=7) as archive:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(f'{PREFIX}/{name}', (2026, 12, 30, 0, 0, 0))
            info.create_system = 3
            mode = 0o755 if os.access(ROOT/name, os.X_OK) else 0o644
            info.external_attr = (stat.S_IFREG | mode) << 16
            archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=7)
    with zipfile.ZipFile(TARGET) as archive:
        if archive.testzip() is not None:
            raise ValueError('CRC divergente')
    digest = sha(TARGET.read_bytes())
    TARGET.with_suffix('.zip.sha256').write_text(f'{digest}  {TARGET.name}\n')
    print(f'{len(files)} arquivos; {TARGET.stat().st_size} bytes; {digest}')
    print(TARGET.relative_to(ROOT))


if __name__ == '__main__':
    main()
