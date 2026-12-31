# Fase 3 · Carregador inicial para Apple TV A1469

**Executor desta etapa: Kimi K3.1 Pro.** O objetivo é obter execução inicial volátil na `AppleTV3,2` / `J33iAP` / `S5L8947X`, depois carregar o Linux r2 já compilado na fase 2. O build instalado é `12H1006`; a exploração ocorre na SecureROM `iBoot-1458.2`, que não depende desse build.

> **Estado ao migrar para macOS: nenhuma tentativa produziu `PWND:[checkm8]`, a sonda não executou e o Linux não iniciou fisicamente.** A continuação aconteceria em um **MacBook com IOKit**. O sistema Apple permanece instalado. Não foram executados restore, demote, instalação untethered ou escrita NAND.
>
> **Atualização:** a [fase 4](../fase4/README.md) obteve PWND e execução da sonda em SRAM. O handoff da iBSS e o Linux físico continuam pendentes.

## Documentos e evidências

- [Diário completo da terceira rodada](../docs/DIARIO-3.md): pesquisas, comandos, intervenções, falhas e decisão de migrar para o Mac.
- [Guia de continuação no MacBook](macos/README.md): compilação IOKit e sequência de ensaio sem restore ou Install Jailbreak.
- [Registros](registros/): logs e JSON por ação, incluindo as tentativas sem `PWND`.
- [Saída](saida/): sonda, payloads e ferramentas compiladas localmente.

## Resultado das tentativas no Linux

Foram 24 tentativas registradas de checkm8 em três implementações próprias/adaptadas e três ferramentas públicas: Python 3, C/libusb, gaster e o `pwnedDFU` específico de AppleTV3,2. Nenhuma produziu `PWND`. Os casos incluíram timeout, falta de reenumeração, ida para Recovery e retorno a DFU comum. O `pwnedDFU` chegou a executar todas as seis fases, mas terminou sem o marcador necessário. Isso não comprova incompatibilidade da placa; o Blackb0x declara suporte a ela. O próximo teste usará IOKit em vez de libusb.

## O que está preparado

- Módulos Python 3 com validação restrita de CPID/SRTG e protocolo MEMC/EXEC.
- Sonda Thumb de 14 bytes que devolve `R0 XOR 0xa1469003`.
- Carregador Python que grava e relê o bundle antes do salto.
- `gaster` no commit `7fffffff38a1bed1cdc1c5bae0df70f14395129b`.
- `pwnedDFU` estático específico para AppleTV3,2, documentado pelo Legacy iOS Kit.
- Scripts macOS para compilar o gaster e um loader IOKit sem PyUSB, Homebrew ou instalação global.

## Regras do ensaio

1. Não usar Restaurar, Install Jailbreak, demote, NOR, IPSW ou montagem de partições.
2. Não declarar Linux físico com base apenas em envio de payload ou `SALTO_SOLICITADO`.
3. Exigir `PWND:[checkm8]`, retorno correto da sonda e depois console Linux atribuível à unidade.
4. Manter logs incrementais em `fase3/registros` e devolver os novos arquivos ao projeto depois do trabalho no Mac.
5. Preservar o sistema Apple até que o boot Linux e uma nova partida a frio estejam comprovados.
