# Fase 4 · macOS, PWND e handoff da iBSS

**Estado em 31/12/2026: o Linux ainda não iniciou na unidade física.** O Mac obteve `PWND:[checkm8]` e comprovou o `memmove` das iBSS `12H1006` e `10B329a`. O reset direto produziu Recovery sem SRTG; `BLX R5` com argumentos corretos reproduziu soft-DFU. **Nos handoffs manuais desta fase, nenhuma execução de iBSS/iBEC foi confirmada.** O autor do port Linux documentou uma rota distinta com `etasonATV` persistente, `kloader` e retorno da suspensão; ela depende de autorização para instalação na NAND.

> **Distinção necessária em 01/01/2027:** a cadeia completa do instalador Blackb0x avançou posteriormente por iBSS/iBEC e chegou ao `bootx` do XNU. A falha acima é limitada aos loaders manuais. A [nova estratégia](../docs/ESTRATEGIA-SUBSTITUICAO.md) reutiliza `dfu_boot()` e a iBEC autogo para tentar o Linux direto, sem `kloader`.
>
> **Pausa atual em 02/01/2027:** a unidade está em modo normal, mas a descoberta da base do XNU falha após a escrita do stage1 de 8 KiB. Não repetir esses artefatos. O estado físico e a próxima hipótese de uma página estão em [fase5/README.md](../fase5/README.md) e [docs/DIARIO-6.md](../docs/DIARIO-6.md). As instruções abaixo preservam a rota direta da fase 4 e exigem nova evidência antes de outro handoff.

## Marcos comprovados

- `blackb0x-pwn` com IOKit funcionou neste Mac Apple Silicon; `gaster` não produziu PWND.
- A sonda de 14 bytes retornou `0xb372c67b`, comprovando execução própria em SRAM: [`probe-20261231T154756`](../fase3/registros/probe-20261231T154756.log).
- A iBSS local é byte a byte idêntica à da CI do Blackb0x: SHA-256 `dfa202b33c193500f9c754ab13211397022af49c93f1450d00743473d0b497ee`.
- Os **73.728 bytes da iBSS** e os **140 bytes do trampoline** foram relidos corretamente na unidade: [`ibss-compact`](registros/ibss-compact-20261231T161949.895102Z.log).
- O salto original não executou a iBSS: a unidade voltou em DFU sem PWND/SRTG. O modo `ibss-memcheck` comparou a cópia dentro da própria unidade e retornou zero sem solicitar salto; `ibss-direct` repete a cópia antes do reset vector ARM, mas ainda não produziu nova identidade USB.

Não houve restore, demote, instalação persistente, montagem de partições ou escrita intencional na NAND. O sistema Apple continua instalado.

## Estrutura

- [`docs/DIARIO-4.md`](../docs/DIARIO-4.md): cronologia completa, inclusive erros de método, falhas de scripts e sanitização.
- [`registros/`](registros/): logs e JSON dos builds, pesquisas, fontes e tentativas no Mac.
- [`scripts/`](scripts/): utilitários de log, IMG3 e CLI de iBSS.
- [`saida/`](saida/): ferramentas macOS arm64 usadas nesta etapa.
- [`testes/verificar.py`](testes/verificar.py): conferência offline do estado e das evidências.

## O que fica somente neste Mac

`.trabalho/` não é versionado. Ele contém os fontes clonados, dependências estáticas e artefatos derivados dos IPSWs do proprietário. Em particular:

| Caminho | Conteúdo |
|---|---|
| `.trabalho/fase4/firmware-ci/iBSS-AppleTV3,2_12H1006` | iBSS de referência usada no próximo teste; idêntica à preparada localmente |
| `.trabalho/fase4/firmware-ci/iBEC-AppleTV3,2_12H1006` | iBEC da CI, ainda não ensaiada |
| `.trabalho/fase4/firmware-j33i/` | iBSS/iBEC 12H847, inclusive autogo preparado, mas não validado |
| `.trabalho/fase4/firmware-10B329a/` | suíte antiga preparada; não confirmou iBSS |
| `.trabalho/fase4/prefix/bin/irecovery` | `irecovery` estático com backend IOKit |
| `.trabalho/fase4/venv/` | Python isolado com capstone, pycryptodome, requests e remotezip |

