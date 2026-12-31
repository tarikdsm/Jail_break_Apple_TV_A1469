# Fase 5 · etasonATV e Linux pelo retorno da suspensão

**Responsável pelos passos atuais: Kimi K3.1 Pro.** Em 31/12/2026, o proprietário autorizou explicitamente a instalação persistente do jailbreak e dos componentes necessários na NAND, sem restauração do aparelho. Esta fase segue a [rota publicada pelo codetiger](https://github.com/codetiger/blog/blob/abd7fe5cd9a27fcbdaa8dc1f074dd7cddd53c415/src/content/posts/booting-mainline-linux-on-a-13-year-old-apple-tv-3.mdx), preservando tvOS.

## Estado

- A fase 4 comprovou PWND e o `memmove` das iBSS `12H1006` e `10B329a`, mas nenhum handoff confirmou execução da iBSS.
- O instalador `blackb0x` foi compilado do commit `444f20dda5287d2f41cc53c0a24d43e8c4f95e8a`, junto com todas as dependências fixadas.
- O `--dry-run` reconstruiu a suíte `AppleTV3,2 / 12H1006` da CI `49118733110`, incluindo a ramdisk de 42 MB, sem enviar payloads.
- A instalação real `etasonATV` enviou todos os componentes com sucesso, incluindo a ramdisk e o kernel, e o aparelho saiu de Recovery após `bootx`. O log público está em [`instalar-etasonatv-20261231T181757.677966Z.log`](../fase4/registros/instalar-etasonatv-20261231T181757.677966Z.log).
- O tvOS iniciou em `05ac:12a7`, mas o acesso root não foi comprovado: `com.apple.afc2` forneceu o descritor inicial, enquanto `afc_read_directory` falhou com `AFC_E_MUX_ERROR` e o `sshd` não respondeu. O `postinstall` não foi lido.
- **Pausa em 18:37 UTC de 31/12/2026.** O próximo passo é o `--tether-boot` diagnóstico, ainda não executado. O [diário completo](../docs/DIARIO-5.md) contém todos os comandos, resultados e o procedimento de retomada.

## Cadeia planejada

1. Instalar `etasonATV` pela ferramenta oficial do fork Blackb0x.
2. Iniciar tvOS normalmente sem micro-USB e confirmar o jailbreak por AFC2/SSH.
3. Definir `auto-boot=true` para evitar o problema documentado de `auto-boot=1`.
4. Copiar o `kloader` e o bundle Linux para o aparelho.
5. Executar `kloader-9f600000`, que arma o retorno da suspensão para o início do bundle.
6. Confirmar versão do kernel, memória, console e rede na unidade física antes de qualquer mudança adicional no armazenamento.

A rota depende de tvOS e do jailbreak para obter `tfp0`. Nenhum componente Apple será removido nesta fase.

## Wake direto em 0x9f600000

O [`kloader` público](https://github.com/axi0mX/ios-kexec-utils) do commit `14e7edbe282eab095b3c4556311f36195ec19b14` foi alterado por `scripts/preparar-kloader.py` em uma única instrução:

```text
0xab8a: MOVT R0, #0x9f00 → MOVT R0, #0x9f60
```

O binário foi assinado com os direitos `tfp0` e conferido na desmontagem. SHA-256 final: `6c9cb477d2f580e42690b5d49753a2be192797545263407bb69ddabacaf2beec`.

O bundle r2 tem 4.630.176 bytes (`0x46a6a0`) e ocupará `0x9f600000..0x9fa6a6a0`, acima do teto do XNU (`0x9f570000`) e abaixo de `0xa0000000`. Se `vm_write` recusar essa faixa, a contingência será a cadeia fragmentada `pin` + `stage1` descrita no artigo.

## Verificações e registros

- Binários do instalador: `blackb0x` SHA-256 `4571dc6ef5687af2dfe56b6e85a1959b9297bdc5927c959f59228f919ed22037`; `blackb0x-pwn` SHA-256 `13a4338ab4e571d8f351aa1c5764d28486f684b8e7a4c8a87cc99a138a8d39c7`.
- iBSS da suíte: SHA-256 `dfa202b33c193500f9c754ab13211397022af49c93f1450d00743473d0b497ee`.
- iBEC da suíte: SHA-256 `6e63e4f876c7ffb8812506f7783042b354d55daf497bac76b7c22ec7958f09d3`.
- Ramdisk: SHA-256 `d6d173d4b02a9a0f6b8435b514cf76f9e4a9f7ff9c87a15343e799cc102d1bd4`.
- [`registros/`](registros/): dry-run sanitizado, instalação, preparação do `kloader` e evidências físicas posteriores.

Os firmwares e fontes derivados dos IPSWs permanecem em `.trabalho/`, fora do Git. Os logs públicos omitem ECID, NONC, SRNM e identificadores individuais.

## Retomada

Com a unidade em SecureROM DFU (`05ac:1227`, CPID `8947`, SRTG `iBoot-1458.2`, sem PWND):

```bash
python3 -B fase4/scripts/usb-estado.py

env -u GIT_CONFIG_COUNT -u GIT_CONFIG_KEY_0 -u GIT_CONFIG_VALUE_0 \
  python3 -B fase4/scripts/executar-registrado.py tether-boot-diagnostico 900 \
  .trabalho/fase4/fontes/Blackb0x-full/build/blackb0x --tether-boot
```

Depois do boot normal:

```bash
fase5/saida/afc2-estado
fase5/saida/afc2-arquivo list /
```

Somente com shell root funcional, copiar o `kloader` e o bundle, definir `nvram auto-boot=true` e executar o wake. Se a memória falhar, preparar `pin`/`stage1`. Não repetir a instalação persistente automaticamente.
