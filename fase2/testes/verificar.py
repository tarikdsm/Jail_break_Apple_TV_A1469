#!/usr/bin/python3
"""Conferência portátil do material entregue. Não usa o USB, QEMU, rede ou chaves privadas."""
import hashlib
import json
import lzma
from pathlib import Path
import re
import stat
import struct
import sys
import zlib

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'testes'))
from evidencias import newc

BASE = ROOT/'fase2'
REG = BASE/'registros'
OUT = BASE/'saida'
BOARD = 's5l8947x-j33iap.dtb'
BUNDLE = 'boot-bundle-s5l8947x-j33iap.bin'
VIRT = 'vexpress-v2p-ca9.dtb'
SUITES = {'s5l-fe-a1469':5,'s5l-usb-phy-a1469':3,'s5l-video-a1469':4}


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def get_manifest(folder, required):
    items = {}
    for line in (folder/'SHA256SUMS').read_text().splitlines():
        h, name = line.split('  ')
        need(name in required and name not in items, 'Manifesto inesperado em ' + str(folder))
        need(sha(folder/name) == h, 'Hash divergente de ' + str(folder/name))
        items[name] = h
    need(items.keys()==required, 'Lista incompleta em ' + str(folder))
    return items


def tree(path):
    """Leitor mínimo do formato Flattened Device Tree v17, sem libfdt."""
    buf = path.read_bytes()
    magic,size,off,strings,_,version,_,_,nstr,nstruct = struct.unpack_from('>10I',buf)
    need(magic==0xd00dfeed and size==len(buf) and version==17, 'Cabeçalho DTB')
    need(0<off<off+nstruct<=strings<=strings+nstr<=size, 'Limites DTB')
    names, nodes, stack, pos = buf[strings:strings+nstr], {}, [], off
    while pos < off+nstruct:
        token, = struct.unpack_from('>I', buf, pos)
        pos += 4
        if token == 1:
            last = buf.index(b'\0', pos, off+nstruct)
            stack.append(buf[pos:last].decode('ascii'))
            path = '/'.join(stack) or '/'
            need(path not in nodes, 'Nó DTB repetido')
            nodes[path] = {}
            pos = (last+4)&~3
        elif token == 2:
            stack.pop()
        elif token == 3:
            n, start = struct.unpack_from('>II', buf, pos)
            pos += 8
            key = names[start:names.index(b'\0',start)].decode('ascii')
            node = nodes['/'.join(stack) or '/']
            need(key not in node and pos+n<=off+nstruct, 'Propriedade DTB inválida')
            node[key] = buf[pos:pos+n]
            pos = (pos+n+3)&~3
        elif token == 4:
            continue
        elif token == 9:
            need(not stack, 'DTB incompleto')
            return nodes
        else:
            raise ValueError('Marcador desconhecido no DTB')
    raise ValueError('Sem fim de DTB')


