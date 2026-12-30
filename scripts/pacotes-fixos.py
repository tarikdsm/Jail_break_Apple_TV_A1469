#!/usr/bin/env python3
"""Recria o ambiente em .trabalho usando o manifesto de 30/12/2026, sem sudo."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT/'referencias'
WORK = ROOT/'.trabalho'
CACHE = WORK/'pacotes'
KITS = {'host':'ferramentas', 'usb':'cliente-usb','armhf':'ubuntu-armhf'}


def validated(path, digest):
    return path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest()==digest


def get_file(row, origin, offline):
    url, digest = row['url'],row['sha256']
    src=urlsplit(url)
    name=Path(src.path).name
    if src.scheme!='https' or src.netloc not in ('archive.ubuntu.com','ports.ubuntu.com') or not name.endswith('.deb'):
        raise ValueError('Origem não reconhecida em pacotes.tsv')
    dest=CACHE/name
    if validated(dest,digest):
        return dest
    if dest.exists():
        raise ValueError(f'Pacote divergente no cache, não substituído: {name}')
    with tempfile.TemporaryDirectory(dir=CACHE) as tmp:
        target=Path(tmp)/name
        if origin and validated(origin/name,digest):
            shutil.copyfile(origin/name,target)
        elif offline:
            raise ValueError(f'Pacote indisponível no cache local: {name}')
        else:
            subprocess.run(['curl','-fsSL','--proto','=https','--max-time','180',
                            '--retry','2','-o',str(target),url],check=True)
        if not validated(target,digest):
            raise ValueError('Falha no SHA-256 de '+name)
        target.rename(dest)
    return dest


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--cache',type=Path,help='pasta adicional de arquivos .deb, somente leitura')
    cli.add_argument('--offline',action='store_true',help='usa somente as cópias locais, sem downloads')
    cli.add_argument('--conferir',action='store_true',help='apenas verifica os pacotes disponíveis em .trabalho')
    opts=cli.parse_args()
    with (REF/'pacotes.tsv').open() as data:
        rows=list(csv.DictReader(data,delimiter='\t'))
    if len(rows)!=61 or {row['destino'] for row in rows}!=set(KITS):
        raise ValueError('Quantidade ou destino inesperado')
    for dest,manifest in KITS.items():
        lines=[row['sha256']+'  '+Path(urlsplit(row['url']).path).name for row in rows if row['destino']==dest]
        if lines!=(REF/(manifest+'.sha256')).read_text().splitlines() or not all(re.match('^[0-9a-f]{64}  ',s) for s in lines):
            raise ValueError('Inconsistência nos dois manifestos de '+dest)
    if opts.conferir:
        for row in rows:
            path=CACHE/Path(urlsplit(row['url']).path).name
            if not validated(path,row['sha256']):
                raise ValueError('Arquivo ausente ou incorreto: '+path.name)
        print('61 pacotes correspondem ao TSV e aos três manifestos SHA-256.')
        return
    CACHE.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        items=list(pool.map(lambda row:get_file(row,opts.cache,opts.offline),rows))
    print('61 pacotes verificados.')
    for dest,manifest in KITS.items():
        folder=WORK/dest
        if folder.exists():
            print('Diretório existente preservado:',folder.relative_to(ROOT))
            continue
        with tempfile.TemporaryDirectory(dir=WORK) as tmp:
            stage=Path(tmp)/dest
            stage.mkdir()
            for row,path in zip(rows,items):
                if row['destino']==dest:
                    subprocess.run(['dpkg-deb','--extract',path,stage],check=True)
            shutil.copyfile(REF/(manifest+'.sha256'),stage/'pacotes.sha256')
            stage.rename(folder)
        print('Extração local concluída:',folder.relative_to(ROOT))


if __name__=='__main__':
    main()
