#!/usr/bin/env python3
"""Confere a entrega de 30/12/2026 sem precisar da Apple TV ou de .trabalho."""
from pathlib import Path
import gzip
import hashlib
import json
import lzma
import re
import stat
import struct

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'saida'
LOG = ROOT / 'registros'
SHA_Z = 'b5445b34de60eb964d201dc2efaa238bd883a6e902ac29efd3a000b54387018c'
DTB = 's5l8947x-j33iap.dtb'
BUNDLE = 'boot-bundle-s5l8947x-j33iap.bin'


def check(cond, description):
    if not cond:
        raise ValueError(description)
    print('OK', description)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def newc(data):
    """Lê somente em memória o arquivo CPIO desta compilação. Não extrai caminhos."""
    match = re.search(rb'070701[0-9A-Fa-f]{104}bin\x00', data)
    if not match:
        raise ValueError('CPIO newc ausente')
    pos = match.start()
    entries = {}
    for _ in range(128):
        if data[pos:pos+6] != b'070701':
            raise ValueError('Cabeçalho CPIO inválido')
        fields = [int(data[i:i+8],16) for i in range(pos+6, pos+110, 8)]
        mode, size, nlen = fields[1], fields[6], fields[11]
        pos += 110
        if nlen > 256 or nlen < 2 or data[pos+nlen-1] != 0:
            raise ValueError('Nome no CPIO inválido')
        name = data[pos:pos+nlen-1].decode('ascii')
        pos = (pos+nlen+3) & ~3
        if name == 'TRAILER!!!':
            return entries
        if name in entries or pos+size > len(data):
            raise ValueError('Entrada repetida ou truncada no CPIO')
        entries[name] = (mode,data[pos:pos+size])
        pos = (pos+size+3) & ~3
    raise ValueError('Fim de CPIO ausente')


def image():
    files = {}
    for line in (OUT/'SHA256SUMS').read_text().splitlines():
        digest, name = line.split('  ')
        if not re.fullmatch(r'[a-zA-Z0-9._-]+', name) or name in files:
            raise ValueError('Nome de arquivo inválido ou repetido')
        data = (OUT/name).read_bytes()
        if sha(data) != digest:
            raise ValueError('Hash incorreto em ' + name)
        files[name] = data
    check(set(files) == {'zImage',DTB,BUNDLE,'kernel.config','vexpress-v2p-ca9.dtb'},
          'Cinco arquivos do manifesto local, com SHA-256 válido')
    z, dtb, b = files['zImage'],files[DTB],files[BUNDLE]
    check(sha(z) == SHA_Z and struct.unpack_from('<III', z, 0x24)==(0x016f2818,0,len(z)),
          'A zImage ARM é a mesma dos registros da Apple TV e da VM')
    check(struct.unpack_from('>II',dtb)==(0xd00dfeed,len(dtb)) and
          b'apple,j33iap\0apple,s5l8947x\0' in dtb and b'V2P-CA9\0' in files['vexpress-v2p-ca9.dtb'],
          'Árvores distintas da J33iAP e da VExpress')
    p = 480 + 32768
    final = p + len(z) + len(dtb)
    check(b[p:final] == z+dtb and 0<=len(b)-final<32 and not any(b[final:]) and len(b)%32==0,
          'O pacote ARM contém o kernel e a árvore da Apple TV')
    pos = z.index(b'\xfd7zXZ\x00\x00\x01')
    xz = lzma.LZMADecompressor(memlimit=256<<20)
    kernel = xz.decompress(z[pos:], max_length=64<<20)
    check(xz.eof and b'Linux version 7.3.11-a1469-ram' in kernel, 'Linux descompactado e versão identificada')
    cfg = gzip.decompress(kernel.split(b'IKCFG_ST',1)[1].split(b'IKCFG_ED',1)[0])
    check(cfg==files['kernel.config'], 'Configuração embutida idêntica a kernel.config')
    flags = set(cfg.decode().splitlines())
    required = ['ARCH_APPLE_S5L','S5L_FE','DRM_S5L8947X','USB_DWC2_PERIPHERAL','USB_CDC_COMPOSITE','ARCH_VEXPRESS','BLK_DEV_INITRD']
    absent = ['MTD','HFSPLUS_FS','DEVMEM','MODULES','KEXEC','NETCONSOLE','USB_STORAGE','MMC','ATA','SCSI']
    check(all('CONFIG_'+n+'=y' in flags for n in required) and
          not any('CONFIG_'+n+'='+v in flags for n in absent for v in 'ym'),
          'Configuração de diagnóstico em RAM com suporte às duas placas')
    ramfs = newc(kernel)
    for name in ['init','iniciar-rede','diagnostico','console-local']:
        mode, executable = ramfs[name if name=='init' else 'sbin/'+name]
        check(stat.S_ISREG(mode) and bool(mode & 0o111) and executable==(ROOT/'sistema'/name).read_bytes(),
              'Executável incorporado confere com sistema/'+name)
    auth = ramfs['root/.ssh/authorized_keys']
    check(stat.S_IMODE(auth[0])==0o600 and
          re.fullmatch(rb'ssh-ed25519 [A-Za-z0-9+/=]+ diagnostico-a1469\n',auth[1]) and
          b'PRIVATE KEY-----' not in kernel and
          [name for name in ramfs if name.startswith('root/.ssh/')] == ['root/.ssh/authorized_keys'],
          'Uma chave pública autorizada e nenhum cabeçalho de chave privada no kernel')
    return files