def image(profile):
    output = OUT/profile
    required = {BOARD, VIRT, 'zImage', 'kernel.config'}
    if profile == 'j33i':
        required.add(BUNDLE)
    hashes = get_manifest(output, required)
    z = (output/'zImage').read_bytes()
    need(struct.unpack_from('<3I', z, 36)==(0x016f2818, 0, len(z)), 'Cabeçalho ARM divergente')
    if profile == 'j33i':
        dt = (output/BOARD).read_bytes()
        bundle = (output/BUNDLE).read_bytes()
        start = bundle.find(z)
        need(32768 + 32 <= start and (start - 32768) % 32 == 0 and bundle.count(z) == 1,
             'Entrada autorrelocável ou posição da zImage')
        need(bundle[start+len(z):start+len(z)+len(dt)] == dt, 'DTB não segue a zImage no pacote')
        padding = bundle[start+len(z)+len(dt):]
        need(len(bundle) % 32 == 0 and len(padding) < 32 and not any(padding) and
             b'PRIVATE KEY-----' not in bundle, 'Alinhamento ou conteúdo do pacote de partida')
    xz = lzma.LZMADecompressor(memlimit=256<<20)
    raw = xz.decompress(z[z.index(b'\xfd7zXZ\x00\x00\x01'):], max_length=64<<20)
    need(xz.eof and raw.count(b'IKCFG_ST')==1, 'XZ ou IKCONFIG')
    conf = (output/'kernel.config').read_bytes()
    need(zlib.decompress(raw[raw.index(b'IKCFG_ST')+8:], 31)==conf, 'Configuração incorporada diferente')
    lab = profile=='bancada'
    release = '7.3.11-a1469-' + ('lab' if lab else 'r2')
    need(('Linux version '+release+' ').encode() in raw, 'Versão inesperada')
    flags = set(conf.decode().splitlines())
    required = set(('ARCH_APPLE_S5L APPLE_AIC1 APPLE_S5L_WATCHDOG WATCHDOG_HANDLE_BOOT_ENABLED '
                    'ARM_S5L8947X_CPUFREQ S5L_FE SMSC_PHY PHY_APPLE_S5L_USB USB_CDC_COMPOSITE '
                    'USB_DWC2_PERIPHERAL USB_F_ACM USB_F_ECM DRM_S5L8947X SENSORS_APPLE_PMU '
                    'ARCH_VEXPRESS BLK_DEV_INITRD ARM_PAN IKCONFIG_PROC').split())
    forbidden = set(('MTD USB_STORAGE SCSI MMC HFSPLUS_FS DEVMEM MODULES KEXEC NETCONSOLE '
                     'I2C_CHARDEV S5L8947X_CDMA WLAN SOUND USB_EHCI_HCD').split())
    (required if lab else forbidden).update('KUNIT USB_DUMMY_HCD USB_NET_CDCETHER USB_ACM'.split())
    need(all('CONFIG_'+name+'=y' in flags for name in required), 'Driver requerido ausente')
    need(all('CONFIG_'+name+'='+v not in flags for name in forbidden for v in 'ym'), 'Recurso inesperado')
    need('CONFIG_WATCHDOG_OPEN_TIMEOUT=0' in flags, 'Tempo limite inesperado')
    files = newc(raw)
    for name in ('init','diagnostico','iniciar-rede','console-local'):
        src = (ROOT if name=='console-local' else BASE)/'sistema'/name
        mode, content = files[name if name=='init' else 'sbin/'+name]
        need(content==src.read_bytes() and stat.S_IMODE(mode)==0o755, 'Initramfs divergente em '+name)
    auth = files['root/.ssh/authorized_keys']
    need([n for n in files if n.startswith('root/.ssh/')] == ['root/.ssh/authorized_keys']
         and stat.S_IMODE(auth[0])==0o600 and b'PRIVATE KEY-----' not in raw
         and re.fullmatch(rb'ssh-ed25519 [A-Za-z0-9+/=]+ diagnostico-a1469\n',auth[1]),'Material de diagnóstico')
    for n in ('teste-enlace','teste-mac'):
        need(('sbin/'+n in files)==lab, 'Perfis misturados em '+n)
        if lab:
            elf = files['sbin/'+n][1]
            need(elf[:6]==b'\x7fELF\x01\x01' and struct.unpack_from('<H',elf,18)[0]==40,'Programa de teste ARM')
    for marker in ['WDT_LAB_EBUSY', *SUITES]:
        need((marker.encode() in raw)==lab, 'Mistura de testes na imagem')
    t = tree(output/BOARD)
    soc = '/soc@30000000/'
    need(t['/']['model']==b'S5L8947X j33iap\0' and t['/']['compatible'].startswith(b'apple,j33iap\0') and
         not any(k.startswith('laboratorio,') for k in t['/']), 'DTB errado para a placa')
    need(t['/memory@80000000']['reg']==struct.pack('>II',0x80000000,0x1f000000), 'Mapa da RAM')
    for node in ('nand-controller@1200000','nand-controller@1300000','dma-controller@7000000','usb@6400000'):
        need(t[soc+node]['status']==b'disabled\0', 'Controlador indevido '+node)
    eth = t[soc+'ethernet@b000000']
    need(eth['phy-mode']==b'rmii\0' and 'local-mac-address' not in eth and 'phy-supply' in eth,
         'Vínculo Ethernet')
    need(t[soc+'usb@6100000']['dr_mode']==b'peripheral\0' and
         'apple,ref-clock-sel' not in t[soc+'phy@6000000'], 'Configuração USB')
    need(tree(output/VIRT)['/']['model']==b'V2P-CA9\0','DTB de referência')
    print(f'{profile} · {len(z)} bytes · {release} · {len(files)} entradas CPIO · {hashes["zImage"]}')
    return hashes


def virtual():
    checks = get_manifest(OUT/'virtual',{'j33i-lab.dtb','j33i-lab-fe.dtb','j33i-lab-wdt.dtb'})
    for name in checks:
        t=tree(OUT/'virtual'/name)
        props=t['/']
        need(props['model']==b'J33i laboratorio QEMU\0' and props['compatible'].startswith(b'laboratorio,j33i-virtual\0'),
             'DTB de laboratório')
        need(('laboratorio,rede' in props)==('-fe.' in name), 'MAC emulado')
        need(('laboratorio,simula-falha-wdt' in props)==('-wdt.' in name), 'WDT de laboratório')
        if '-wdt.' in name:
            need(props['laboratorio,simula-falha-wdt']==b'', 'Propriedade booleana com valor')
    return checks


