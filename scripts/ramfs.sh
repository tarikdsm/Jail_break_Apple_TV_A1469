#!/usr/bin/env bash
set -euo pipefail
# Os modos dos arquivos do CPIO precisam ser idênticos em cada construção.
umask 0002
source "$(dirname "$0")/ambiente.sh"
cd "$PROJETO"
dest="$(mktemp -d "$AUX/ramfs-XXXXXX")"
trap 'rm -rf -- "$dest"' EXIT
chmod 755 "$dest"
arm="$AUX/armhf/usr"
keys="$AUX/chaves"
install -d -m 0700 "$keys" "$dest/root" "$dest/root/.ssh"
if [[ -n "${CHAVE_PUBLICA:-}" ]]; then
    # A verificação em diretório vazio usa unicamente a parte pública.
    test "$(wc -l < "$CHAVE_PUBLICA")" = 1
    grep -Eq '^ssh-ed25519 [a-zA-Z0-9+/=]+ diagnostico-a1469$' "$CHAVE_PUBLICA"
    ssh-keygen -l -f "$CHAVE_PUBLICA" > /dev/null
    cat "$CHAVE_PUBLICA" > "$dest/root/.ssh/authorized_keys"
else
    if [[ ! -e "$keys/cliente" ]]; then
        ssh-keygen -q -t ed25519 -N '' -C 'diagnostico-a1469' -f "$keys/cliente"
    fi
    # A chave privada do cliente nunca vai para o initramfs.
    ssh-keygen -y -f "$keys/cliente" > "$dest/root/.ssh/authorized_keys"
fi
chmod 0600 "$dest/root/.ssh/authorized_keys"
mkdir -p "$dest"/{bin,sbin,dev,proc,sys,etc,tmp,run,lib,usr/bin,usr/sbin,var,home}
ln -s /run "$dest/var/run"
ln -s /proc/mounts "$dest/etc/mtab"
install -m 755 "$arm/bin/busybox" "$arm/bin/dropbearkey" "$dest/bin/"
ln -s busybox "$dest/bin/sh"
install -m 755 "$arm/sbin/dropbear" "$dest/sbin/"
for lib in ld-linux-armhf.so.3 libc.so.6 libgcc_s.so.1 libcrypt.so.1 libz.so.1 libtommath.so.1 libtomcrypt.so.1 libgmp.so.10; do
    install -m 755 "$arm/lib/arm-linux-gnueabihf/$lib" "$dest/lib/"
done
install -m 755 sistema/init "$dest/init"
install -m 755 sistema/{iniciar-rede,console-local,diagnostico} "$dest/sbin"
echo 'root:x:0:0:Administrador:/root:/bin/sh' > "$dest/etc/passwd"
printf 'root:x:0:\ntty:x:5:\n' > "$dest/etc/group"
echo 'root:*:19000:0:99999:7:::' > "$dest/etc/shadow"
chmod 0600 "$dest/etc/shadow"
echo '/bin/sh' > "$dest/etc/shells"
printf '127.0.0.1 localhost a1469-ram\n' > "$dest/etc/hosts"
echo 'hosts: files' > "$dest/etc/nsswitch.conf"
cd "$dest"
# gen_init_cpio cria os nós de console no arquivo, sem mknod nem root.
gcc -O2 -o "$AUX/gen_init_cpio" "$LINUX/usr/gen_init_cpio.c"
python3 - <<'PY' > "$AUX/ramfs.lista"
from pathlib import Path
from stat import S_IMODE
for p in sorted(Path('.').rglob('*')):
    mode = S_IMODE(p.lstat().st_mode)
    if p.is_symlink():
        print(f'slink /{p} {p.readlink()} {mode:04o} 0 0')
    elif p.is_dir():
        print(f'dir /{p} {mode:04o} 0 0')
    else:
        print(f'file /{p} {p} {mode:04o} 0 0')
print("nod /dev/console 0600 0 0 c 5 1")
print("nod /dev/null 0666 0 0 c 1 3")
PY
"$AUX/gen_init_cpio" -t "$SOURCE_DATE_EPOCH" -o "$AUX/initramfs.cpio.tmp" "$AUX/ramfs.lista"
mv "$AUX/initramfs.cpio.tmp" "$AUX/initramfs.cpio"
ls -lh "$AUX/initramfs.cpio"
