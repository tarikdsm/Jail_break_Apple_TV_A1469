#!/usr/bin/python3
"""Teste opcional de persistência do AFC. Com micro-USB, a partida pode cair em
recuperação e exigir desconectar o cabo e religar a Apple TV na tomada.
Para simples conferência, prefira scripts/arquivos.py sem opções."""
from pathlib import Path
import argparse
import sys
import time
import json

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from aparelho import identify, run, summary, utc, LOG
from arquivos import verify


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reiniciar-a1469', action='store_true', required=True,
                        help='reinicia uma vez a unidade identificada e pareada')
    parser.parse_args()
    dest=LOG/('reinicio-'+utc().replace(':','').replace('-','')+'.log')
    def event(message):
        line = utc() + '  ' + message
        print(line, flush=True)
        with dest.open('a') as out:
            out.write(line+'\n')
    uid, link, info = identify()
    event(f'Antes: {info["ProductType"]} {info["HardwareModel"]} {info["ProductVersion"]} {info["BuildVersion"]}, porta {link["porta"]}, confiança validada.')
    original = verify(uid)
    event('Leitura prévia validada: ' + original.name)
    if identify()[0] != uid:
        raise RuntimeError('A unidade conectada mudou')
    event('Solicitando um único reinício normal via idevicediagnostics restart.')
    try:
        r = run('idevicediagnostics', '-u', uid, 'restart', timeout=12)
        event('Cliente de diagnósticos concluiu a solicitação. Aguardando confirmação física via USB.')
    except RuntimeError:
        event('Conexão interrompida ou erro na solicitação. Não será repetida.')
    start=time.monotonic()
    lost=False
    recovery_seen=False
    while time.monotonic()-start < 360:
        dev=Path('/sys/bus/usb/devices')/link['porta']
        try:
            product=(dev/'idProduct').read_text().strip() if (dev/'idVendor').read_text().strip()=='05ac' else None
        except OSError:
            product=None
        detected=product=='12a7'
        if not detected and not lost:
            event('Saída do dispositivo USB normal registrada.')
            lost=True
        if product=='1281' and not recovery_seen:
            recovery_seen=True
            event('Recuperação Apple detectada. Não restaure. Desconecte o micro-USB, tire a alimentação por dez segundos e ligue só na tomada. Aguarde a luz estabilizar e então reconecte o micro-USB na mesma porta.')
        if lost and detected:
            try:
                same, afterlink, after = identify()
            except (RuntimeError, ValueError, KeyError):
                time.sleep(1)
                continue
            if same != uid:
                raise RuntimeError('O identificador do dispositivo detectado não confere.')
            event(f'Mesma unidade identificada: {after["ProductType"]} {after["HardwareModel"]} {after["ProductVersion"]} {after["BuildVersion"]}, porta {afterlink["porta"]}.')
            new = summary(same, afterlink, after)
            report = LOG / ('aparelho-' + new['utc'].replace(':','').replace('-','') + '.json')
            report.write_text(json.dumps(new, ensure_ascii=False, indent=2)+'\n')
            event('Consulta de hardware respondida pelo sistema Apple: ' + report.name)
            for attempt in range(3):
                try:
                    reread=verify(same)
                    break
                except RuntimeError:
                    if attempt==2:
                        raise
                    event('Serviço de arquivos ainda indisponível. Nova tentativa apenas de leitura.')
                    time.sleep(4)
            event('Releitura após o reinício validada: ' + reread.name)
            event('Os dados persistiram. O sistema respondendo é o da Apple. Não houve boot do Linux.')
            return
        if not lost and time.monotonic()-start>35:
            break
        time.sleep(0.25)
    event('Não foi possível confirmar o ciclo completo de saída e retorno do USB.')
    raise SystemExit(1)


if __name__ == '__main__':
    main()