def hardware(j):
    usb = next((d for p in sorted(REG.glob('placa-*.json'),reverse=True) if
                (d:=read(p)).get('zImage_sha256')==j['zImage'] and d['dtb_sha256']==j[BOARD]),None)
    need(usb,'Sem consulta real vinculada a esta compilação')
    unit = usb['dispositivo']
    need(unit['ProductType']=='AppleTV3,2' and unit['HardwareModel']=='J33iAP' and
         unit['BuildVersion']=='12H1006' and unit['ChipID']==0x8947 and unit['BoardId']==0 and
         unit['TrustedHostAttached'] and usb['usb']['id']=='05ac:12a7','Identificação física diferente')
    need(len(usb['blocos'])==15 and all(b['primeira_faixa_confere'] for b in usb['blocos'])
         and sum(b['interrupcoes_conferem'] is True for b in usb['blocos'])==12 and
         len(usb['pmgr']['comparacoes'])==17 and usb['video']['ausente_no_linux']==[45], 'Comparações USB')
    afc=read(REG/'afc-20261230T201109Z.json')
    need(afc['modo']=='somente reler e conferir' and not afc['inicializacao_modificada']
         and afc['total_bytes']==9884830 and len(afc['arquivos'])==5 and
         all(v['identico'] and v['sha256_local']==v['sha256_relido'] for v in afc['arquivos']) and
         next(v for v in afc['arquivos'] if v['arquivo']=='zImage')['sha256_relido']==sha(ROOT/'saida/zImage'),
         'AFC da primeira etapa')
    print('A1469 física · 15 blocos, 12 comparações de IRQ, 17 índices propostos e 5 arquivos AFC íntegros.')


def tests(profiles, v):
    cases = set()
    failures = []
    old = 0
    for p in sorted(REG.glob('boot-*.json')):
        r = read(p)
        log = p.with_suffix('.log')
        need(sha(log)==r['sha256_log'],'Console alterado em '+p.name)
        if r['resultado']!='aprovado':
            failures.append(p.name)
            continue
        b = r['perfil']
        if r['zImage']!=profiles[b]['zImage'] or r['dtb'] not in {*v.values(),profiles[b][VIRT]}:
            old+=1
            continue
        text=log.read_text()
        need(r['saida_qemu']==0 and 'APROVADO_IDENTIDADE' in text and 'APROVADO_TAINT_FINAL' in text
             and 'APROVADO_SEM_NAND' in text and not re.search(r'Kernel panic|WARNING: CPU|BUG: |not ok \d+',text),
             'Console inesperado em '+p.name)
        if b=='bancada':
            need(r.get('kunit')==SUITES,'Suítes KUnit incompletas')
            for suite,n in SUITES.items():
                need(f'# {suite}: pass:{n} fail:0 skip:0 total:{n}' in text,'Resultado KUnit em '+p.name)
        if r.get('usb'):
            need('ACM_OK bytes_por_sentido=17996 transferencias_por_sentido=44' in text and
                 'ECM_OK UDP_por_sentido=88 bytes_por_sentido=35992' in text,'USB do convidado')
        if r['maquina']=='vexpress-a9':
            need(r['dtb']==profiles[b][VIRT], 'DTB VExpress')
            if b=='j33i' or r['usb']:
                cases.add('vexpress-'+b)
            continue
        if r.get('partida'):
            need(b=='j33i' and r.get('bundle_fisico')==profiles[b].get(BUNDLE) and
                 r.get('bundle_laboratorio') and r['dtb']==v['j33i-lab.dtb'] and
                 r.get('carga_inicial')=='0x8fe00000' and r.get('hdmi_prekernel_laboratorio') is False,
                 'Cadeia de partida ou pacote físico divergente')
            cases.add('partida')
        need('LAB_J33I_EMULADA' in text and 'apple-aic1-timer' in text and
             r['depois'][0]>r['antes'][0] and r['depois'][4]>r['antes'][4],'Modelo sem interrupções')
        if r.get('ethernet'):
            counts = r['fe_final']
            need(r['dtb']==v['j33i-lab-fe.dtb'] and counts[0]==15 and counts[9]==5 and
                 'APROVADO_LINK_100_FULL' in text and 'APROVADO_MAC_REABERTO' in text and
                 counts[5:7]==[0,0] and counts[11:13]==[0,0],'Ethernet virtual')
            if b=='bancada':
                lost=bool(r.get('perder_irq'))
                need(counts[3:5]==[1024,1024] and counts[7]==counts[8]==(552660 if lost else 618560)
                     and counts[13]==(897 if lost else 1024) and r['fe_suprimidos']==(127 if lost else 0)
                     and text.count('FE_OK quadros=512')==2 and text.count('NETDEV WATCHDOG:')==int(lost),
                     'Anéis de descritores e notificações')
                if lost:
                    cases.add('recuperacao')
                elif r['usb'] and r['frequencias']:
                    cases.add('trafego')
            elif r['frequencias']:
                cases.add('mac-j33i')
        if r.get('wdt') and r['duracao']==185:
            fail=r.get('falha_wdt')
            need(r['dtb']==v['j33i-lab-wdt.dtb' if fail else 'j33i-lab.dtb'],'DTB do ensaio de tempo')
            sig = r['amostras']
            need(len(sig)>=35, 'Amostras insuficientes')
            for x in sig:
                need(x['wdt_compensado']==x['espelho_wdt']+x['antigos']-x['novos']+
                     (x['voltas_naturais']<<32),'Compensação do WDT')
            dt=(sig[-1]['wdt_compensado']-sig[0]['wdt_compensado'])/24000000
            need(abs(dt-r['intervalo_host_s'])<.4 and abs(dt-r['intervalo_aic_s'])<.03 and
                 abs(dt-r['intervalo_wdt_s'])<.00001 and abs(r['uptime_s'][1]-r['uptime_s'][0]-185)<.4,
                 'Continuidade dos relógios')
            if fail:
                need(b=='bancada' and r['voltas_wdt']==1 and r['rearmes']==0 and 'WDT_LAB_EBUSY' in text and
                     'Read of boolean property' not in text, 'Falha simulada do watchdog')
                cases.add('wdt-falha')
            else:
                need(b=='j33i' and r['voltas_wdt']==0 and r['rearmes']==6,'Watchdog em funcionamento')
                cases.add('wdt-normal')
    must={'partida','vexpress-bancada','vexpress-j33i','mac-j33i','trafego','recuperacao','wdt-normal','wdt-falha'}
    need(cases>=must,'Faltam testes finais de '+str(must-cases))
    ssh=(REG/'ssh-local-20261230-201020.txt').read_text()
    need('SSH_E_RAM_OK' in ssh and profiles['j33i']['zImage'] in ssh,'Teste local SSH')
    print(f'{len(cases)} casos de boot finais e SSH local conferidos. Histórico adicional com {old} aprovações e {len(failures)} falhas preservadas.')
    qt=set()
    for p in REG.glob('qtest-*.json'):
        d=read(p)
        need(d['resultado']=='ok' and d['saida_qemu']==0 and
             d['sha256']['fase2/registros/'+p.with_suffix('.log').name]==sha(p.with_suffix('.log')),'QTest '+p.name)
        if d['sha256']['fase2/emulador/j33i-lab.c']!=sha(BASE/'emulador/j33i-lab.c'):
            continue
        o=d['opcoes']
        for resource in ['emulador/s5l-fe-lab.c','emulador/s5l-fe-lab.h','testes/qtest.py']:
            need(d['sha256']['fase2/'+resource]==sha(BASE/resource),'Origem QTest')
        qt.add((o['ram_mib'],o['fe_loopback'],o['fe_lost_irq'],d['verificacoes']))
    need(qt>={(m,fe,loss,n) for m in (496,512) for fe,loss,n in
              [(False,False,941),(True,False,1480),(True,True,1492)]},'Matriz QTest v3')
    print('QTest v3 · 6 configurações verificadas, com e sem Ethernet e notificação suprimida.')


