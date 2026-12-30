#!/usr/bin/python3
"""Relê exclusivamente os cinco arquivos da primeira etapa. Nunca envia dados ao AFC."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'scripts'))
import arquivos


if __name__ == '__main__':
    if len(sys.argv) != 1:
        raise SystemExit('A verificação é somente leitura e não admite opções.')
    arquivos.LOG = ROOT/'fase2/registros'
    uid, usb, info = arquivos.identify()
    arquivos.verify(uid, copy=False)