def report(name):
    return json.loads((LOG/name).read_text())


def main():
    files = image()
    hw = [report('aparelho-20261230T'+t+'Z.json') for t in ['191032','191546','191626']]
    for sample in hw:
        del sample['utc']
    h = hw[0]
    check(hw[0]==hw[1]==hw[2] and h['dispositivo']['TrustedHostAttached'] is True and
          h['dispositivo']['BuildVersion']=='12H1006' and h['dispositivo']['ProductType']=='AppleTV3,2' and
          h['dispositivo']['HardwareModel']=='J33iAP' and h['dtb_sha256']==sha(files[DTB]),
          'Três leituras coincidem quanto ao hardware, à confiança, ao sistema Apple e ao DTB')
    check(len(h['blocos'])==15 and all(s['primeira_faixa_confere'] for s in h['blocos']) and
          sum(s['interrupcoes_conferem'] is True for s in h['blocos'])==12,
          '15 faixas e 12 listas de interrupções comparadas com o DTB')
    wanted = {k:files[k] for k in ['zImage',DTB,BUNDLE]}
    wanted['LEIA-ME.txt']=(ROOT/'config/LEIA-ME-AFC.txt').read_bytes()
    wanted['SHA256SUMS']=''.join(f'{sha(data)}  {name}\n' for name,data in wanted.items()).encode()
    for stamp in ['191140','191206','191628']:
        afc=report(f'afc-20261230T{stamp}Z.json')
        check(afc['inicializacao_modificada'] is False and afc['diretorio_AFC']=='/Linux-A1469'
              and afc['total_bytes']==sum(map(len,wanted.values()))==9884830 and
              afc['arquivos']==[dict(arquivo=name,bytes=len(data),sha256_local=sha(data),
                                     sha256_relido=sha(data),identico=True) for name,data in wanted.items()],
              f'AFC {stamp[:2]}:{stamp[2:4]}:{stamp[4:]} UTC, 5 arquivos e 9.884.830 bytes')
    fail=report('afc-20261230T191548Z.json')
    check(not fail['arquivos'] and 'Falha' in fail['resultado'], 'Tentativa de leitura sem sucesso preservada')
    usb=(LOG/'eventos-apple-usb.log').read_text().splitlines()
    seq=[line.split('PRODUCT=')[-1].split('/')[1] for line in usb
         if ' add ' in line and re.search(r'/3-1 \(usb\) PRODUCT=',line)]
    check(seq==['12a7','1281','12a7'], 'Sequência USB em modo normal, recuperação e retorno ao modo normal')
    test=(LOG/'teste-20261230-190903.txt').read_text()
    check(all(k in test for k in [SHA_Z,'Placa: V2P-CA9','7.3.11-a1469-ram','SSH_E_RAM_OK','desligamento da VM']),
          'Teste de execução vinculado à zImage e à placa virtual V2P-CA9')
    print('Os registros documentam a persistência dos dados na Apple TV e o boot no QEMU.')
    print('Nenhum desses testes comprova que o Linux iniciou na Apple TV.')


if __name__=='__main__':
    main()
