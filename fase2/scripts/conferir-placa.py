#!/usr/bin/python3
"""Só leitura, por USB pareado e modo normal. Nenhum envio de imagem ou reinício."""
import hashlib
import json
from pathlib import Path
import plistlib
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'scripts'))
import aparelho as a

OUT = ROOT/'fase2/saida/j33i'
a.DTB = OUT/'s5l8947x-j33iap.dtb'
SOC = '/soc@30000000/'


def child(node, name):
    found = [c for c in node['children'] if c['name'].split('@', 1)[0] == name]
    if len(found) != 1:
        raise ValueError('Esperado um único nó de nome ' + name)
    return found[0]


def check(valid, desc):
    if not valid:
        raise RuntimeError('Rever a descrição de ' + desc)


def exists(node, key):
    return key in a.run('fdtget', '-p', str(a.DTB), node).decode().split()


def intervals(raw):
    check(len(raw) % 2 == 0, 'intervalos')
    return list(zip(raw[::2], raw[1::2]))


def compare():
    a.run('sha256sum', '-c', '--quiet', 'SHA256SUMS', cwd=OUT)
    uid, usb, info = a.identify()
    data = a.summary(uid, usb, info)
    data['zImage_sha256'] = hashlib.sha256((OUT/'zImage').read_bytes()).hexdigest()
    data['modo'] = 'USB normal, somente consultas. Sem carregamento do Linux.'
    data['limite'] = 'Comparação estática. Igualdade de campos não comprova o funcionamento elétrico.'
    tree = plistlib.loads(a.run('idevicediagnostics', '-u', uid, 'ioreg', 'IODeviceTree'))['IORegistry']
    io = child(child(tree, 'device-tree'), 'arm-io')

    def properties(path):
        n = io
        for name in path.split('/'):
            n = child(n, name)
        return n['properties']

    def dt(node, key):
        return a.prop(SOC + node, key)

    def string(node, key):
        return a.prop(SOC + node, key, 's')

    # Hipótese de leitura do formato ADT desta versão, sem extrapolar para outros SoCs.
    bitmap = properties('pmgr')['device-clocks']
    check(len(bitmap) == 94 * 44, 'formato da tabela PMGR')
    recs = {bitmap[i+28:i+44].split(b'\0')[0].decode('ascii'): bitmap[i:i+44]
            for i in range(0, len(bitmap), 44)}
    controller = 'clock-controller@f101008'
    clock_id, = dt(controller, 'phandle')
    pmgr = a.cells(properties('pmgr'), 'reg')[0]
    adjust = (dt(controller, 'reg')[0] - (pmgr + 0x1000)) // 4
    check(adjust == 2, 'deslocamento da janela PMGR')
    result = []

    def gate(adt, key, node, slot=0, raw=12, declared=True):
        r = recs[key]
        if declared:
            check(r[3] in a.cells(properties(adt), 'clock-gates'), key+' id')
        indexes = dt(node, 'clocks')[2*slot:2*slot+2]
        check(indexes == [clock_id, r[raw]-adjust], key+' gate')
        result.append({'nome': key, 'id_adt': r[3], 'registro_adt':r[raw],
                       'indice_linux': indexes[1], 'no': node, 'id_declarado_no_bloco':declared})

    for i in range(5):
        gate('uart'+str(i), 'UART'+str(i), f'serial@{0x2500000+i*0x100000:x}')
    for i in (0, 2):
        gate('i2c'+str(i), 'I2C'+str(i), f'i2c@{0x3200000+i*0x100000:x}')
    eth = 'ethernet@b000000'
    gate('ethernet', 'ETHERNET', eth)
    phy = 'phy@6000000'
    for slot, key in enumerate(['UPERF', 'USB-OTG0', 'USB-REG0', 'USB-USB20_0']):
        gate('usb0-complex', key, phy, slot, declared=slot in (1, 3))
    display = 'display-controller@a200000'
    for slot, (name, raw) in enumerate([('HPERF-RT', 12), ('RGBOUT', 13),
                                        ('HPERF-RT', 13), ('RGBOUT', 12), ('HDMI', 12)]):
        gate('hdmi' if name == 'HDMI' else 'rgbout', name, display, slot, raw, name != 'HPERF-RT')
    data['pmgr'] = {'bytes':len(bitmap), 'entradas':len(bitmap)//44, 'deslocamento':adjust,
                    'metodo':'Hipótese para esta tabela. ID em +3, nome em +28 e posições de gate em +12/+13. Índice DTB relativo a 0xf101008 e não a 0xf101000.',
                    'comparacoes':result, 'fora_da_comparacao':['scaler do display', 'CDMA desativado']}

    tuning = {}
    apple = properties('otgphyctrl0')
    for field in ['uotgtune1-device', 'uotgtune2-device', 'usbhostset-en-incrx']:
        value = a.cells(apple, field)
        check(value == dt(phy, 'apple,'+field), field)
        tuning[field] = hex(value[0])
    check(not exists(SOC+phy, 'apple,ref-clock-sel'), 'seletor de referência não forçado')
    check(dt(phy,'reg')[2:4] == a.cells(properties('usb0-complex'),'reg'), 'USB complexo')
    udc = 'usb@6100000'
    check(dt(udc, 'phys') == dt(phy, 'phandle') + [0], 'PHY OTG')
    check(string(udc, 'dr_mode') == 'peripheral' and string('usb@6400000', 'status') == 'disabled', 'modo USB')
    data['usb_placa'] = {'coincidencias':tuning, 'ref_clock_sel_adt':a.cells(apple,'ref-clock-sel')[0],
                        'seletor_no_dtb':'ausente, conserva os bits de entrada do PHY',
                        'modo':'peripheral', 'segundo_registro_phy':'corresponde ao usb0-complex'}

    ethphy = properties('ethernet/ethphy0')
    compatible = ethphy['compatible'].split(b'\0')[0].decode('ascii')
    check(compatible == 'ethphy,smsc8742' and string(eth,'phy-mode') == 'rmii', 'tipo de PHY')
    pmu = 'i2c@3200000/pmu@74'
    pmu_adt = properties('i2c0/pmu')
    check(dt(pmu, 'reg') == a.cells(pmu_adt,'reg')[:1], 'endereço da PMU')
    pmuirq = dt(pmu,'interrupts')
    check(pmuirq[0] == a.cells(pmu_adt, 'interrupts')[0], 'linha da PMU')
    reset = pmu+'/eth_phy_reset@58'
    check(dt(eth,'phy-supply') == dt(reset,'phandle'), 'vínculo com a PMU')
    check(dt(eth,'phy-handle') == dt(eth+'/mdio/ethernet-phy@0','phandle'), 'vínculo MDIO')
    check(not exists(SOC+eth,'local-mac-address'), 'remoção de MAC de exemplo')
    data['ethernet'] = {'compatibilidade_adt':compatible,'interface_dtb':string(eth,'phy-mode'),
                       'endereco_mdio_dtb':dt(eth+'/mdio/ethernet-phy@0','reg')[0],
                       'pmu_i2c':hex(dt(pmu,'reg')[0]), 'linha_pmu':pmuirq[0],
                       'irq_adt_pmu':a.cells(pmu_adt,'interrupts'), 'irq_dtb_pmu':pmuirq,
                       'irq_adt_phy':a.cells(ethphy,'interrupts'), 'irq_dtb_phy':'consulta periódica do PHY',
                       'reset_adt_ultimos_campos':[hex(v) for v in a.cells(ethphy,'function-phy_reset')[-2:]],
                       'reset_linux':[hex(dt(reset,f)[0]) for f in ('reg','mask')],
                       'limite':'A codificação e a polaridade elétrica do reset e das IRQs não foram comprovadas. Endereço MDIO assumido pelo port. RMII inferido pela família do PHY.'}
    linux_ranges = intervals(dt(display, 'reg'))
    rgb = intervals(a.cells(properties('rgbout'),'reg'))
    hdmi = intervals(a.cells(properties('hdmi'),'reg'))
    def covers(window, fragment):
        base, n = window
        off, size = fragment
        return base <= off and off+size <= base+n
    check(len(rgb) == 2 and all(covers(linux_ranges[i], p) for i,p in enumerate(rgb)),'RGBOUT')
    check(len(hdmi) == 9 and all(covers(linux_ranges[2], p) for p in hdmi),'HDMI')
    apple_irqs = a.cells(properties('rgbout'),'interrupts') + a.cells(properties('hdmi'),'interrupts')
    dt_irqs = dt(display,'interrupts')
    data['video'] = {'rgbout_adt':rgb, 'hdmi_adt':hdmi, 'janelas_linux':linux_ranges,
                     'faixas_adt_contidas':len(rgb)+len(hdmi), 'irq_adt':apple_irqs,'irq_linux':dt_irqs,
                     'ausente_no_linux':sorted(set(apple_irqs)-set(dt_irqs)),
                     'limite':'Janelas maiores em Linux, IRQ 45 ausente no DTB, scaler fora da comparação. Nenhuma verificação de vídeo real.'}
    for node in ['dma-controller@7000000','nand-controller@1200000','nand-controller@1300000']:
        check(string(node,'status')=='disabled',node)
    return data


if __name__ == '__main__':
    out = ROOT/'fase2/registros'/('placa-'+a.utc().replace(':','').replace('-','')+'.json')
    try:
        report = compare()
    except (KeyError, ValueError, RuntimeError) as err:
        out.write_text(json.dumps({'erro':str(err),'utc':a.utc()},ensure_ascii=False,indent=2)+'\n')
        raise SystemExit(str(err))
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    print(out, report['dispositivo']['HardwareModel'], report['dispositivo']['BuildVersion'])
    print(len(report['blocos']), 'blocos,', sum(b['interrupcoes_conferem'] is True for b in report['blocos']),
          'comparações de IRQ,', len(report['pmgr']['comparacoes']), 'índices PMGR e',
          report['video']['faixas_adt_contidas'], 'faixas de vídeo')
