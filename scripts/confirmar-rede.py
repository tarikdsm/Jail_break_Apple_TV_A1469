#!/usr/bin/python3
"""Confere somente o anúncio AirPlay correspondente à Apple TV USB já validada."""
import ipaddress
import json
import re
import subprocess
from aparelho import LOG, ENV, ROOT, identify, utc


def main():
    uid,link,info=identify()
    target=info['EthernetAddress'].lower()
    if not re.fullmatch(r'(?:[0-9a-f]{2}:){5}[0-9a-f]{2}',target):
        raise ValueError('A unidade não forneceu a identidade Ethernet esperada')
    # O navegador resolve anúncios locais. Não se conecta às máquinas anunciantes.
    args=['avahi-browse','-rptk','_airplay._tcp']
    try:
        ans = subprocess.run(args,env=ENV,capture_output=True,timeout=15,check=True).stdout
    except subprocess.TimeoutExpired as exc:
        ans = exc.stdout or b''
    found=set()
    for raw in ans.decode('utf-8','replace').splitlines():
        fields=raw.split(';',9)
        if len(fields)!=10 or fields[0]!='=' or fields[4]!='_airplay._tcp':
            continue
        txt=dict(re.findall(r'"([A-Za-z0-9_.-]+)=([^"]*)"',fields[9]))
        if txt.get('deviceid','').lower()==target and txt.get('model')==info['ProductType']:
            ip=ipaddress.ip_address(fields[7])
            if ip.version==4:
                found.add(ip)
    if identify()[0]!=uid:
        raise RuntimeError('Dispositivo USB alterado durante a conferência')
    rec={'utc':utc(),'usb':link['id'],'placa':info['HardwareModel'],'sistema':info['BuildVersion'],
         'modelo':info['ProductType'],'servico':'_airplay._tcp',
         'ethernet_usb_confere_com_airplay':bool(found),'quantidade_ipv4':len(found),
         'aviso':'Verificação do sistema Apple. Nenhum teste de driver Ethernet Linux.'}
    log=LOG/('rede-'+rec['utc'].replace('-','').replace(':','')+'.json')
    log.write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n')
    print(log.relative_to(ROOT))
    print(rec)
    if not found:
        raise SystemExit('Sem anúncio AirPlay IPv4 correspondente durante esta consulta.')


if __name__=='__main__':
    main()