def rebuilds():
    log=sorted(REG.glob('reproducao-*.log'))[-1].read_text()
    paths={p.relative_to(ROOT).as_posix() for p in OUT.glob('*/*') if p.is_file()}
    compared=set(re.findall(r'^Idêntico (.+)$',log,re.M))
    need(paths==compared and len(paths)==15 and 'Reconstrução limpa conferida' in log,
         'Lista de arquivos da reconstrução independente')
    other=REG/'emulador-limpo-20261230T201448Z-qtest-20261230T201851290548Z.json'
    check=read(other)
    need(check['resultado']=='ok' and check['verificacoes']==1492 and
         check['opcoes']=={'fe_loopback':True,'fe_lost_irq':True,'ram_mib':496} and
         check['sha256']['fase2/registros/'+check['log']]==sha(other.with_suffix('.log')),
         'QTest da reconstrução independente')
    for item in ('emulador/j33i-lab.c','emulador/s5l-fe-lab.c','emulador/s5l-fe-lab.h','testes/qtest.py'):
        need(check['sha256']['fase2/'+item]==sha(BASE/item),'Arquivos da reconstrução de QEMU')
    print('Reconstruções · 15 comparações registradas e QTest independente com 1.492 verificações.')


def main():
    profiles={p:image(p) for p in ['j33i','bancada']}
    need(profiles['j33i'][BOARD]==profiles['bancada'][BOARD], 'DTBs físicos diferentes')
    hardware(profiles['j33i'])
    tests(profiles,virtual())
    rebuilds()
    print('Conferência local concluída. A execução de Linux foi em máquinas virtuais.')


if __name__ == '__main__':
    main()
