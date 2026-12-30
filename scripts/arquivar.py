#!/usr/bin/env python3
"""Arquiva o trabalho local e verifica arquivos, registros e links sem usar USB."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'entrega'
STEM = 'AppleTV-A1469-2026-12-30'
SCOPE = ('config','docs','referencias','registros','saida','scripts','sistema','testes')


def digest(content):
    return hashlib.sha256(content).hexdigest()


def entries():
    files=[ROOT/'README.md',ROOT/'.gitignore']
    for directory in SCOPE:
        folder=ROOT/directory
        if folder.is_symlink() or not folder.is_dir():
            raise ValueError(directory)
        for p in sorted(folder.iterdir()):
            if p.name=='__pycache__':
                continue
            if p.is_symlink() or not p.is_file() or p.name.startswith('.') or not re.fullmatch(r'[A-Za-z0-9_.-]+',p.name):
                raise ValueError('Revise o item antes de arquivar: '+str(p))
            files.append(p)
    result={}
    for p in files:
        name=p.relative_to(ROOT).as_posix()
        data=p.read_bytes()
        if re.search(rb'-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----|ssh-ed25519 AAAA[A-Za-z0-9+/]{36,}',data):
            raise ValueError('Revise material de chave em '+name)
        if p.suffix=='.json':
            json.loads(data)
        if p.suffix=='.py':
            compile(data,str(p),'exec')
        if p.suffix=='.sh' or p.parent.name=='sistema':
            subprocess.run(['bash' if p.suffix=='.sh' else 'sh','-n',p], check=True)
        result[name]=data
    count=0
    for name,body in result.items():
        if not name.endswith('.md'):
            continue
        for link in re.findall(r'\]\(([^)\s]+)\)',body.decode()):
            if link.startswith('https://'):
                continue
            path,_,anchor=link.partition('#')
            p=ROOT/name
            dest=((p.parent/path).resolve() if path else p).relative_to(ROOT).as_posix()
            if dest not in result and dest not in SCOPE:
                raise ValueError(f'Link não incluído em {name}: {link}')
            if anchor and ('id="'+anchor+'"') not in result[dest].decode():
                raise ValueError('Âncora ausente: '+link)
            count+=1
    print(count,'links internos verificados.')
    result['MANIFESTO.sha256']=''.join(digest(data)+'  '+name+'\n' for name,data in sorted(result.items())).encode()
    return result


def main():
    DEST.mkdir(exist_ok=True)
    content=entries()
    target=DEST/(STEM+'.zip')
    with tempfile.TemporaryDirectory(dir=DEST) as temp:
        dest=Path(temp)/target.name
        with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=8) as f:
            for name,data in sorted(content.items()):
                info=zipfile.ZipInfo(STEM+'/'+name,(2026,12,30,0,0,0))
                info.create_system=3
                mode=0o755 if os.access(ROOT/name,os.X_OK) else 0o644
                info.external_attr=(stat.S_IFREG|mode)<<16
                f.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=8)
        with zipfile.ZipFile(dest) as f:
            if len(f.namelist())!=len(content) or f.testzip() is not None:
                raise ValueError('ZIP inconsistente')
            for name,expected in content.items():
                if f.read(STEM+'/'+name)!=expected:
                    raise ValueError(name)
        hexdigest=digest(dest.read_bytes())
        checksum=Path(temp)/'SHA256SUMS'
        checksum.write_text(hexdigest+'  '+target.name+'\n')
        dest.replace(target)
        checksum.replace(DEST/checksum.name)
    print(len(content),'arquivos no ZIP, incluindo MANIFESTO.sha256.')
    print(target.relative_to(ROOT),target.stat().st_size,'bytes')
    print(hexdigest)


if __name__=='__main__':
    main()
