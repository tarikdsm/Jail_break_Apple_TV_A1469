#!/usr/bin/python3
"""Cópia opcional via AFC normal e releitura integral. Não altera a inicialização."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
from aparelho import ROOT, OUT, LOG, WORK, identify, run, summary, utc

TARGET = '/Linux-A1469'
FILES = ('zImage','s5l8947x-j33iap.dtb','boot-bundle-s5l8947x-j33iap.bin')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def afc(uid, *args, cwd=ROOT, absent=False):
    raw = run('afcclient', '-u', uid, *args, timeout=60, cwd=cwd).decode('utf-8', 'replace')
    if absent and 'Not found (8)' in raw:
        return None
    if any(err in raw.lower() for err in ('error:', 'failed', 'denied', 'not found', 'unknown command')):
        raise RuntimeError('Falha AFC ao executar ' + args[0] + ' no diretório do projeto')
    return raw


def info(uid, name):
    reply = afc(uid, 'info', name, absent=True)
    return json.loads(reply) if reply is not None else None


def verify(uid, copy=False):
    res = {'utc':utc(), 'modo':'copiar sem sobrescrever e conferir' if copy else 'somente reler e conferir',
           'diretorio_AFC':TARGET, 'arquivos':[], 'inicializacao_modificada':False}
    log = LOG / ('afc-' + res['utc'].replace(':','').replace('-','') + '.json')
    try:
        run('sha256sum', '--quiet', '-c', 'SHA256SUMS', cwd=OUT)
        dev = json.loads(afc(uid, 'devinfo'))
        if dev['Model'] != 'AppleTV3,2':
            raise RuntimeError('Modelo diferente')
        res['modelo'] = dev['Model']
        res['livre_antes_bytes'] = dev['FSFreeBytes']
        print(res['utc'], res['modelo'], res['modo'], TARGET, flush=True)
        with tempfile.TemporaryDirectory(dir=WORK) as tmp:
            src = Path(tmp) / 'origem'
            dst = Path(tmp) / 'retorno'
            src.mkdir()
            dst.mkdir()
            for name in FILES:
                shutil.copyfile(OUT / name, src / name)
            shutil.copyfile(ROOT / 'config/LEIA-ME-AFC.txt', src / 'LEIA-ME.txt')
            names = (*FILES,'LEIA-ME.txt')
            (src / 'SHA256SUMS').write_text(''.join(f'{sha(src / n)}  {n}\n' for n in names))
            names += ('SHA256SUMS',)
            directory = info(uid, TARGET)
            if copy:
                if directory is not None:
                    raise RuntimeError('Pasta já existe. Nenhum arquivo foi sobrescrito. Confira sem --copiar.')
                if dev['FSFreeBytes'] < sum((src / n).stat().st_size for n in names) + 64 * 1024**2:
                    raise RuntimeError('Espaço insuficiente.')
                afc(uid, 'mkdir', TARGET)
                directory = info(uid, TARGET)
            if not directory or directory.get('st_ifmt') != 'S_IFDIR':
                raise RuntimeError('Pasta AFC do projeto ausente ou inválida.')
            for name in names:
                remote = TARGET + '/' + name
                if copy:
                    if info(uid, remote) is not None:
                        raise RuntimeError(f'Destino já existe: {remote}')
                    afc(uid, 'put', name, remote, cwd=src)
                meta = info(uid, remote)
                if not meta or meta['st_ifmt']!='S_IFREG' or int(meta['st_size'])!=(src / name).stat().st_size:
                    raise RuntimeError(f'Tipo ou tamanho incorreto: {remote}')
                afc(uid, 'get', remote, name, cwd=dst)
                h1, h2 = sha(src / name), sha(dst / name)
                ok = h1 == h2 and (src / name).read_bytes() == (dst / name).read_bytes()
                res['arquivos'].append({'arquivo':name, 'bytes':(dst/name).stat().st_size,
                                        'sha256_local':h1, 'sha256_relido':h2, 'identico':ok})
                if not ok:
                    raise RuntimeError(f'Cópia divergente: {remote}')
                print('OK', name, (dst/name).stat().st_size, 'bytes', h2, flush=True)
            run('sha256sum', '--quiet', '-c', 'SHA256SUMS', cwd=dst)
        res['total_bytes'] = sum(entry['bytes'] for entry in res['arquivos'])
        res['resultado'] = 'Cópia de dados íntegra. Não comprova boot.'
        print(res['resultado'])
    except Exception as err:
        res['resultado'] = 'Falha na etapa de cópia ou de leitura. ' + type(err).__name__
        raise
    finally:
        log.write_text(json.dumps(res, ensure_ascii=False, indent=2)+'\n')
        print(log.relative_to(ROOT))
    return log


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--copiar', action='store_true', help='cria apenas uma pasta nova no AFC e envia o conjunto')
    args = cli.parse_args()
    uid, link, details = identify()
    if args.copiar:
        summary(uid, link, details)
        run('/usr/bin/python3', 'testes/imagem.py')
    verify(uid, args.copiar)
