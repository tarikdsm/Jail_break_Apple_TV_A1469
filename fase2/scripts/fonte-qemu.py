#!/usr/bin/python3
"""Baixa e confere o tarball fonte oficial do Ubuntu e os pacotes de construção local."""
import concurrent.futures as cf
import csv
import datetime
import hashlib
import lzma
import os
from pathlib import Path
import re
import subprocess as sp
import tempfile

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT/'.trabalho/fase2/qemu'
CACHE = KIT/'cache'
HOST = KIT/'deps'
MANIFEST = ROOT/'fase2/config/qemu-pacotes.tsv'
URL = 'https://archive.ubuntu.com/ubuntu'
RING = '/usr/share/keyrings/ubuntu-archive-keyring.gpg'
NAMES = ('ninja-build meson libglib2.0-dev libglib2.0-dev-bin libpixman-1-dev libfdt-dev libfdt1 '
         'libpcre2-dev libpcre2-posix3 libpcre2-16-0 libffi-dev libmount-dev libblkid-dev libselinux1-dev '
         'libsepol-dev zlib1g-dev libslirp-dev libslirp0 python3-packaging').split()


def fetch(url,expected,filename=None):
    dest=CACHE/(filename or url.split('/')[-1])
    def valid(p):
        return p.is_file() and (expected is None or hashlib.sha256(p.read_bytes()).hexdigest()==expected)
    if not valid(dest):
        temp=dest.with_name(dest.name+'.part')
        sp.run(['curl','-fsSL','--proto','=https','--retry','3','--max-time','200','-o',temp,url],check=True)
        if not valid(temp):
            raise ValueError(dest.name)
        temp.replace(dest)
    return dest


def source():
    rel=fetch(URL+'/dists/noble/InRelease',None,'noble.InRelease')
    sp.run(['gpgv','--keyring',RING,rel],check=True)
    text=rel.read_text()
    if 'Origin: Ubuntu\n' not in text or 'Suite: noble\n' not in text:
        raise ValueError('Suíte incorreta.')
    path='main/source/Sources.xz'
    sha=re.search(r'^ ([0-9a-f]{64}) +\d+ '+re.escape(path)+r'$',text,re.M)[1]
    data=lzma.decompress(fetch(URL+'/dists/noble/'+path,sha).read_bytes())
    block=next(b for b in data.split(b'\n\n') if b.startswith(b'Package: qemu\n')).decode()
    directory=re.search(r'^Directory: (.+)$',block,re.M)[1]
    sha,name=re.search(r'^ ([0-9a-f]{64}) +\d+ (qemu_8\.2\.2\+ds\.orig\.tar\.[a-z0-9]+)$',block,re.M).groups()
    print('Fonte verificada no índice assinado',name,sha,flush=True)
    tarball=fetch(f'{URL}/{directory}/{name}',sha)
    if not (KIT/'src').is_dir():
        with tempfile.TemporaryDirectory(dir=KIT) as tmp:
            place=Path(tmp)/'qemu'
            place.mkdir()
            sp.run(['tar','--strip-components=1','--no-same-owner','--no-same-permissions','-xf',tarball,'-C',place],check=True)
            if (place/'VERSION').read_text().strip()!='8.2.2':
                raise ValueError('Versão de QEMU divergente')
            place.rename(KIT/'src')
    print('Fonte QEMU 8.2.2 disponível.',flush=True)


def tools():
    if MANIFEST.is_file():
        rows=list(csv.reader(MANIFEST.open(),delimiter='\t'))
    else:
        import apt
        db=apt.Cache()
        rows=[(db[n].candidate.sha256,db[n].candidate.filename) for n in NAMES]
        if not all(re.fullmatch('[0-9a-f]{64}',sha) and path.startswith('pool/') for sha,path in rows):
            raise ValueError('Não foi possível determinar as versões.')
        MANIFEST.write_text(''.join(f'{sha}\t{path}\n' for sha,path in rows))
    with cf.ThreadPoolExecutor(5) as pool:
        files=list(pool.map(lambda row:fetch(URL+'/'+row[1],row[0]),rows))
    HOST.mkdir(exist_ok=True)
    for p in files:
        print('SHA256 OK',p.name,flush=True)
        sp.run(['dpkg-deb','-x',p,HOST],check=True)
    print(len(files),'pacotes extraídos sem instalação global.',flush=True)


if __name__=='__main__':
    print(datetime.datetime.now(datetime.timezone.utc).isoformat(),flush=True)
    CACHE.mkdir(parents=True,exist_ok=True)
    with cf.ThreadPoolExecutor(2) as pool:
        futures=[pool.submit(fn) for fn in [source,tools]]
        for f in futures:
            f.result()
