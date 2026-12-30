#!/usr/bin/python3
"""Testes negativos locais do verificador. Só modifica cópias temporárias."""
import datetime as dt
from pathlib import Path
import shutil
import subprocess as sp
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[2]


def main():
    print('Início',dt.datetime.now(dt.timezone.utc).isoformat(),flush=True)
    with tempfile.TemporaryDirectory() as folder:
        dest=Path(folder)
        for directory in ('fase2','testes','saida','sistema'):
            shutil.copytree(ROOT/directory,dest/directory,ignore=shutil.ignore_patterns('__pycache__'))
        def run(expect=None):
            r=sp.run([sys.executable,'-B','fase2/testes/verificar.py'],cwd=dest,capture_output=True,text=True)
            if expect is None:
                if r.returncode:
                    raise ValueError(r.stderr[-300:])
                print('Controle positivo aprovado',flush=True)
            elif not r.returncode or expect not in r.stderr:
                raise ValueError((expect,r.returncode,r.stderr[-300:]))
            else:
                print('Controle negativo detectado',expect,flush=True)
        run()
        experiments=[
            ('saida/j33i/zImage','Hash divergente de'),
            ('saida/j33i/boot-bundle-s5l8947x-j33iap.bin','Hash divergente de'),
            ('saida/virtual/j33i-lab-fe.dtb','Hash divergente de'),
            ('registros/boot-j33i-lab-bancada-20261230T200956.331534Z.log','Console alterado'),
            ('registros/boot-j33i-lab-bancada-20261230T201006.185790Z.json','Faltam testes finais'),
            ('registros/placa-20261230T201107Z.json','Sem consulta real vinculada'),
            ('registros/emulador-limpo-20261230T201448Z-qtest-20261230T201851290548Z.log',
             'QTest da reconstrução independente'),
            ('registros/reproducao-20261230T201405Z.log','Lista de arquivos da reconstrução independente'),
        ]
        for relative,expect in experiments:
            path=dest/'fase2'/relative
            if relative.startswith('registros/reproducao-'):
                path=sorted(path.parent.glob('reproducao-*.log'))[-1]
            paths=([path] if not relative.startswith('registros/placa-') else
                   sorted(path.parent.glob('placa-*.json')))
            copies=[(p,p.read_bytes()) for p in paths]
            for item,content in copies:
                if item.suffix=='.json':
                    item.unlink()
                else:
                    item.write_bytes(content[:len(content)//2])
            run(expect)
            for item,content in copies:
                item.write_bytes(content)
        run()
    print('Fim',dt.datetime.now(dt.timezone.utc).isoformat(),flush=True)


if __name__=='__main__':
    main()
