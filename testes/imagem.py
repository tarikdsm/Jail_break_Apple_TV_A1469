#!/usr/bin/python3
"""Verificações estáticas do pacote do A1469, sem conectar à Apple TV."""
import hashlib
from pathlib import Path
import struct
import subprocess
import sys

base = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(base/'scripts'))
from aparelho import OUT, WORK, DTB, prop, run

def require(ok, desc):
    if not ok:
        raise RuntimeError(desc)
    print('OK', desc)


def main():
    run('sha256sum', '--quiet', '-c', 'SHA256SUMS', cwd=OUT)
    image = (WORK/'obj/arch/arm/boot/Image').read_bytes()
    cpio = (WORK/'initramfs.cpio').read_bytes()
    z = (OUT/'zImage').read_bytes()
    dt = DTB.read_bytes()
    b = (OUT/'boot-bundle-s5l8947x-j33iap.bin').read_bytes()
    config = (OUT/'kernel.config').read_text().splitlines()
    require(struct.unpack_from('<III',z,0x24)==(0x016f2818,0,len(z)), 'Cabeçalho ARM zImage e tamanho')
    require(struct.unpack_from('>II',dt)==(0xd00dfeed,len(dt)), 'Cabeçalho FDT e tamanho')
    require(b.find(z)==480+32768 and b.count(z)==1 and b.find(dt)==b.find(z)+len(z)
            and len(b)%32==0 and len(b)-b.find(dt)-len(dt)<32
            and not any(b[b.find(dt)+len(dt):]), 'Pacote contém a zImage seguida pelo DTB, com alinhamento válido')
    require(prop('/','model','s')=='S5L8947X j33iap' and prop('/','compatible','s').split()[:2]==
            ['apple,j33iap','apple,s5l8947x'], 'Placa J33iAP e SoC S5L8947X')
    require(prop('/memory@80000000','reg')==[0x80000000,0x1f000000], 'Faixa de RAM declarada pelo port')
    require(prop('/soc@30000000/usb@6100000','dr_mode','s')=='peripheral' and
            'rdinit=/init' in prop('/chosen','bootargs','s') and 'netconsole' not in prop('/chosen','bootargs','s'),
            'Interface USB em modo periférico e processo inicial em RAM')
    for address in ('1200000','1300000'):
        require(prop('/soc@30000000/nand-controller@'+address,'status','s')=='disabled',
                'Controlador NAND desativado no DTB ' + address)
    required = ('ARCH_APPLE_S5L','S5L_FE','APPLE_AIC1','USB_DWC2_PERIPHERAL','USB_CDC_COMPOSITE',
                'DRM_S5L8947X','PHY_APPLE_S5L_USB','APPLE_S5L_WDT_CLKEVT','ARM_APPENDED_DTB','ARM_PAN',
                'SENSORS_APPLE_PMU','THERMAL','BLK_DEV_INITRD','ARCH_VEXPRESS','CLK_SP810')
    disabled = ('MTD','MTD_S5L8947X_FMI','MTD_S5L8947X_FTL','MODULES','HFSPLUS_FS','DEVMEM','NETCONSOLE','KEXEC')
    require(all('CONFIG_'+name+'=y' in config for name in required), 'Drivers do diagnóstico e da placa virtual incluídos')
    require(not any('CONFIG_'+name+'='+v in config for name in disabled for v in ('y','m')),
            'Sem MTD, FTL, HFS+, módulos, /dev/mem, kexec ou netconsole')
    require(cpio in image and b'Linux version 7.3.11-a1469-ram' in image, 'Initramfs embutido na Image do Linux 7.3.11')
    # A imagem comprimida ARM usa um fluxo XZ e sua contagem de bytes originais no final.
    compressed = (WORK/'obj/arch/arm/boot/compressed/piggy_data').read_bytes()
    require(compressed in z and compressed.startswith(b'\xfd7zXZ\x00'), 'Fluxo XZ presente no kernel entregue')
    import lzma
    decoded = lzma.LZMADecompressor().decompress(compressed)
    if decoded != image:
        # O script xzkern pode usar filtros BCJ e padding antes do campo de tamanho.
        require(decoded.startswith(image) and not any(decoded[len(image):]), 'Conteúdo descompactado confere com Image')
    else:
        print('OK Conteúdo descompactado confere byte por byte com Image')
    keys = WORK / 'chaves'
    public = run('ssh-keygen','-y','-f',str(keys/'cliente')).strip()
    require(public in cpio and b'PRIVATE KEY-----' not in image and b'PRIVATE KEY-----' not in b,
            'Chave pública correta, sem cabeçalho de chave privada no pacote')
    print('SHA256 zImage',hashlib.sha256(z).hexdigest())
    print('SHA256 pacote',hashlib.sha256(b).hexdigest())


if __name__=='__main__':
    main()