Esses artefatos não devem ser adicionados ao GitHub. Se forem perdidos, deverão ser derivados novamente dos IPSWs do proprietário; os commits, URLs, hashes e comandos estão no diário e nos registros.

## Retomada neste Mac

### 1. Conferir o projeto sem tocar na unidade

```bash
git status --short --branch
python3 -B fase4/testes/verificar.py
python3 -B testes/evidencias.py
python3 -B testes/operacoes.py
python3 -B fase2/testes/verificar.py
```

Se for necessário recompilar o loader:

```bash
bash fase3/scripts/construir-loader-macos.sh
```

### 2. Preparar a unidade

Na pausa histórica desta fase 4, a última sessão terminou em soft-DFU. Para o estado atual, usar a nota de 02/01/2027 acima e a retomada da fase 5. Se a rota direta for retomada com nova hipótese, **não há PWND ativo**: desligue a alimentação por 10 segundos, religue e repita a sequência de DFU no controle. Não selecione Restaurar.

Confira o barramento sem imprimir ECID, NONC ou serial individual:

```bash
python3 -B fase4/scripts/usb-estado.py
```

O próximo ensaio só deve começar com `05ac:1227`, CPID `8947`, SRTG `iBoot-1458.2` e ausência de PWND.

### 3. Verificar o memmove sem solicitar salto

```bash
python3 -B fase4/scripts/executar-registrado.py pwn-ibss-memcheck 180 \
  fase4/saida/blackb0x-pwn checkm8

python3 -B fase4/scripts/executar-registrado.py ibss-memcheck 180 \
  fase3/saida/macos/a1469-loader ibss-memcheck \
  '.trabalho/fase4/firmware-ci/iBSS-AppleTV3,2_12H1006'
```

O segundo comando deve produzir, nesta ordem:

1. leitura correta de todos os blocos da iBSS e do trampoline;
2. `MEMCHECK_EXEC rc=0 retorno=0x00000000`;
3. `MEMMOVE_VERIFICADO`;
4. `MEMCHECK_CONCLUIDO`, sem salto à iBSS.

A comparação dos 73.728 bytes acontece na sonda Thumb dentro da unidade. O host não relê o destino porque novos comandos DFU sobrescreveriam o início da imagem copiada.

### 4. Somente depois de um memcheck aprovado

Com o mesmo PWND e o canal MEMC funcional, execute:

```bash
python3 -B fase4/scripts/executar-registrado.py ibss-direct 180 \
  fase3/saida/macos/a1469-loader ibss-direct \
  '.trabalho/fase4/firmware-ci/iBSS-AppleTV3,2_12H1006'

python3 -B fase4/scripts/usb-estado.py --esperar-srtg iBoot-2261.30.37
```

O `ibss-direct` repete a verificação interna antes de conferir o trampoline de salto e registrar `IBSS_SALTO_SOLICITADO`. Esse último marcador **não comprova execução**. Se `MEMMOVE_VERIFICADO` não aparecer, não houve salto à iBSS. Se o aparelho voltar ao soft-DFU, a iBSS não executou. Nesses casos, preserve os logs e não envie iBEC ou bundle.

### 5. Depois de uma iBSS confirmada

A cadeia seguinte ainda não foi validada nesta unidade. Há duas possibilidades preparadas, não um resultado garantido:

- usar a iBEC `12H1006` da CI e revisar a sequência `go` com `bRequest=1`;
- usar a iBEC `12H847` com autogo preparada em `.trabalho/fase4/firmware-j33i/iBEC.autogo.dfu`.

A escolha deve ser revista com os logs da iBSS que efetivamente iniciar. Não execute a instalação do Blackb0x. O bundle Linux só deve ser enviado depois de a iBEC e a DRAM estarem comprovadamente ativas.

## Correções que não devem ser repetidas

- **Não escrever diretamente da SecureROM para `0x8fe00000`.** A DRAM externa ainda está desligada nesse estágio.
- Não usar `sizeof(code)` em ponteiro: ele gravava só 8 dos 14 bytes da sonda; o código agora usa o comprimento lido.
- Não colocar scratch em `0x34040000`, fora da SRAM, nem deixá-lo cruzar `0x3402c000`, limite da janela DFU.
- Não tratar `DONE`, retorno zero do host ou `SALTO_SOLICITADO` como execução física.
- Não usar `gaster` como próxima tentativa neste Mac; a via que obteve PWND foi `blackb0x-pwn` + IOKit.
