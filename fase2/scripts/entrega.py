#!/usr/bin/python3
"""Arquiva as duas etapas sem chaves locais e testa o conteúdo em pasta isolada."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess as sp
import sys
import tempfile
import zipfile

ROOT=Path(__file__).resolve().parents[2]
FOLDER=ROOT/'entrega'
NAME='AppleTV-A1469-fase2'
FIRST='AppleTV-A1469-2026-12-30'
INITIAL='5f51afc82d41a54984abf86f36be5bc94191068ceea0a3170240fe71e311a471'
SCOPE=('config','docs','referencias','registros','saida','scripts','sistema','testes','fase2','fase3')
ENV=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',LC_ALL='C.UTF-8')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def check(ok, why):
    if not ok:
        raise ValueError(why)


def collect():
    members=[ROOT/name for name in ['00-RELATORIO.md','README.md','.gitignore']]
    for folder in SCOPE:
        start=ROOT/folder
        check(start.is_dir() and not start.is_symlink(), folder)
        for f in sorted(start.rglob('*')):
            check(not f.is_symlink(),'Link simbólico '+str(f))
            path=f.relative_to(ROOT)
            if '__pycache__' in path.parts or f.suffix=='.pyc' or f.is_dir():
                continue
            check(all(re.fullmatch('[a-zA-Z0-9_-][a-zA-Z0-9._-]*',p) for p in path.parts)
                  and f.is_file(),'Tipo ou nome '+str(path))
            members.append(f)
    result={}
    for f in members:
        data=f.read_bytes()
        name=f.relative_to(ROOT).as_posix()
        check(not re.search(rb'-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----|ssh-ed25519 AAAA[A-Za-z0-9+/]{36,}',data),
              'Material de autenticação em '+name)
        check(not re.search(r'(?:^|/)(?:cliente(?:\.pub)?|known_hosts|authorized_keys|[^/]*\.pem|[^/]*\.key)$',name),
              'Nome de arquivo sensível '+name)
        if f.suffix=='.json':
            json.loads(data)
        if f.suffix=='.py':
            compile(data,name,'exec')
        if f.suffix=='.sh' or f.parent.name=='sistema':
            sp.run(['bash' if f.suffix=='.sh' else 'sh','-n',f],check=True,env=ENV)
        result[name]=data
    old=FOLDER/(FIRST+'.zip')
    if old.is_file():
        check(sha(old.read_bytes())==INITIAL,'O primeiro ZIP mudou')
        with zipfile.ZipFile(old) as z:
            total=0
            for full in z.namelist():
                name=full.removeprefix(FIRST+'/')
                if name=='MANIFESTO.sha256':
                    continue
                check(result[name]==z.read(full),'Mudança na primeira entrega '+name)
                total+=1
            print('Arquivos preservados da primeira etapa',total,flush=True)
    n=0
    for name,body in result.items():
        if not name.endswith('.md'):
            continue
        for loc in re.findall(r'\]\(([^)\s]+)\)',body.decode()):
            if loc.startswith('https://'):
                continue
            path,_,anchor=loc.partition('#')
            p=ROOT/name
            dest=((p.parent/path).resolve() if path else p).relative_to(ROOT).as_posix()
            check(dest in result or any(k.startswith(dest+'/') for k in result),
                  f'Link a revisar em {name} -> {loc}')
            if anchor:
                check('id="'+anchor+'"' in result[dest].decode(), 'Âncora '+loc)
            n+=1
    print('Links internos conferidos',n,flush=True)
    result['MANIFESTO.sha256']=''.join(f'{sha(b)}  {name}\n' for name,b in sorted(result.items())).encode()
    return result


def validate(archive, tmp, files):
    with zipfile.ZipFile(archive) as z:
        check(z.testzip() is None and len(z.namelist())==len(files), 'CRC ou contagem')
        check(set(z.namelist())=={NAME+'/'+name for name in files}, 'Nomes do pacote')
        for name,original in files.items():
            check(z.read(NAME+'/'+name)==original,'Conteúdo '+name)
        z.extractall(tmp)
    base=tmp/NAME
    check(not (base/'.trabalho').exists(), 'Área privada presente')
    sp.run(['sha256sum','-c','--quiet','MANIFESTO.sha256'],cwd=base,env=ENV,check=True)
    for audit in ('testes/evidencias.py','fase2/testes/verificar.py'):
        r=sp.run([sys.executable,'-B',audit],cwd=base,env=ENV,capture_output=True,text=True)
        if r.returncode:
            raise RuntimeError(audit+' falhou\n'+r.stderr[-1100:])
        print(audit, 'OK',flush=True)
    print('ZIP extraído e auditado sem usar a área privada ou a Apple TV.',flush=True)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--ensaio', action='store_true', help='Apenas testar uma cópia temporária')
    cli.add_argument('--conferir',action='store_true', help='Conferir ZIP existente sem o substituir')
    args=cli.parse_args()
    FOLDER.mkdir(exist_ok=True)
    content=collect()
    target=FOLDER/(NAME+'.zip')
    checksum=target.with_suffix('.zip.sha256')
    with tempfile.TemporaryDirectory(dir=FOLDER) as tmp:
        d=Path(tmp)
        if args.conferir:
            check(checksum.read_text()==sha(target.read_bytes())+'  '+target.name+'\n','Hash externo')
            validate(target,d,content)
            print('Arquivo publicado localmente confere com a pasta do projeto.')
            return
        tmpzip=d/target.name
        with zipfile.ZipFile(tmpzip,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
            for path,blob in sorted(content.items()):
                info=zipfile.ZipInfo(NAME+'/'+path,(2026,12,30,0,0,0))
                info.create_system=3
                mode=0o755 if os.access(ROOT/path,os.X_OK) else 0o644
                info.external_attr=(stat.S_IFREG|mode)<<16
                z.writestr(info,blob,compress_type=zipfile.ZIP_DEFLATED,compresslevel=7)
        validate(tmpzip,d,content)
        digest=sha(tmpzip.read_bytes())
        print(len(content),'arquivos, incluindo manifesto.',tmpzip.stat().st_size,'bytes.',digest)
        if not args.ensaio:
            temporary=d/checksum.name
            temporary.write_text(digest+'  '+target.name+'\n')
            tmpzip.replace(target)
            temporary.replace(checksum)
            print(target.relative_to(ROOT))


if __name__=='__main__':
    main()
