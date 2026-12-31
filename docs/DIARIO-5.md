# Apple TV A1469 · Diário da quinta fase

**31 de dezembro de 2026 · Horários em UTC · Executor e responsável: Kimi K3.1 Pro**

[Relatório acumulado](../00-RELATORIO.md) · [Fase 4](DIARIO-4.md) · [Guia da fase 5](../fase5/README.md)

## Estado ao pausar

A instalação `etasonATV` foi enviada integralmente e o `bootx` saiu de Recovery. O aparelho iniciou tvOS em modo normal. **O acesso root por SSH/AFC2 não foi comprovado, o `postinstall` não foi lido e o Linux físico ainda não iniciou.** A próxima etapa preparada é o `--tether-boot` diagnóstico, que precisa de novo DFU. Nenhuma execução de `--tether-boot` ocorreu nesta fase.

O proprietário pediu pausa às 18:37 UTC. Os processos de encaminhamento USB e consulta AFC foram encerrados. O aparelho ficou em modo normal `05ac:12a7`, sem processo de instalação ativo no Mac.

## Índice

| Horário UTC | Etapa |
|---|---|
| Antes de 18:03 | [Decisão de usar a rota persistente e compilação do instalador](#preparacao). |
| 18:06–18:16 | [Dry-run e reconstrução da suíte 12H1006](#dry-run). |
| 18:17 | [Preparação do kloader de wake direto](#kloader). |
| 18:17:57 | [Instalação real etasonATV](#instalacao). |
| 18:25–18:33 | [Boot normal e diagnóstico do acesso root](#acesso). |
| 18:37 | [Pausa e procedimento de retomada](#pausa). |

<a id="preparacao"></a>

## 1. Preparação da rota persistente

O proprietário autorizou explicitamente instalar o jailbreak untethered e os componentes necessários na NAND, sem restauração. A autorização foi dada depois que os handoffs voláteis da fase 4 não confirmaram execução da iBSS. O método escolhido é o [relato do codetiger](https://github.com/codetiger/blog/blob/abd7fe5cd9a27fcbdaa8dc1f074dd7cddd53c415/src/content/posts/booting-mainline-linux-on-a-13-year-old-apple-tv-3.mdx): `etasonATV`, `tfp0`, `kloader` e retorno da suspensão.

O fork `regulad/Blackb0x--` foi fixado em `444f20dda5287d2f41cc53c0a24d43e8c4f95e8a`. O alvo `jailbreak` produziu Mach-O arm64 com as dependências esperadas: CoreFoundation, IOKit, Security, SystemConfiguration, libSystem e libc++. A primeira compilação falhou porque `GIT_CONFIG_VALUE_0` estava ausente no ambiente; a repetição removeu `GIT_CONFIG_COUNT`, `GIT_CONFIG_KEY_0` e `GIT_CONFIG_VALUE_0` e terminou com sucesso.

| Item | SHA-256 |
|---|---|
| `blackb0x` | `4571dc6ef5687af2dfe56b6e85a1959b9297bdc5927c959f59228f919ed22037` |
| `blackb0x-pwn` | `13a4338ab4e571d8f351aa1c5764d28486f684b8e7a4c8a87cc99a138a8d39c7` |

<a id="dry-run"></a>

## 2. Dry-run da suíte 12H1006

O `--dry-run` identificou a unidade em DFU e reconstruiu a suíte da CI `49118733110`, sem exploit ou upload. O [log sanitizado](../fase5/registros/dry-run-blackb0x-20261231T181624Z.log) lista:

- iBSS e duas iBECs;
- KernelCache e DeviceTree;
- RestoreLogo e RestoreRamDisk de 42 MB.

A suíte terminou como completa para `AppleTV3,2 12H1006`, com boot-args de instalação `rd=md0` e sequência iBSS → iBEC → RestoreLogo → Ramdisk → DeviceTree → KernelCache. O próprio log conclui: `Done — nothing was written to the device`.

| Componente | SHA-256 |
|---|---|
| iBSS | `dfa202b33c193500f9c754ab13211397022af49c93f1450d00743473d0b497ee` |
| iBEC | `6e63e4f876c7ffb8812506f7783042b354d55daf497bac76b7c22ec7958f09d3` |
| Ramdisk | `d6d173d4b02a9a0f6b8435b514cf76f9e4a9f7ff9c87a15343e799cc102d1bd4` |

<a id="kloader"></a>

## 3. Variante de wake direto

O `ios-kexec-utils` foi fixado em `14e7edbe282eab095b3c4556311f36195ec19b14`. O `kloader` original já era um binário universal ARMv7/ARM64. Em vez de compilar outro, `fase5/scripts/preparar-kloader.py` verificou o hash original e alterou somente a instrução em `0xab8a`:

```text
MOVT R0, #0x9f00 → MOVT R0, #0x9f60
```

A variante recebeu os direitos `tfp0` com identificador `kloader`, e a desmontagem confirmou `MOVT R0, #0x9f60`. O [registro de preparação](../fase4/registros/preparar-kloader-wake-20261231T181706.724649Z.log) preserva o resultado.

| Item | Valor |
|---|---|
| SHA-256 final | `6c9cb477d2f580e42690b5d49753a2be192797545263407bb69ddabacaf2beec` |
| Bundle | `fase2/saida/j33i/boot-bundle-s5l8947x-j33iap.bin` |
| Tamanho | 4.630.176 bytes (`0x46a6a0`) |
| Faixa planejada | `0x9f600000..0x9fa6a6a0` |
| Teto do XNU / limite físico | `0x9f570000` / `0xa0000000` |
| Espaço livre na reserva | `0x595960` bytes |

A escrita ainda não foi testada no aparelho. Se `vm_write` recusar a faixa, será necessária a cadeia fragmentada `pin` + `stage1` descrita no artigo, em vez de declarar o wake direto aprovado.

<a id="instalacao"></a>

## 4. Instalação real etasonATV

O [log público](../fase4/registros/instalar-etasonatv-20261231T181757.677966Z.log) registra:

1. PWND com `checkm8`;
2. envio de iBSS e retorno em Recovery;
3. envio de iBEC;
4. confirmação de RestoreLogo e `setpicture 4`;
5. aceitação da ramdisk e `devicetree`;
6. aceitação do KernelCache e `bootx`;
7. saída de Recovery após dois segundos e conclusão `The Apple TV should now reboot into the jailbroken system`.

Todos os componentes foram reconhecidos pela unidade. O instalador não usou `--tether-boot`, restore ou demote. Esse resultado comprova o envio e o handoff do kernel, mas não prova por si só que a persistência ou o `postinstall` terminou.

<a id="acesso"></a>

## 5. Boot normal e diagnóstico do acesso root

O proprietário optou por não conectar HDMI por falta de espaço físico. Depois do boot com USB desconectado e espera de aproximadamente três minutos, a unidade apareceu em `05ac:12a7`. O `idevicepair validate` concluiu o pareamento. O `afcclient` listou a mídia padrão, incluindo `/Linux-A1469`.

O teste de `com.apple.afc2` retornou `AFC2_DISPONIVEL`, mas isso comprova apenas a obtenção do descritor inicial do serviço. As operações de leitura falharam repetidamente com `afc_read_directory: 30` (`AFC_E_MUX_ERROR`), tanto com a biblioteca estática do fork quanto com o `libimobiledevice` oficial do Homebrew. O `sshd` não completou o banner por `iproxy`; duas tentativas expiraram. Duas aberturas de shell interativo também não produziram banner.

O [log do sistema](../fase5/registros/idevicesyslog-20261231T183323252272Z.log) confirma o boot do tvOS e a rede, sem oferecer uma leitura do `postinstall`. Assim, a situação precisa ficar registrada como **acesso root não confirmado**, e não como falha definitiva do jailbreak nem como sucesso do `postinstall`.

<a id="pausa"></a>

## 6. Pausa e retomada

O proprietário pediu pausa e atualização do projeto às 18:37 UTC. Os quatro processos de consulta/encaminhamento foram encerrados. O próximo passo planejado é o `--tether-boot` diagnóstico do fork, que usa o sistema da NAND com `tfp0` e não repete a instalação persistente.

### Procedimento preparado

1. Desligar a Apple TV por 10 segundos e refazer o DFU.
2. Confirmar `05ac:1227`, CPID `8947`, SRTG `iBoot-1458.2` e ausência de PWND:

   ```bash
   python3 -B fase4/scripts/usb-estado.py
   ```

3. Executar o diagnóstico, com log público sanitizado:

   ```bash
   env -u GIT_CONFIG_COUNT -u GIT_CONFIG_KEY_0 -u GIT_CONFIG_VALUE_0 \
     python3 -B fase4/scripts/executar-registrado.py tether-boot-diagnostico 900 \
     .trabalho/fase4/fontes/Blackb0x-full/build/blackb0x --tether-boot
   ```

4. Após o boot normal, verificar AFC2 e SSH. Os utilitários já compilados estão em `fase5/saida/`:

   ```bash
   fase5/saida/afc2-estado
   fase5/saida/afc2-arquivo list /
   ```

5. Somente com shell root funcional, copiar o `kloader` e o bundle, definir `nvram auto-boot=true` e executar o wake. Verificar `uname`, memória, console e rede antes de qualquer outra mudança.

Se o `--tether-boot` não produzir shell, preservar os logs e revisar o estado persistente antes de repetir a instalação. Se o `kloader` recusar a faixa de memória, preparar `pin`/`stage1`. Nenhum componente Apple será removido nesta fase.

## Fontes e higiene

- `regulad/Blackb0x--` `444f20dda5287d2f41cc53c0a24d43e8c4f95e8a` e dependências fixadas.
- `axi0mX/ios-kexec-utils` `14e7edbe282eab095b3c4556311f36195ec19b14`.
- `codetiger/velliangiri` `51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d`.
- IPSWs, firmware e fontes ficam em `.trabalho/`, fora do Git.
- Logs públicos omitem ECID, NONC, SRNM e identificadores individuais; `executar-registrado.py` também redige números decimais longos entre parênteses.
