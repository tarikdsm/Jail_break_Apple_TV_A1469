# Fase 5 · etasonATV e Linux pelo retorno da suspensão

**Responsável pelos passos atuais: Kimi K3.1 Pro.** Em 31/12/2026, o proprietário autorizou explicitamente a instalação persistente do jailbreak e dos componentes necessários na NAND, sem restauração do aparelho. Esta fase segue a [rota publicada pelo codetiger](https://github.com/codetiger/blog/blob/abd7fe5cd9a27fcbdaa8dc1f074dd7cddd53c415/src/content/posts/booting-mainline-linux-on-a-13-year-old-apple-tv-3.mdx), preservando tvOS.

> **Reorientação de 01/01/2027:** a [estratégia de substituição](../docs/ESTRATEGIA-SUBSTITUICAO.md) rebaixa esta fase a contingência de diagnóstico. `kloader` exige XNU e não atende ao objetivo Linux-only. Não executar a retomada automaticamente: a linha principal é primeiro tentar o boot direto por iBSS/iBEC, sem escrita na NAND. O syslog já confirma que o `postinstall` executou e saiu com código `100`, e que o `sshd` iniciou sem completar uma sessão.

## Estado

- A fase 4 comprovou PWND e o `memmove` das iBSS `12H1006` e `10B329a`; os loaders manuais não confirmaram a iBSS.
- O instalador `blackb0x` foi compilado do commit `444f20dda5287d2f41cc53c0a24d43e8c4f95e8a`, junto com todas as dependências fixadas.
- A instalação real `etasonATV` enviou todos os componentes e chegou ao `bootx` ([log](../fase4/registros/instalar-etasonatv-20261231T181757.677966Z.log)).
- **Em 01/01/2027, o `--tether-boot` produziu shell `uid=0` e a sonda comprovou `tfp0` por leitura do XNU.** O código `100` do `postinstall` foi associado à ausência de candidato para `diskdev-cmds`.
- O endereço do wake foi revisto para `0x9f800000`, acima do topo XNU `0x9f7aa000` medido na sessão. O bundle terminaria em `0x9fc6a6a0`.
- **Pausa em 02/01/2027: nenhum wake produziu evidência de Linux.** A contingência `pin`/`stage1` passou nos testes offline e `PIN_PRONTO` foi observado. A variante HDMI não gerou sinal. Com a variante LED, o readback confirmou posteriormente o código nas três páginas, mas a chamada inicial bloqueou o hook após `KERN_INVALID_ADDRESS`. A descoberta da base do XNU passou a falhar depois da escrita, tanto no carregador quanto na sonda. A hipótese é que o flat de 8.252 bytes ultrapasse a área realmente segura da primeira página. **Não reutilizar esse stage1 em outro wake.** A próxima implementação deve caber em 4 KiB e revalidar o mapa do XNU após a carga. O [diário da sexta fase](../docs/DIARIO-6.md) registra o estado físico e todos os limites das evidências; o [diário da quinta fase](../docs/DIARIO-5.md) preserva a instalação anterior.

## Cadeia de diagnóstico

1. Iniciar o XNU da NAND com `--tether-boot` e comprovar shell root.
2. Provar `tfp0` por leitura com `tfp0-probe`.
3. Conferir hashes e endereços antes de carregar o bundle.
4. Antes de outro ensaio, implementar um stage1 de no máximo 4 KiB, manter `_start` na mesma seção `__TEXT,__text` e remover a inicialização HDMI duplicada. O bundle já se autorreloca e inicializa HDMI.
5. Depois da carga, reler todos os blocos e executar novamente a descoberta da base do XNU. Se o mapa não estiver íntegro, não instalar o hook nem pedir wake.
6. Confirmar versão do kernel, memória, console e rede na unidade física antes de qualquer mudança adicional no armazenamento.

Os wakes anteriores não comprovaram execução do Linux. Os artefatos de 8 KiB ficam suspensos. Em um futuro ensaio com o stage1 de uma página, o USB poderá permanecer conectado e a luz frontal indicará entrada, erro de reconstrução ou salto.

A rota depende de tvOS e do jailbreak para obter `tfp0`. Nenhum componente Apple será removido nesta fase.

## Wake em 0x9f800000

O [`kloader` público](https://github.com/axi0mX/ios-kexec-utils) do commit `14e7edbe282eab095b3c4556311f36195ec19b14` é alterado por `scripts/preparar-kloader.py` em uma única instrução ARMv7. A opção `--endereco` permite revisar a carga sem editar o binário manualmente.

```text
0xab8a: MOVT R0, #0x9f00 → MOVT R0, #0x9f80
```

A variante usada no primeiro ensaio tem SHA-256 `9694998e07118416eb235bb92265a046a7d7873d9c2c45c92a177df9c64df9c2`. O bundle r2 tem 4.630.176 bytes (`0x46a6a0`) e ocuparia `0x9f800000..0x9fc6a6a0`. O topo XNU medido foi `0x9f7aa000`; o limite físico é `0xa0000000`. Esses valores não comprovam que `vm_write` ou o wake tenham ocorrido.

Na rota `pin`/`stage1`, o carregador é `fase5/saida/kloader-stage1` e grava o flat em `0x9f000000`. A variante suspensa de `stage1-r2.bin` tem 8.252 bytes e SHA-256 `850c19db4d508f3c727736338789de0680f040055939ec4ecebaf566b7561c75`; o carregador com readback por blocos tem SHA-256 `2d7b209928e66577f578fdc3244e65dfc26fdacace1aaa665fbe54713594efc0`. O destino da reconstrução é `0x9f800000`; a branch de entrada é `0xea0007fe`. Os marcadores programados são piscada rápida na entrada, lenta em erro e luz fixa antes do salto, mas o stage1 nunca foi alcançado com essa variante. Esses hashes identificam o estado da pausa, não uma recomendação de uso.

## Verificações e registros

- Binários do instalador: `blackb0x` SHA-256 `4571dc6ef5687af2dfe56b6e85a1959b9297bdc5927c959f59228f919ed22037`; `blackb0x-pwn` SHA-256 `13a4338ab4e571d8f351aa1c5764d28486f684b8e7a4c8a87cc99a138a8d39c7`.
- iBSS da suíte: SHA-256 `dfa202b33c193500f9c754ab13211397022af49c93f1450d00743473d0b497ee`.
- iBEC da suíte: SHA-256 `6e63e4f876c7ffb8812506f7783042b354d55daf497bac76b7c22ec7958f09d3`.
- Ramdisk: SHA-256 `d6d173d4b02a9a0f6b8435b514cf76f9e4a9f7ff9c87a15343e799cc102d1bd4`.
- [`registros/`](registros/): dry-run sanitizado, instalação, preparação do `kloader` e evidências físicas posteriores.

Os firmwares e fontes derivados dos IPSWs permanecem em `.trabalho/`, fora do Git. Os logs públicos omitem ECID, NONC, SRNM e identificadores individuais.

## Retomada

Na pausa, a unidade está em modo normal `05ac:12a7`, com SSH root e `auto-boot=true`. `backboardd` foi reiniciado. O processo `pin` continuou ativo, mas a descoberta da base do XNU falha depois da escrita do stage1 de 8 KiB. O encaminhamento `iproxy` deve ser recriado se não estiver ativo:

```bash
iproxy 2222 22
```

1. Fazer um ciclo frio com o USB desconectado, aguardar a luz estabilizar e reconectar o USB. Isso limpa o `pin` e restaura a memória alterada.
2. Confirmar modo normal, `uid=0` e que `/tmp/tfp0-probe` encontra a base do XNU **antes de qualquer escrita**. Se falhar, não chamar o carregador.
3. Implementar a variante de uma página: sem `hdmi_boot_init()` no stage1, sem segmento separado `.text.start` e com `STAGE1_UMA_PAGINA_OK` exigindo `size <= 0x1000` no build.
4. Rodar `fase5/scripts/construir-pin-stage1.sh` e `fase5/testes/verificar.py`. Registrar novos hashes; não copiar os artefatos de 8 KiB identificados acima.
5. No carregador, além do readback por 2 KiB, repetir a descoberta da base depois da carga e exigir o mesmo endereço antes de instalar o hook.
6. Somente após essas provas, confirmar `PIN_PRONTO`, manter o USB conectado e observar a luz em um único wake.

Se for necessário partir de SecureROM DFU (`05ac:1227`, CPID `8947`, SRTG `iBoot-1458.2`, sem PWND), o boot de diagnóstico já exercitado é:

```bash
python3 -B fase4/scripts/usb-estado.py

env -u GIT_CONFIG_COUNT -u GIT_CONFIG_KEY_0 -u GIT_CONFIG_VALUE_0 \
  python3 -B fase4/scripts/executar-registrado.py tether-boot-diagnostico 900 \
  .trabalho/fase4/fontes/Blackb0x-full/build/blackb0x --tether-boot
```

Não alterar NVRAM sem registrar valor anterior e motivo, não repetir a instalação persistente e não usar `kloader-9f600000`, que ficou abaixo do topo XNU medido nesta sessão. Não há escrita de NAND ou remoção do sistema Apple autorizada pelos testes atuais.
