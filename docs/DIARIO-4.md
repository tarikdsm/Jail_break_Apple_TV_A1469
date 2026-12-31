# Apple TV A1469 · Diário da quarta rodada no Mac

**31 de dezembro de 2026 · Horários em UTC · Codex no início; Kimi K3.1 Pro a partir da continuação IOKit**

[Relatório acumulado](../00-RELATORIO.md) · [Primeiro diário](DIARIO.md) · [Segundo diário](DIARIO-2.md) · [Terceiro diário](DIARIO-3.md)

## Situação da unidade

Na leitura inicial desta rodada, o Mac reconheceu pelo hub USB 2.0 um dispositivo Apple em modo de recuperação. Uma leitura posterior, descrita na [seção 7](#dfu-iokit), identificou o aparelho em SecureROM DFU. O `blackb0x-pwn` obteve PWND repetidamente e a sonda Thumb comprovou execução própria em SRAM. A iBSS e o trampoline foram relidos integralmente, e a sonda com `R4/R5` preservados comprovou o `memmove` dos 73.728 bytes. Os handoffs com duas iBSS produziram Recovery sem SRTG ou soft-DFU. **A partida física do Linux segue pendente; a alternativa documentada com `etasonATV` exige autorização para instalação persistente.** A última identificação normal da unidade continua sendo a referência `8.4.4 / 12H1006` de 30/12.

## Índice cronológico

| Horário UTC | Etapa |
|---|---|
| 15:30:54–15:30:57 | [Pedido de continuação, objetivo e inventário do Mac](#inicio). |
| 15:31:01–15:31:25 | [Conexão pelo hub, duas falhas de leitura e identificação USB](#usb). |
| 15:31:37–15:31:41 | [Consulta à documentação da Apple](#apple). |
| 15:31:44 | [Pedido de acompanhamento em paralelo](#registro). |
| 15:32:06–15:32:26 | [Registro físico no Mac e auditoria das duas primeiras rodadas](#auditoria). |
| 15:32:36–15:36:20 | [Conferência do diário e limite das evidências](#situacao). |
| 15:36:41 | [Novo pedido, identificação em SecureROM DFU e preparação IOKit](#dfu-iokit). |
| Aproximadamente 15:36:20–15:38:46 | [Validação do pacote, compilação IOKit e tentativa checkm8 sem PWND](#preparacao-pwn-iokit). |
| 15:40:22–15:43:22 | [Novo DFU, segunda tentativa IOKit e ausência posterior de enumeração](#segunda-tentativa-iokit). |
| 15:46:03–15:47:56 | [Blackb0x-pwn, primeiro PWND e execução da sonda em SRAM](#primeiro-pwnd-sonda). |
| 15:48:15–aproximadamente 15:49:30 | [Falhas do boot direto e bloqueio do canal MEMC](#boot-direto-memc). |
| 16:00:46–aproximadamente 16:00:53 | [Novo PWND, sonda SRAM aprovada e falha da sonda DRAM](#sonda-dram). |
| Aproximadamente 16:01–16:06:21 | [Causa da falha de DRAM e preparação da nova cadeia](#nova-cadeia). |
| Aproximadamente 16:06:21–16:07:00 | [Download parcial do IPSW, decriptação e patches RSA](#dfu-parcial-patches). |
| Aproximadamente 16:07:13–16:07:29 | [Autogo da iBEC e reempacotamento, ainda sem ensaio](#autogo-reempacotamento). |
| 16:08:39–16:08:49 | [Correção do executor registrado e novo PWND para a cadeia](#pwnd-cadeia). |
| 16:08:51–16:10:05 | [Tentativa com iBSS, soft-DFU e correção da sanitização](#ibss-soft-dfu). |
| Aproximadamente 16:10:35 | [Novo blackb0x-ibss compilado, ainda sem teste](#blackb0x-ibss). |
| 16:11:42–16:12:36 | [Novo PWND e duas falhas da variante moderna de iBSS](#ibss-v2-falhas). |
| Aproximadamente 16:12:36–16:13:17 | [Suíte 10B329a preparada, com ensaio ainda pendente](#suite-10b329a). |
| 16:14:13–aproximadamente 16:14:46 | [Recusas do wrapper e nova falha de handoff com 10B329a](#ibss-10b329a-falha). |
| Aproximadamente 16:14:46–16:16:00 | [Controle com CI do Blackb0x e comparação dos trampolines](#controle-ci-trampoline). |
| Aproximadamente 16:16:58 | [Modo ibss-verified preparado, sem teste físico](#ibss-verified). |
| 16:18:00–16:18:36 | [Testes do modo verificado, correção da SRAM e 48 KiB conferidos](#ibss-sram256k). |
| 16:18:51–16:19:03 | [Mapa compacto dentro da janela DFU, ainda não testado](#ibss-janela-dfu). |
| 16:19:46–aproximadamente 16:20:20 | [Transporte integral verificado e falha de handoff](#ibss-compact-transporte). |
| Aproximadamente 16:21:15 | [Modo ibss-direct preparado, sem teste físico](#ibss-direct). |
| 16:35:35–16:42:47 | [Retomada, correção do memcheck e duas tentativas sem salto](#retomada-memcheck). |
| 16:55:07–16:58:30 | [Retorno USB do memcheck e correção da preservação R4/R5](#memcheck-abi). |
| 17:04:09–17:12:39 | [Memmove comprovado, três handoffs sem nova identidade e checkpoint Git](#memmove-handoffs). |
| 17:18:40–17:26:47 | [Cache de instruções, Recovery sem SRTG e handoff de plataforma preparado](#cache-recovery). |
| 17:36:03–17:54:55 | [Comparação de handoffs, duas iBSS e alternativa documentada com etasonATV](#handoffs-etason). |

<a id="inicio"></a>

## 1. 15:30:54–15:30:57 · Retomada no Mac

**15:30:54.** O proprietário informou a troca de computador e pediu a continuação do projeto.

> Estou no mac agora e o apple tv está conectado na porta USB (na verdade, como este mac não tem USB normal, só o C, tive que usar um HUB como ponte). Continue o projeto até concluir o objetivo.

O [objetivo definido em 30/12](DIARIO.md#substituicao) é iniciar Linux na unidade física e, depois, comprovar a partida autônoma ao ligar a alimentação. Permanece a [condição do proprietário](DIARIO.md#preservacao) de manter o sistema Apple até que o substituto funcione na própria unidade.

**15:30:57.** O diretório de trabalho estava limpo no ramo `main`, com a revisão `4268109`. O Mac executava macOS 27.3.1 (`26C91`), arquitetura `arm64`. A consulta inicial a `system_profiler SPUSBDataType -detailLevel mini` não produziu saída. Esse resultado, isoladamente, não permitia concluir que não havia conexão.

<a id="usb"></a>

## 2. 15:31:01–15:31:25 · Identificação no barramento USB

**15:31:01.** O executor consultou o [resumo](../README.md), o [relatório](../00-RELATORIO.md) e a árvore USB do macOS com `ioreg -p IOUSB -w0`. A árvore mostrava `Apple Mobile Device (Recovery Mode)` sob `4-Port USB 2.0 Hub`. A descrição confirma que houve comunicação de dados pelo hub.

O executor conferiu o histórico, as saídas da segunda rodada e os verificadores do projeto. A última [consulta da placa em modo normal](../fase2/registros/placa-20261230T213047Z.json) foi feita no servidor em 30/12 e identificou `AppleTV3,2`, `J33iAP`, versão `8.4.4`, compilação `12H1006`. Esses valores são a referência para comparação.

| Hora | Operação no Mac | Resultado observado |
|---|---|---|
| 15:31:11 | Interpretar a saída de `ioreg -p IOUSB -a -l -w0` com `plistlib.load`, em Python 3.15.3. | A biblioteca tentou reposicionar a leitura em um fluxo sem suporte a `seek`. A tentativa terminou em `io.UnsupportedOperation`. |
| 15:31:19 | Ler os bytes em memória e usar `plistlib.loads`. | A raiz do documento era um dicionário. O código esperava uma lista e chamou `get` em uma chave de texto, gerando `AttributeError`. |
| 15:31:25 | Normalizar a raiz antes de percorrer os nós e selecionar os campos de identificação. | Fornecedor e produto `05ac:1281`, chip `8947` e placa `00`, compatíveis com a revisão do projeto. |

Os dois erros ocorreram ao interpretar a saída no Mac. A identificação por chip e placa não distingue unidades individuais da mesma revisão. O [primeiro diário](DIARIO.md#reinicio) já registrava esse código USB em recuperação.

<a id="apple"></a>

## 3. 15:31:37–15:31:41 · Documentação do fabricante

O executor consultou a [ficha técnica da terceira geração](https://support.apple.com/pt-br/112429), as orientações sobre [recuperação da Apple TV](https://support.apple.com/pt-br/108807) e [restauração de fábrica](https://support.apple.com/pt-br/108897), os [requisitos do Apple Configurator](https://support.apple.com/pt-br/guide/apple-configurator-mac/cadbf9a73b/mac) e a [visão geral da segurança do sistema](https://support.apple.com/pt-br/guide/security/sec114e4db04/web). A Apple descreve a porta micro-USB como porta de serviço e suporte. A restauração apaga o conteúdo e reinstala o software da Apple. O executor descartou a restauração como teste do Linux e delimitou a pesquisa a opções de partida que preservam as verificações de assinatura.

**15:31:41.** Uma consulta complementar aos trechos sobre terceira geração e segurança retornou `undefined` ao acessar o campo solicitado. Desse retorno não se extraiu uma conclusão sobre o aparelho.

<a id="registro"></a>

## 4. 15:31:44 · Acompanhamento em paralelo

O proprietário reiterou a [orientação de documentação da primeira rodada](DIARIO.md#documentacao).

> continue deixando um agente em paralelo mantendo o histórico de tudo que está sendo feito, conforme regras do projeto.

O Codex ficou responsável pela execução e delegou este diário a um agente de registro. O agente acompanha o histórico da sessão, os relatos do executor e as evidências produzidas, sem operar a Apple TV. Horários de saídas de terminal são aproximados quando não há um registro próprio da operação. O diário distingue medições na unidade, conferências de arquivos anteriores e execuções em emulador. Foram omitidos números de série, identificadores individuais, chaves e dados de outros dispositivos.

<a id="auditoria"></a>

## 5. 15:32:06–15:32:26 · Leitura física e conferência local

**15:32:06.** O [primeiro registro USB da rodada](../fase4/registros/usb-inicial-20261231T153206Z.json) documentou uma nova consulta ao `ioreg`. A amostra contém um dispositivo em recuperação, com um hub no caminho e os valores `05ac:1281`, `CPID 8947` e `BDID 00`.

**15:32:22–15:32:26.** Os quatro programas da [auditoria inicial no Mac](../fase4/registros/auditoria-inicial-20261231T153222Z.log) retornaram código zero. As leituras de arquivos por Apple File Conduit (AFC) e os testes de inicialização examinados nesse momento são registros de 30/12.

| Comando | Resultado no Mac |
|---|---|
| `python3 -B testes/evidencias.py` | Conferiu os cinco arquivos do primeiro manifesto e a correspondência entre as imagens, os três registros AFC de 9.884.830 bytes e o ensaio no QEMU. |
| `python3 -B testes/operacoes.py` | Passaram os nove testes simulados, inclusive as recusas de outra revisão, de unidade trocada e de sobrescrita de pasta. |
| `python3 -B fase2/testes/verificar.py` | Conferiu os perfis `7.3.11-a1469-r2` e `7.3.11-a1469-lab`, os oito cenários de partida, o SSH local, as seis configurações do QTest e as evidências de reconstrução. O histórico adicional conserva doze aprovações e cinco falhas. |
| `python3 -B fase2/testes/controles.py` | A cópia íntegra passou antes e depois das oito alterações de controle. O verificador detectou cada alteração na cópia temporária. |

<a id="situacao"></a>

## 6. 15:32:36–15:36:20 · Conferência do diário e limite das evidências

**15:32:36–15:33:12.** O agente de registro criou este diário, conferiu os caminhos e as âncoras locais e incorporou o JSON da leitura USB e o log da auditoria. Os diários anteriores foram preservados.

**15:36:20.** Ao conferir o estado da execução, o agente de registro constatou que a sessão do executor principal havia sido interrompida. Os [registros da quarta rodada](../fase4/registros/) disponíveis nesse momento terminavam às 15:32:26. A última amostra física salva era a das 15:32:06. Não havia registro de restauração, gravação no aparelho, nova leitura pelo AFC nem partida do Linux no Mac ou na unidade nesta rodada.

O primeiro marco pendente continua sendo uma sessão Linux comprovada na placa física por uma via de partida compatível com as verificações do aparelho. Os requisitos de partida autônoma e preservação do sistema original permanecem os [definidos pelo proprietário](DIARIO.md#preservacao).

<a id="dfu-iokit"></a>

## 7. 15:36:41 · Retomada em SecureROM DFU e preparação IOKit

**15:36:41 · horário do registro documental.** Depois da interrupção registrada na seção anterior, o proprietário informou que estava no Mac com a Apple TV conectada ao USB por um hub e pediu a continuação das tentativas:

> Estou no mac com o apple tv conectado no USB (passando por um HUB). Continue as tentativas e cumpra o objetivo.

O executor principal relatou uma nova consulta com `ioreg -p IOUSB -l -w 0`. O agente de documentação não repetiu a consulta nem operou o aparelho; o horário acima foi obtido com `date -u` para esta consolidação e não é apresentado como o instante exato da leitura USB. A amostra relatada identificou:

| Campo | Valor observado pelo executor |
|---|---|
| Produto USB | `05ac:1227` |
| Nome USB | `Apple Mobile Device (DFU Mode)` |
| Estado | SecureROM DFU |
| CPID / BDID | `8947` / `00` |
| SRTG | `iBoot-1458.2` |
| Topologia | Dispositivo sob dois hubs USB 2.0 |

Esse resultado é posterior ao Recovery `05ac:1281` das 15:32:06 e não altera o registro inicial. As duas amostras documentam estados USB diferentes em momentos diferentes; este registro não atribui uma causa à transição. ECID e números de série individuais foram omitidos. O [registro sanitizado da nova amostra](../fase4/registros/estado-dfu-registrado-20261231T153641Z.json) preserva a origem do relato e seus limites.

**Preparação anunciada, ainda não concluída.** O executor principal vai compilar as ferramentas IOKit preparadas na fase 3 e tentar o checkm8 sem restore, demote ou escrita NAND. Nesta cópia do projeto, `.trabalho/fase3/fontes` não existe. Antes da compilação, será necessário restaurar os fontes fixados a partir dos arquivos públicos e conferi-los pelos commits e hashes registrados no [terceiro diário](DIARIO-3.md); a compilação IOKit e a nova tentativa não são apresentadas como realizadas neste registro.

Até este ponto, **não ocorreu PWND, execução da sonda ou inicialização de Linux na unidade física**. A enumeração em SecureROM DFU identifica o estado da SecureROM e permite preparar a tentativa, mas não comprova exploração ou execução de código próprio. O objetivo e os limites de preservação do sistema Apple permanecem inalterados.

<a id="preparacao-pwn-iokit"></a>

## 8. Aproximadamente 15:36:20–15:38:46 · Preparação macOS e primeira tentativa IOKit

**Os horários desta seção são aproximados.** Os marcos de 15:36:20 e 15:36:27 vêm dos nomes dos logs, e os da tentativa vêm dos metadados temporais do JSON do carregador. Parte da preparação se sobrepôs à consolidação documental da seção 7. O agente de registro conferiu os arquivos citados, sem repetir os comandos nem acessar o USB.

### Falha inicial dos testes offline

Antes das validações concluídas, `python3 -B fase3/testes/unitarios.py` terminou durante a importação com `ModuleNotFoundError: No module named 'usb'`. A suíte não chegou a executar seus casos de teste. Esse resultado não deve ser contado como teste aprovado nem como a falha de uma das seis verificações offline descritas na fase 3.

### Manifesto, restauração dos fontes e compilação

1. **Aproximadamente 15:36:20.** O ZIP `fase3/saida/AppleTV-A1469-fase3-macos.zip` foi extraído em área temporária. O comando `shasum -a 256 -c MANIFESTO.sha256` aprovou todo o manifesto. O [registro da conferência](../fase4/registros/manifesto-fase3-macos-20261231T153620Z.log) contém 215 entradas, todas com `OK`. A extração restabeleceu as árvores `checkm8_bootkit` e `gaster` em `.trabalho/fase3/fontes`, suprindo a ausência anotada na seção anterior.
2. **Aproximadamente 15:36:27.** `bash fase3/scripts/preparar-macos.sh` compilou com sucesso `gaster` e `a1469-loader` como executáveis Mach-O arm64. Em seguida, `verificar-macos.sh` aprovou os hashes da sonda e do bundle. O [log de preparação](../fase3/registros/macos-preparacao-20261231T153627Z.log) termina com `MACOS_PRONTO` e declara que nenhum dispositivo foi aberto. Houve **14 avisos upstream** sob `-Weverything`: 13 em `gaster.c` e um em `lzfse.c`, todos sobre casts implícitos de `void *` não permitidos em C++. Não houve erro de compilação nesse log.
3. **Antes da tentativa.** `sudo -n true` informou que uma senha era necessária. A tentativa seguinte foi feita com o usuário atual, sem elevação não interativa de privilégios.

### Tentativa `pwn-gaster` com limite de 120 segundos

**Por volta de 15:36:46 UTC**, o executor chamou:

```bash
python3 -B fase3/scripts/carregador.py pwn-gaster --duracao 120
```

O [log da tentativa](../fase3/registros/pwn-gaster-20261231T153646.log) e seu [JSON](../fase3/registros/pwn-gaster-20261231T153646.json) documentam início aproximado às 15:36:46 e fim às 15:38:46. A sequência observada foi:

| Sequência | Etapas e retorno |
|---|---|
| Primeira passagem | `RESET`, `SETUP`, `SPRAY` e `PATCH`, cada etapa com `ret: true`. |
| Segunda passagem | Novo `RESET` e `SETUP`, ambos com `ret: true`. |
| Interrupção pelo limite | Durante o segundo `SPRAY`, o processo excedeu 120 segundos e terminou com `RuntimeError: gaster excedeu 120 segundos`. |

Os retornos `ret: true` pertencem às etapas individuais e **não comprovam PWND**. Não apareceu a mensagem `Now you can boot untrusted images`, nem outro marcador de exploração concluída. O JSON classifica o resultado como `falha` e conserva o SHA-256 do log.

Não houve restore, demote ou escrita NAND. A sonda não foi executada e o Linux não iniciou na unidade física. A compilação dos programas para o Mac e o avanço pelas primeiras etapas USB não substituem esses marcos, que continuam pendentes.

<a id="segunda-tentativa-iokit"></a>

## 9. 15:40:22–15:43:22 · Novo DFU e segunda tentativa IOKit

Depois da primeira tentativa, que deixou a unidade em **Recovery**, o proprietário refez fisicamente o procedimento de DFU. Antes da segunda chamada, o executor confirmou novamente `05ac:1227`, `CPID 8947`, `BDID 00` e `SRTG iBoot-1458.2`. Essa identificação comprovava SecureROM DFU, não PWND.

A segunda tentativa começou em **2026-12-31T15:40:22.391965Z**, conforme o JSON do carregador:

```bash
python3 -B fase3/scripts/carregador.py pwn-gaster --duracao 180
```

O [log](../fase3/registros/pwn-gaster-20261231T154022.log) registra `usb_timeout: 5` (`USB_TIMEOUT=5` ms) e `usb_abort_timeout_min: 0` (`abort_min=0`). `RESET` e `SETUP` retornaram `true`. Depois disso, o gaster ficou aguardando um novo handle USB e não chegou à etapa `SPRAY`. O limite foi excedido em **2026-12-31T15:43:22.412174Z**, cerca de 180 segundos após o início, terminando com `RuntimeError: gaster excedeu 180 segundos`. O [JSON](../fase3/registros/pwn-gaster-20261231T154022.json) classifica o resultado como `falha` e conserva o SHA-256 do log.

Uma consulta `ioreg` sanitizada posterior **não encontrou nenhum dispositivo Apple no barramento**. Portanto, a unidade não estava enumerada nem em DFU nem em Recovery naquele momento. Esse desaparecimento é diferente do resultado da primeira tentativa, após a qual ela estava em Recovery:

| Momento | Estado USB relatado |
|---|---|
| Depois da primeira tentativa, com limite de 120 s | Unidade em Recovery; o proprietário precisou refazer o DFU fisicamente. |
| Depois da segunda tentativa, com limite de 180 s | Nenhum dispositivo Apple encontrado pelo `ioreg`; nem DFU nem Recovery enumerados. |

A ausência na consulta descreve a enumeração USB observada, sem determinar por si só a causa ou o estado interno da unidade. Não apareceu `Now you can boot untrusted images` e não houve PWND. O proprietário será orientado a repetir o ciclo de energia e o procedimento de DFU antes de outra tentativa; essa nova intervenção ainda não é registrada como realizada.

Não houve execução da sonda, boot Linux, restore, demote ou escrita NAND.

<a id="primeiro-pwnd-sonda"></a>

## 10. 15:46:03–15:47:56 · Primeiro PWND e execução da sonda em SRAM

Os horários das compilações abaixo vêm dos nomes dos respectivos logs. Os horários das operações na unidade vêm dos JSONs do carregador. A pesquisa e a obtenção das dependências ocorreram depois da segunda tentativa com gaster e antes do primeiro build preservado nesta sequência.

### Escolha da rota Blackb0x-pwn

Para não repetir a mesma tentativa com gaster, o executor pesquisou [regulad/Blackb0x-- no commit `444f20dda5287d2f41cc53c0a24d43e8c4f95e8a`](https://github.com/regulad/Blackb0x--/tree/444f20dda5287d2f41cc53c0a24d43e8c4f95e8a), especialmente seu [`docs/HISTORY.md`](https://github.com/regulad/Blackb0x--/blob/444f20dda5287d2f41cc53c0a24d43e8c4f95e8a/docs/HISTORY.md). O histórico do projeto registra resultados diretamente relevantes para esta bancada:

- gaster é tratado como caminho quebrado no macOS para uma AppleTV3,2 real, mesmo após as tentativas de correção da seleção IOKit;
- `blackb0x-pwn`, compilado contra o backend IOKit nativo da libirecovery, foi confirmado em uma AppleTV3,2 real;
- em Apple Silicon, um hub USB simples, não Thunderbolt, entre o Mac e a Apple TV tornou o `blackb0x-pwn` confiável na bancada do autor. O documento apresenta isso como orientação prática, sem afirmar que a causa do comportamento USB esteja compreendida.

Esses resultados externos justificaram mudar a ferramenta, mas ainda não comprovavam sucesso nesta unidade. **Somente o componente `Pwn` foi usado.** O instalador persistente do Blackb0x e sua opção de instalação de jailbreak não foram executados.

### Dependências e builds locais

O executor instalou via Homebrew `cmake`, `autoconf`, `automake` e `libtool`. Tarballs codeload de libplist, libimobiledevice-glue e libirecovery foram baixados e tiveram seus hashes registrados. O `configure` de libplist falhou porque o tarball não continha `.tarball-version` nem, consequentemente, um `PACKAGE_VERSION` utilizável. Em vez de modificar o código ou inventar a versão, o executor clonou os mesmos commits, permitindo que os metadados Git fornecessem a versão:

| Componente | Commit clonado | Versão confirmada no build | Evidência |
|---|---|---|---|
| libplist | `32428abacb909988e8e960a8845a6430b17b6a60` | `2.7.0-66-g32428ab` | [Log](../fase4/registros/build-libplist-20261231T154603Z.log) |
| libimobiledevice-glue | `da770a7687f35fbb981db4d7b47b1b032cd5c2c7` | `1.3.2-5-gda770a7` | [Log](../fase4/registros/build-libimobiledevice-glue-20261231T154621Z.log) |
| libirecovery | `32df66446d8a7449a3a69074c3560babf393bb50` | `0.1.1-333-g32df664` | [Log](../fase4/registros/build-libirecovery-20261231T154633Z.log) |

Os três componentes foram compilados e instalados no prefixo privado `.trabalho/fase4/prefix`. O `configure` da libirecovery confirmou explicitamente `USB backend: IOKit`.

Em seguida, `blackb0x-pwn` foi compilado como **Mach-O 64-bit arm64**. Seu SHA-256 é `bbd96fd362d274d956bb566daf3383e1a4f160ab3a59781dfda9953d6fa5fd21`, preservado no [registro do build](../fase4/registros/build-blackb0x-pwn-20261231T154648Z.log). Os hashes dos cinco arquivos-fonte usados no componente também foram preservados em [manifesto próprio](../fase4/registros/fontes-blackb0x-pwn-20261231T154648Z.sha256).

### Primeiro PWND do projeto

A tentativa começou em **2026-12-31T15:47:05.322707Z** e terminou em **15:47:08.350314Z**, com o ambiente padrão e nenhuma variável `DEBUG_*` definida. O [log sanitizado](../fase4/registros/pwn-blackb0x-20261231T154705.322707Z.log) e o [JSON](../fase4/registros/pwn-blackb0x-20261231T154705.322707Z.json) registram:

| Etapa | Resultado observado |
|---|---|
| Configuração | CPID `8947`, seguido de `Exploiting with checkm8`. |
| Preparação do overwrite | `device consumed 0 of 2048 bytes`; a própria saída esclarece que esse valor, isoladamente, não era a condição de sucesso. |
| Overwrite | `ret -10`, `host moved 0`, com a transferência recusada pelo dispositivo (`stalled`). |
| Payload | `Uploading payload` e `Executing payload`. |
| Identidade final | A string serial sanitizada continha `CPID:8947`, `SRTG:[iBoot-1458.2]` e **`PWND:[checkm8]`**. O ECID foi ocultado e não é reproduzido aqui. |
| Conclusão | `Checkm8 successful`, `returncode 0`, `pwnd_checkm8: true` e resultado `aprovado`. |

**Este foi o primeiro PWND comprovado do projeto.** A evidência decisiva é a identidade pós-payload com `PWND:[checkm8]`, acompanhada pela conclusão bem-sucedida, não os retornos intermediários do overwrite.

### Diagnóstico das três sondas

1. **15:47:11.784405Z — primeira sonda.** O [log](../fase3/registros/probe-20261231T154711.log) informou genericamente `Falha de escrita/releitura da sonda`, terminando com `RuntimeError: a1469-loader retornou 1`. O [JSON](../fase3/registros/probe-20261231T154711.json) classificou a operação como falha. O PWND permaneceu válido; essa falha não desfez o marco anterior.
2. **15:47:42.776929Z — segunda sonda, após instrumentação.** O executor separou em `a1469-loader.c` as mensagens de escrita, releitura e comparação. O [segundo log](../fase3/registros/probe-20261231T154742.log) mostrou `MEMC escrita: trigger_command retornou 1` e a gravação em `0x34010000`, mas a releitura divergiu: `49f20301caf24611000000000000`. Somente os oito primeiros bytes estavam corretos; os seis restantes vieram zerados. O [JSON](../fase3/registros/probe-20261231T154742.json) preservou a falha.
3. **Diagnóstico e correção do loader.** A chamada `write_block(..., code, sizeof(code))` usava o tamanho do ponteiro `code`, oito bytes no processo arm64 do Mac, e não os 14 bytes do arquivo da sonda. O executor substituiu esse argumento por `(uint32_t)length`, correspondente ao tamanho do arquivo. A sonda não foi alterada.
4. **15:47:56.542479Z — terceira sonda.** O [log](../fase3/registros/probe-20261231T154756.log) confirmou a escrita e a releitura correta dos 14 bytes. Em seguida registrou `EXEC retorno=0xb372c67b esperado=0xb372c67b` e **`SONDA_APROVADA`**. O [JSON](../fase3/registros/probe-20261231T154756.json) terminou em **15:47:56.728348Z**, com resultado `aprovado`, implementação `IOKit/a1469-loader` e identidade contendo `PWND:[checkm8]`.

**A terceira sonda comprova execução de código próprio em SRAM na unidade física.** O valor retornado pela sonda correspondeu exatamente ao esperado após a releitura e comparação dos 14 bytes. Esse marco é distinto do PWND e também distinto de iniciar um kernel Linux.

Não houve escrita NAND, restore, demote ou instalação de jailbreak persistente. **Linux ainda não iniciou na unidade física.** O próximo passo planejado é carregar o bundle em RAM com verificação dos blocos; esse carregamento, sua verificação e qualquer salto para o bundle ainda não foram realizados.

<a id="boot-direto-memc"></a>

## 11. 15:48:15–aproximadamente 15:49:30 · Boot direto e bloqueio do canal MEMC

Os horários iniciais desta seção vêm dos JSONs do carregador. O horário da alteração para blocos de 16 KiB é aproximado e vem do nome do log de build.

1. **15:48:15.076285Z — primeiro boot, com `CHUNK 128KiB`.** O [log](../fase3/registros/boot-20261231T154815.log) identifica o bundle de 4.630.176 bytes e SHA-256 `027ef53e6c4f18bfd6b955b0b1579e5718eec70be5936fe949c962017f3d922a`. Já no primeiro bloco, `MEMC escrita: trigger_command retornou -11`, seguido de `Falha de escrita em 0x0`. O [JSON](../fase3/registros/boot-20261231T154815.json) terminou em 15:48:16.578390Z com falha. **O salto para o bundle não foi solicitado.**
2. **Ajuste do loader e segundo boot.** O executor modificou o loader para aceitar timeout na resposta de escrita somente quando a releitura obrigatória pudesse decidir se o bloco tinha sido gravado. Em **15:48:33.309067Z**, o [segundo boot](../fase3/registros/boot-20261231T154833.log) falhou antes dessa verificação: `DFU_DNLOAD ret = -11`, `failed to prepare command sending` e `MEMC escrita: send_command retornou -1`. O [JSON](../fase3/registros/boot-20261231T154833.json) conserva a falha. Novamente não houve salto.
3. **15:48:48.972695Z — sonda de controle.** Uma [nova sonda SRAM](../fase3/registros/probe-20261231T154848.log), que antes funcionava, também falhou no preparo `DFU_DNLOAD` com `-11`. O [JSON](../fase3/registros/probe-20261231T154848.json) terminou em 15:49:00.215212Z. A repetição da mesma falha fora do caminho de boot indicou que o canal MEMC estava bloqueado, não apenas que o bundle era grande demais para a transferência.
4. **Aproximadamente 15:49:30 — nova estratégia de transporte.** O loader foi corrigido para `CHUNK 16KiB`, com releitura imediata de cada bloco, e ganhou o modo `dram-probe`. Os logs de build [da verificação](../fase4/registros/build-loader-verificacao-dram-20261231T154833Z.log) e [dos blocos de 16 KiB](../fase4/registros/build-loader-blocos-16k-20261231T154930Z.log) não contêm saída textual; a existência do novo modo foi exercitada somente pela sonda DRAM descrita na seção seguinte.

Nenhuma dessas operações executou o bundle ou iniciou Linux. Não houve escrita NAND, restore ou demote.

<a id="sonda-dram"></a>

## 12. 16:00:46–aproximadamente 16:00:53 · Novo PWND, SRAM aprovada e falha da DRAM

O proprietário refez fisicamente o DFU. Em **16:00:46.796738Z**, uma nova execução do `blackb0x-pwn` terminou às **16:00:49.830895Z** com `PWND:[checkm8]`, `Checkm8 successful` e `returncode 0`. O [log sanitizado](../fase4/registros/pwn-blackb0x-20261231T160046.796738Z.log) e o [JSON](../fase4/registros/pwn-blackb0x-20261231T160046.796738Z.json) confirmam o segundo PWND documentado nesta fase; o ECID permanece oculto.

Em **16:00:53.295617Z**, a [sonda SRAM](../fase3/registros/probe-20261231T160053.log) voltou a ser escrita e relida corretamente em `0x34010000`. O `EXEC` retornou `0xb372c67b`, exatamente o valor esperado, e terminou com `SONDA_APROVADA`. O [JSON](../fase3/registros/probe-20261231T160053.json) confirma que a execução própria em SRAM continuava reproduzível depois do novo DFU/PWND.

A [sonda DRAM](../fase4/registros/dram-probe-20261231T160053Z.log), com horário aproximado derivado do nome do arquivo, usou somente os mesmos 14 bytes, desta vez no endereço `0x8fe00000`:

1. A resposta de escrita excedeu o tempo; conforme o novo comportamento do loader, a releitura seria obrigatória para decidir o resultado.
2. O loader avançou para a releitura, mas `DFU_DNLOAD` retornou `-11` e o preparo do comando falhou.
3. A operação terminou com `Falha de releitura da sonda em 0x8fe00000`. Assim, **não houve comprovação de que os 14 bytes foram gravados ou de que poderiam ser executados na DRAM**.
4. O canal MEMC voltou a ficar bloqueado. Não houve `EXEC`, salto para o bundle ou inicialização de Linux.

<a id="nova-cadeia"></a>

## 13. Aproximadamente 16:01–16:06:21 · Causa da falha de DRAM e nova cadeia

A pesquisa seguinte corrigiu a premissa da tentativa anterior. O [texto-fonte do artigo do mantenedor codetiger](https://github.com/codetiger/blog/blob/abd7fe5cd9a27fcbdaa8dc1f074dd7cddd53c415/src/content/posts/booting-mainline-linux-on-a-13-year-old-apple-tv-3.mdx) explica que a SecureROM opera em SRAM e que a RAM externa de 512 MB **ainda não está inicializada nesse estágio**. O [comentário do mantenedor no Velliangiri](https://github.com/codetiger/velliangiri/issues/1#issuecomment-7075212975) acrescenta que:

- o Velliangiri não inicializa DRAM nem fala DFU; a própria bootchain do aparelho precisa ativar a DRAM;
- antes de entrar no bundle, a DRAM precisa estar disponível;
- a execução deve começar no byte 0 do `boot-bundle-s5l8947x-j33iap.bin`, em modo ARM;
- a carga deve ficar em `0x81000000` ou acima, para que a cópia feita pelo entry stub não sobrescreva o próprio stub.

Portanto, tentar escrever diretamente da SecureROM em `0x8fe00000` era **prematuro**. O timeout e o bloqueio MEMC não são evidência de DRAM fisicamente defeituosa, porque o pré-requisito de inicialização dessa memória ainda não tinha sido satisfeito.

### Cadeia escolhida

A nova sequência planejada é:

```text
blackb0x-pwn
  → checkm8_bootkit executando iBSS raw em SRAM
  → iBEC J33i com autogo em RAM
  → bundle Linux
```

A referência é o [Project Cascadia no commit `d48217cf9e77fd46feee04465b2a45e7964a61a6`](https://github.com/evnchn-agentic/Project-Cascadia/tree/d48217cf9e77fd46feee04465b2a45e7964a61a6), em especial [`scripts/build-firmware-j33i.sh`](https://github.com/evnchn-agentic/Project-Cascadia/blob/d48217cf9e77fd46feee04465b2a45e7964a61a6/scripts/build-firmware-j33i.sh) e [`scripts/patch-ibec-autogo.py`](https://github.com/evnchn-agentic/Project-Cascadia/blob/d48217cf9e77fd46feee04465b2a45e7964a61a6/scripts/patch-ibec-autogo.py). O plano usa **somente RAM**, sem restore, demote, montagem de partições ou escrita NAND.

### Ferramentas preparadas

- `checkm8_bootkit` e iBoot32Patcher foram compilados para arm64. O [log do bootkit](../fase4/registros/build-checkm8-bootkit-20261231T160621Z.log) registra a compilação para Mac.
- O iBoot32Patcher veio do commit `111ab8e193d6661b80565ba1978dfc8e151c134a`. Seu [build](../fase4/registros/build-iboot32patcher-20261231T160621Z.log) terminou com **17 avisos upstream**, sem erro registrado.
- Foram instalados `arm-none-eabi-binutils` e, em um venv, os pacotes Python `pycryptodome`, `capstone` e `remotezip`.

Essas compilações prepararam o lado do Mac. Elas não demonstram execução de iBSS, iBEC ou Linux na Apple TV.

<a id="dfu-parcial-patches"></a>

## 14. Aproximadamente 16:06:21–16:07:00 · IPSW parcial, decriptação e patches RSA

Os horários desta seção são aproximados quando derivam somente dos nomes dos logs.

### Obtenção seletiva dos componentes DFU

A fonte oficial escolhida foi o IPSW **AppleTV3,2 8.4.2 `12H847`**. A URL Apple, o tamanho integral de **921.649.498 bytes** e o SHA-256 de catálogo `ec6eb07c153f6ae0a3cff2d07a5f51581be20e82b66f3ccc165542160d471066` estão no [registro do download parcial](../fase4/registros/ipsw-12H847-dfu-parcial.json). O hash de catálogo identifica o IPSW publicado, mas **não é apresentado como hash medido de um download integral**, que não ocorreu.

O `remotezip` falhou porque o servidor respondeu **HTTP 501** à solicitação de suffix range. Uma implementação própria usou intervalos HTTP explícitos para obter o diretório ZIP e somente duas entradas DFU:

| Componente | Bytes | SHA-256 | ZIP |
|---|---:|---|---|
| `Firmware/dfu/iBSS.j33i.RELEASE.dfu` | 74.124 | `29efeb32d875f918865e14d3a3d9cdee2cdbd1a5179f660da47b7ec8ed33301a` | CRC `e12632ca`, aprovado |
| `Firmware/dfu/iBEC.j33i.RELEASE.dfu` | 270.732 | `5a77fcb7bb1c0c44d538f2d2e5122aeba8c43647b1133f6cfbe9f58f2beba1af` | CRC `8a29a2f7`, aprovado |

O IPSW inteiro não foi baixado. Nenhuma imagem foi enviada por restore e a escolha do `12H847` para estes componentes não representa um demote da instalação existente.

### Decriptação e correção da opção do patcher

Com as chaves públicas presentes no script do Cascadia, a decriptação produziu iBSS e iBEC raw **iBoot-2261**, com 73.728 e 270.336 bytes respectivamente. O [primeiro log de preparação](../fase4/registros/preparar-bootchain-j33i-20261231T160649Z.log) também preserva a falha `main: Nothing to patch!`: a chamada usou `--rsa`, enquanto o binário compilado aceitava `-r`.

A repetição com `-r` aplicou os patches RSA. Na iBEC também foram aplicados os boot args `cs_enforcement_disable=1 debug=0x14`. O [log da repetição](../fase4/registros/patch-bootchain-j33i-20261231T160700Z.log) registra as alterações e os hashes:

| Artefato patched | SHA-256 |
|---|---|
| `iBSS.patched` | `dfa202b33c193500f9c754ab13211397022af49c93f1450d00743473d0b497ee` |
| `iBEC.patched` | `e55ebbc8b27faef5d06e3e8abb8a3c3f9bf2b176c815a9b104ecda109866d370` |

Esses resultados são transformações locais de arquivos. Nenhum dos componentes foi executado no aparelho.

<a id="autogo-reempacotamento"></a>

## 15. Aproximadamente 16:07:13–16:07:29 · Autogo da iBEC e reempacotamento

O assembler local foi adaptado para `arm-none-eabi`. A [primeira tentativa de autogo](../fase4/registros/patch-ibec-autogo-j33i-20261231T160713Z.log) falhou porque `arm-none-eabi-objcopy` não aceitou `/dev/stdout` como destino. A implementação foi corrigida para escrever em arquivo temporário.

A [repetição](../fase4/registros/patch-ibec-autogo-j33i-20261231T160721Z.log) concluiu o patch:

- hook em `0x213a8`, direcionado ao trampoline em `0x4090e`;
- trampoline de **42 bytes**;
- instruções disassembladas e validadas com Capstone;
- fluxo final `blx payload` e, no retorno, continuação USB por call-return;
- `iBEC.autogo` com SHA-256 `34761861a55b0f22e62a8f054f381cde72aa77115dd5df37adb6aec871278b5d`.

O novo script [`fase4/scripts/img3-reencrypt.py`](../fase4/scripts/img3-reencrypt.py) reempacotou a iBEC preservando KBAG e padding e validou a decriptação do resultado. O [registro final](../fase4/registros/reempacotar-ibec-autogo-20261231T160729Z.log) documenta `iBEC.autogo.dfu` com **270.732 bytes**, mesmo tamanho do componente obtido do IPSW, e SHA-256 `8c51de5cf1d5bd072815d286102edcab4047aaff1720c8b9d100d9cb06d65a38`.

Os artefatos preparados estão em `.trabalho/fase4/firmware-j33i`. **Nenhum ensaio dessa nova cadeia ocorreu ainda.** Como o canal MEMC atual está bloqueado, o proprietário precisa refazer o DFU antes do primeiro ensaio. Não se declara que iBSS, iBEC, o bundle ou o Linux tenham sido executados na unidade física. Não houve escrita NAND, restore, demote ou instalação persistente.

<a id="pwnd-cadeia"></a>

## 16. 16:08:39–16:08:49 · Executor registrado e novo PWND para a cadeia

Foi criado o utilitário [`fase4/scripts/executar-registrado.py`](../fase4/scripts/executar-registrado.py) para separar logs privados das cópias públicas sanitizadas.

1. **16:08:39.914925Z — chamada sem o argumento do exploit.** Um bug no slicing `sys.argv[1:4]` fez a primeira execução chamar `fase4/saida/blackb0x-pwn` sem `checkm8`. O programa imprimiu apenas sua mensagem `Usage` e terminou com `returncode 1`. O [log](../fase4/registros/pwn-blackb0x-cadeia-20261231T160839.914925Z.log) e o [JSON](../fase4/registros/pwn-blackb0x-cadeia-20261231T160839.914925Z.json) confirmam a chamada incompleta. **O exploit não foi iniciado.** A falha estava no encaminhamento dos argumentos pelo novo utilitário, não no checkm8 ou na unidade.
2. **Correção do wrapper.** O executor substituiu a seleção por `command=sys.argv[3:]`, preservando o executável e todos os argumentos destinados a ele.
3. **16:08:46.026290Z — nova chamada.** O [JSON da repetição](../fase4/registros/pwn-blackb0x-cadeia-20261231T160846.026290Z.json) registra o comando completo `fase4/saida/blackb0x-pwn checkm8`, `returncode 0` e fim em **16:08:49.058361Z**. O [log sanitizado](../fase4/registros/pwn-blackb0x-cadeia-20261231T160846.026290Z.log) contém `PWND:[checkm8]` e `Checkm8 successful`, com o identificador individual oculto.

O novo PWND preparou a tentativa de handoff seguinte; não comprovava, por si só, execução da iBSS.

<a id="ibss-soft-dfu"></a>

## 17. 16:08:51–16:10:05 · Tentativa com iBSS, soft-DFU e sanitização

### Envio pelo checkm8_bootkit e resultado posterior

Em **16:08:51.895423Z**, o executor chamou `fase4/saida/checkm8_bootkit boot .trabalho/fase4/firmware-j33i/iBSS.patched`. O [log](../fase4/registros/ibss-bootkit-20261231T160851.895423Z.log) mostrou a identidade com `PWND:[checkm8]`, seguida de `loading iBoot...` e `DONE`. O [JSON](../fase4/registros/ibss-bootkit-20261231T160851.895423Z.json) registra `returncode 0` e fim em **16:08:52.360957Z**.

**Essas mensagens e o retorno zero comprovam a conclusão do utilitário no host, não a execução da iBSS.** O polling de 30 segundos relatado pelo executor observou o desaparecimento do dispositivo e seu retorno como `05ac:1227`, mas sem PWND e sem SRTG.

A consulta posterior, iniciada em **16:10:04.963338Z**, confirmou o estado por `irecovery -q`. O [log sanitizado](../fase4/registros/consulta-pos-ibss-20261231T161004.963338Z.log) e o [JSON](../fase4/registros/consulta-pos-ibss-20261231T161004.963338Z.json) fornecem:

| Campo | Resultado |
|---|---|
| CPID / BDID | `8947` / `00` |
| IBFL | `0x1b` |
| SRTG | `N/A` |
| MODE | `DFU` |
| PRODUCT / MODEL | `AppleTV3,2` / `j33iap` |
| PWND | Ausente |

Esse conjunto foi classificado como **soft-DFU e falha de handoff**, não como uma iBSS iBoot-2261 em execução. Não se enviou iBEC, bundle ou Linux. Portanto, nenhum desses estágios teve execução física confirmada.

### Incidente e correção da sanitização

A primeira regra pública cobria somente `ECID:` sem espaço. O formato encontrado na consulta não foi integralmente reconhecido, e a primeira versão pública expôs ECID e NONC antes da revisão. **Seus valores não são reproduzidos neste diário.**

O conteúdo público foi imediatamente corrigido para `[REDACTADO]`, o hash do log registrado no JSON foi atualizado e a nota `sanitizacao_adicional` documenta a revisão. O utilitário passou a redigir:

- ECID com ou sem prefixo `0x` e com variações de espaços;
- NONC;
- SRNM.

A versão atual dos arquivos citados está sanitizada. O incidente fica preservado como evento de documentação, sem copiar os dados individuais para este histórico.

<a id="blackb0x-ibss"></a>

## 18. Aproximadamente 16:10:35 · Novo blackb0x-ibss, ainda não testado

A pesquisa da versão moderna de [`src/bootkit.c`](https://github.com/regulad/Blackb0x--/blob/444f20dda5287d2f41cc53c0a24d43e8c4f95e8a/src/bootkit.c), no mesmo commit `444f20dda5287d2f41cc53c0a24d43e8c4f95e8a` já fixado para o Blackb0x--, encontrou diferenças relevantes em relação ao bootkit usado na tentativa anterior:

- uma variante de trampoline específica para J33i;
- timeout de **5000 ms**, em vez de 1000 ms;
- preflight diferente;
- payload sem `prepare_and_jump`.

O executor criou o novo CLI [`fase4/scripts/blackb0x-ibss.c`](../fase4/scripts/blackb0x-ibss.c) e o compilou com esse `src/bootkit.c`, produzindo `fase4/saida/blackb0x-ibss` como **Mach-O arm64**. O [log de build](../fase4/registros/build-blackb0x-ibss-20261231T161035Z.log) foi criado sem saída textual.

**O novo binário ainda não foi testado.** O próximo ensaio exige novo ciclo, entrada em DFU e novo PWND. Até este registro, o sistema Apple e a NAND permanecem sem escrita; não houve restore, demote, montagem de partições ou instalação persistente. Execução física de iBSS, iBEC ou Linux continua **não confirmada**.

<a id="ibss-v2-falhas"></a>

## 19. 16:11:42–16:12:36 · Novo PWND e falhas da variante moderna

Em **16:11:42.767432Z**, uma nova chamada `fase4/saida/blackb0x-pwn checkm8` obteve `PWND:[checkm8]` e `Checkm8 successful`. O [log sanitizado](../fase4/registros/pwn-blackb0x-ibss-v2-20261231T161142.767432Z.log) e o [JSON](../fase4/registros/pwn-blackb0x-ibss-v2-20261231T161142.767432Z.json) registram `returncode 0` e fim em **16:11:45.800022Z**.

A variante moderna foi então testada duas vezes com `.trabalho/fase4/firmware-j33i/iBSS.patched`:

1. **16:11:49.219941Z — primeira tentativa.** O [log](../fase4/registros/ibss-blackb0x-v2-20261231T161149.219941Z.log) terminou com `failed to send command buffer`, `failed to send command` e retorno `-1` de `blackb0x dfu_boot`. O [JSON](../fase4/registros/ibss-blackb0x-v2-20261231T161149.219941Z.json) terminou em 16:11:54.478258Z com falha. Não houve reset e o PWND permaneceu.
2. **16:12:20.897633Z — retry.** Como o PWND continuava presente, houve uma repetição. O [segundo log](../fase4/registros/ibss-blackb0x-v2-retry-20261231T161220.897633Z.log) falhou em outro ponto do transporte, com `failed to send dummy data`, novamente seguido de `failed to send command`. O [JSON](../fase4/registros/ibss-blackb0x-v2-retry-20261231T161220.897633Z.json) terminou em **16:12:36.084575Z** com falha. A mudança do ponto de erro indicou que a primeira tentativa havia deixado o canal incompleto.

A comparação local constatou que os payloads upstream e moderno têm **164 e 140 bytes**, respectivamente. Essa diferença ajuda a delimitar as implementações, mas não demonstra que qualquer uma tenha executado a iBSS. **Não houve execução confirmada de iBSS, envio/execução de iBEC ou boot Linux.**

<a id="suite-10b329a"></a>

## 20. Aproximadamente 16:12:36–16:13:17 · Suíte 10B329a preparada

Como nova hipótese, o executor preparou a suíte exata usada pelo Blackb0x para essa rota: **AppleTV3,2 5.2.1 `10B329a`**. A URL oficial Apple, o tamanho integral de **656.210.571 bytes** e o SHA-256 de catálogo `c8292c9184e5d3e6a05da5d6a8cc605fda1de879d2b4d1d305df38df9c400ed2` estão no [registro parcial](../fase4/registros/ipsw-10B329a-dfu-parcial.json). Como na suíte anterior, o valor de catálogo não é apresentado como hash medido de um IPSW integral baixado.

Intervalos HTTP explícitos obtiveram somente os dois componentes DFU, ambos com CRC aprovado:

| Componente | Bytes | SHA-256 | CRC |
|---|---:|---|---|
| `iBSS.j33iap.RELEASE.dfu` | 72.196 | `337236394002391cff1e1e9f976615900b97e8ef395fb5a21bb9df3b11bebb5d` | `f45a68c8` |
| `iBEC.j33iap.RELEASE.dfu` | 268.804 | `2224fa867139caa09a89746d790d73ee77d47b8eda258700c26aa1f636d38e10` | `90801041` |

A decriptação usou as chaves de `keys/AppleTV3,2_10B329a.keys` do Blackb0x--. O [log de preparação](../fase4/registros/preparar-bootchain-10B329a-20261231T161313Z.log) registra iBSS raw **iBoot-1537.9.55**, os patches e os hashes locais:

| Artefato | Operação | SHA-256 |
|---|---|---|
| `iBSS.patched` | Patch `-r` | `5f1a920403d2d1fbfafa61576abd26fda5b903cae0c18c17fc5d9a7b9c3aaa46` |
| `iBEC.patched` | Patches `-r -k -t`, incluindo RSA, ticket e KASLR no log | `bbbbf74a48568d7c73f59a5ce9af71eef903e1d599ceabb468e037405ac7c118` |
| `iBEC.patched.dfu` | Reempacotamento preservando KBAG | `44b7b0c251459df4b4bcc4c0a8d8eec53ee6471877b60b4ec04669b663ed896e` |

O [log do reempacotamento](../fase4/registros/reempacotar-ibec-10B329a-20261231T161317Z.log) confirma que a iBEC DFU manteve 268.804 bytes. Os artefatos ficaram em `.trabalho/fase4/firmware-10B329a`.

### Plano ainda não executado

1. Usar o **upstream `checkm8_bootkit`** com a iBSS `10B329a`.
2. Somente se a identidade confirmar **`SRTG iBoot-1537.9.55`**, enviar a iBEC da mesma suíte.
3. Testar o comando `go`, **sem autogo**.

Nenhuma dessas três etapas foi realizada ou validada até este registro. O IPSW inteiro não foi baixado ou enviado, não houve restore/demote e o sistema Apple e a NAND permanecem intactos. iBSS, iBEC e Linux físicos continuam sem confirmação.

<a id="ibss-10b329a-falha"></a>

## 21. 16:14:13–aproximadamente 16:14:46 · Recusas do wrapper e falha com 10B329a

Antes das chamadas válidas, as ações `pwn-blackb0x-10B329a` e `ibss-10B329a`, com maiúsculas, foram recusadas pelo validador de nome do wrapper com `acao ou timeout invalido`. A recusa ocorreu antes da execução do comando e **não tocou no aparelho**. As ações foram repetidas em minúsculas.

1. **16:14:13.377612Z — PWND aprovado.** `pwn-blackb0x-10b329a` terminou em **16:14:16.416601Z**, com `PWND:[checkm8]`, `Checkm8 successful` e `returncode 0`. O [log sanitizado](../fase4/registros/pwn-blackb0x-10b329a-20261231T161413.377612Z.log) e o [JSON](../fase4/registros/pwn-blackb0x-10b329a-20261231T161413.377612Z.json) preservam o resultado sem o identificador individual.
2. **16:14:16.459863Z — upstream bootkit.** O comando `fase4/saida/checkm8_bootkit boot .trabalho/fase4/firmware-10B329a/iBSS.patched` imprimiu `loading iBoot...` e `DONE`. O [log](../fase4/registros/ibss-10b329a-20261231T161416.459863Z.log) e o [JSON](../fase4/registros/ibss-10b329a-20261231T161416.459863Z.json) registram retorno zero em 16:14:16.694633Z.
3. **Polling de aproximadamente 30 segundos.** A unidade voltou em DFU, novamente sem PWND e sem SRTG. Como na suíte anterior, o `DONE` do host não foi acompanhado de handoff. **A iBSS `10B329a` não teve execução confirmada.** A etapa condicional de enviar iBEC não foi realizada e não houve Linux.

<a id="controle-ci-trampoline"></a>

## 22. Aproximadamente 16:14:46–16:16:00 · Controle com CI e trampolines

A revisão do código confirmou que o CLI local replica a sequência `sendiBSS_ATV32` do Blackb0x. Para comparar os artefatos com uma referência independente da preparação local, o executor obteve via `gh` autenticado:

| Item | Identificação |
|---|---|
| Artefato CI | `firmware-AppleTV3,2`, id `11429430387` |
| Workflow | `fb0560b9c20fb4ff657b2c7ada2dd9fa678d17df` |
| SHA-256 do ZIP | `dfead76435c33810d02bcf11a076accc7f53dd4f64bfad938b8a2db5a3920290` |

O componente `iBSS-AppleTV3,2_12H1006` extraído desse artefato tem SHA-256 `dfa202b33c193500f9c754ab13211397022af49c93f1450d00743473d0b497ee`, **exatamente o mesmo** do `iBSS.patched` produzido localmente a partir do `12H847`. Essa identidade byte a byte exonera o patch local e a escolha entre essas versões como explicação para a falha de handoff. As iBEC e iBECTether do CI também foram extraídas e tiveram seus hashes registrados, mas **não foram usadas**.

Uma segunda comparação mostrou que o trampoline original Blackb0x/libbootkit e o moderno são idênticos: **140 bytes**, SHA-256 `8eb4acc2df63dea58b8e9dcd560ee8d92801ae60089d8cc415deb4790e1b1358`. Essa comparação é distinta da seção 19: o payload de 164 bytes citado anteriormente pertence ao upstream `checkm8_bootkit`; os 140 bytes agora comparados são os dos caminhos original e moderno do Blackb0x/libbootkit.

O resultado foi incorporado ao novo header [`fase3/config/bootkit-payload-8947.h`](../fase3/config/bootkit-payload-8947.h). As comparações de código e artefatos restringem hipóteses, mas não comprovam execução física.

<a id="ibss-verified"></a>

## 23. Aproximadamente 16:16:58 · Modo ibss-verified preparado

Foi acrescentado o modo `ibss-verified` a [`fase3/scripts/a1469-loader.c`](../fase3/scripts/a1469-loader.c), com verificações antes de qualquer solicitação de salto:

1. Ler a iBSS raw em modo ARM e gravá-la no scratch `0x34040000`, em blocos de **16 KiB**, relendo e comparando cada bloco.
2. Preparar o trampoline original com os offsets da ROM em `0x34020000` e relê-lo para confirmar o conteúdo.
3. Somente depois das duas verificações, solicitar `EXEC` em modo Thumb.

O mapa foi escolhido para que o `memmove` destinado a `0x34000000`, com imagem máxima de `0x20000`, não sobrescreva o trampoline em `0x34020000`. Imagem e scratch permanecem dentro da SRAM de 1 MiB.

**Um futuro salto será identificado somente como solicitado.** Execução efetiva da iBSS exigirá observar nova identidade, incluindo o SRTG esperado; `EXEC` ou retorno zero do loader não bastarão.

O loader foi compilado com sucesso. O [log de build](../fase4/registros/build-loader-ibss-verified-20261231T161658Z.log) não contém saída textual. Uma chamada sem argumentos exibiu o uso e retornou `2`, sem acessar USB. **Nenhum teste físico do modo `ibss-verified` ocorreu ainda.** Sistema Apple e NAND permanecem intactos, sem restore, demote ou escrita; iBSS, iBEC e Linux físicos não estão confirmados.

<a id="ibss-sram256k"></a>

## 24. 16:18:00–16:18:36 · Correção da SRAM e 48 KiB conferidos

Em **16:18:00.441105Z**, `pwn-ibss-verified` obteve `PWND:[checkm8]` e `Checkm8 successful`, terminando em 16:18:03.478699Z. O [log sanitizado](../fase4/registros/pwn-ibss-verified-20261231T161800.441105Z.log) e o [JSON](../fase4/registros/pwn-ibss-verified-20261231T161800.441105Z.json) registram retorno zero sem identificadores individuais.

### Primeiro teste: scratch fora da SRAM

A [primeira chamada](../fase4/registros/ibss-verified-20261231T161803.524241Z.log), em **16:18:03.524241Z**, usou a iBSS extraída do CI. O trigger MEMC retornou `1`, mas a escrita/releitura falhou no bloco `0x0`. O [JSON](../fase4/registros/ibss-verified-20261231T161803.524241Z.json) terminou em 16:18:03.634387Z com falha. O PWND permaneceu e nenhum `EXEC` foi solicitado.

A causa estava no mapa preparado na seção 23: o scratch inicial `0x34040000` ficava fora da SRAM total de **`0x40000` (256 KiB)** documentada para o CPID `8947` em [`device_platform.py` do axi0mX/ipwndfu no commit fixado](https://github.com/axi0mX/ipwndfu/blob/0e28932ec6a2a570b10fd77e50bda4216418cd98/device_platform.py). A referência declara `sram_base=0x34000000` e `sram_size=0x40000`. Assim, a premissa de 1 MiB usada no mapa anterior estava errada para esta configuração.

O executor corrigiu o scratch para `0x34020000` e o trampoline para `0x34018000`, recompilando o loader. O [log dessa compilação](../fase4/registros/build-loader-ibss-sram256k-20261231T161833Z.log) não tem saída textual.

### Segundo teste: três blocos corretos e limite da janela DFU

O [teste `ibss-verified-sram256k`](../fase4/registros/ibss-verified-sram256k-20261231T161833.315945Z.log), iniciado em **16:18:33.315945Z**, avançou pelos três primeiros blocos:

| Offset da imagem | Tamanho | Resultado |
|---|---:|---|
| `0x0` | `0x4000` | Escrito e relido corretamente |
| `0x4000` | `0x4000` | Escrito e relido corretamente |
| `0x8000` | `0x4000` | Escrito e relido corretamente |

Esses **48 KiB** comprovam transferência e releitura íntegra de dados na SRAM durante essa sessão, não execução da iBSS. No bloco `0xc000`, o endereço de scratch seria `0x3402c000`, exatamente o fim da janela definida por `config->loadsize`. O trigger excedeu o tempo; a releitura obrigatória falhou no preparo com `DFU_DNLOAD ret = -11`. O [JSON](../fase4/registros/ibss-verified-sram256k-20261231T161833.315945Z.json) terminou em **16:18:36.024745Z** com falha. O teste não alcançou o trampoline nem o `EXEC`, e o canal ficou bloqueado.

<a id="ibss-janela-dfu"></a>

## 25. 16:18:51–16:19:03 · Mapa compacto dentro da janela DFU

O executor corrigiu novamente o mapa, desta vez considerando não só o tamanho total da SRAM, mas também a janela DFU `config->loadaddr + config->loadsize`:

| Elemento | Mapa compacto |
|---|---|
| Trampoline | `0x34012000` |
| Scratch inicial | `0x34016000` |
| Imagem máxima | `0x12000` |
| Limite final do scratch | `<= 0x34028000`, portanto abaixo de `0x3402c000` |
| Destino do `memmove` | Inicia em `0x34000000` e, no máximo, termina em `0x34012000`, início do trampoline, sem overlap |

A validação passou a comparar os endereços com `config->loadaddr + config->loadsize`, em vez de depender apenas de um mapa fixo. O [log de build](../fase4/registros/build-loader-ibss-janela-dfu-20261231T161851Z.log) foi criado sem saída textual.

A [terceira chamada](../fase4/registros/ibss-verified-janela-dfu-20261231T161851.827885Z.log), em **16:18:51.827885Z**, falhou já no preparo do bloco `0x0`: `DFU_DNLOAD ret = -11`, `failed to prepare command sending` e `MEMC escrita: send_command retornou -1`. O [JSON](../fase4/registros/ibss-verified-janela-dfu-20261231T161851.827885Z.json) terminou em **16:19:03.191761Z**. Como o canal da tentativa anterior estava bloqueado, **o mapa compacto ainda não foi testado fisicamente**.

Será necessário novo ciclo, entrada em DFU e novo PWND antes de avaliar esse mapa. Nenhuma das chamadas solicitou salto ou confirmou iBSS, iBEC ou Linux. Não houve escrita NAND, restore ou demote; o sistema Apple permanece intacto.

<a id="ibss-compact-transporte"></a>

## 26. 16:19:46–aproximadamente 16:20:20 · Transporte verificado e falha de handoff

Em **16:19:46.814496Z**, `pwn-ibss-compact` obteve novo PWND e `Checkm8 successful`, terminando em **16:19:49.844875Z**. O [log sanitizado](../fase4/registros/pwn-ibss-compact-20261231T161946.814496Z.log) e o [JSON](../fase4/registros/pwn-ibss-compact-20261231T161946.814496Z.json) registram `returncode 0`, sem dados individuais.

O [teste `ibss-compact`](../fase4/registros/ibss-compact-20261231T161949.895102Z.log), iniciado em **16:19:49.895102Z**, usou o mapa compacto e a iBSS do CI. Todos os blocos foram escritos e relidos com igualdade:

| Offset | Tamanho | Resultado |
|---|---:|---|
| `0x0` | `0x4000` | Conferido |
| `0x4000` | `0x4000` | Conferido |
| `0x8000` | `0x4000` | Conferido |
| `0xc000` | `0x4000` | Conferido |
| `0x10000` | `0x2000` | Conferido |

O total foi de **73.728 bytes de iBSS**, além dos **140 bytes do trampoline**, todos confirmados por releitura. O log marcou `IBSS_E_TRAMPOLINE_CONFERIDOS` antes de solicitar execução em `0x34012001`.

O `EXEC` retornou `-1`. O loader registrou somente **`IBSS_SALTO_SOLICITADO`** e alertou que isso não comprovava iBSS. O [JSON](../fase4/registros/ibss-compact-20261231T161949.895102Z.json) terminou em **16:19:50.392357Z** com `returncode 0`, código que pertence ao loader no host e não comprova execução na unidade.

O polling de aproximadamente 30 segundos terminou novamente em DFU, **sem PWND e sem SRTG**. Portanto, **a iBSS não executou**, apesar de todo o transporte ter sido verificado. O resultado elimina a hipótese de corrupção no envio dessa carga e concentra a investigação no handoff.

Não houve envio de iBEC, boot Linux ou escrita NAND.

<a id="ibss-direct"></a>

## 27. Aproximadamente 16:21:15 · Modo ibss-direct preparado

Foi implementado e compilado o modo `ibss-direct`, aproveitando a mesma carga verificada, mas separando dois ensaios:

1. **Verificação do `memmove` e do retorno.** O primeiro trampoline é alterado para retornar `0` logo após o `BLX memmove`. Depois da execução, o loader relê o destino `0x34000000` e o compara com a imagem original. O marco exigido é `MEMMOVE_VERIFICADO`.
2. **Entrada direta no reset vector.** Somente se o primeiro ensaio for aprovado, um novo trampoline será preparado com:
   - `LDR R0,LOADADDR`;
   - `cpsid if`, cujos bytes `73 b6` foram confirmados com `arm-none-eabi-as`;
   - `bx r0`, bytes `00 47`.

O objetivo é entrar no reset vector em modo ARM **sem as chamadas ROM de quiescência** usadas pelo caminho anterior. O [log de compilação](../fase4/registros/build-loader-ibss-direct-20261231T162115Z.log) foi criado sem saída textual.

**O modo `ibss-direct` ainda não foi testado fisicamente.** Será necessário novo ciclo, DFU e PWND, e os dois marcos `MEMMOVE_VERIFICADO` e a identidade posterior terão de ser observados separadamente. Não houve envio de iBEC, boot Linux ou escrita NAND; o sistema Apple permanece intacto.

<a id="retomada-memcheck"></a>

## 28. 16:35:35–16:42:47 · Retomada e correção da verificação do memmove

A continuação começou com as quatro conferências offline previstas no guia: `fase4/testes/verificar.py`, `testes/evidencias.py`, `testes/operacoes.py` e `fase2/testes/verificar.py`. Todas terminaram com código zero; a fase 4 tinha então 75 verificações. A primeira consulta USB encontrou `05ac:1227`, CPID `8947` e BDID `00`, mas **sem SRTG**, caracterizando soft-DFU e impedindo o ensaio. O proprietário refez o ciclo de energia e o DFU. A nova consulta encontrou `SRTG iBoot-1458.2`, sem PWND.

### Correção antes do primeiro ensaio

A revisão do `ibss-direct` identificou uma falha de método na verificação planejada: cada comando MEMC usa `config->loadaddr` como buffer DFU. Depois do `memmove` para `0x34000000`, reler esse destino pelo próprio canal DFU sobrescreveria o início da imagem que se pretendia medir. A releitura dos blocos do destino foi removida.

Foi criada uma sonda Thumb em [`fase3/config/ibss-memcheck-thumb.S`](../fase3/config/ibss-memcheck-thumb.S), colocada depois do `BLX memmove`. Ela recarrega destino, origem e comprimento dos literais do trampoline, compara cada byte com `ldrb`, retorna zero somente após percorrer toda a imagem e retorna um ao encontrar divergência. O binário montado tem **104 bytes**, SHA-256 `e374066ab4b4fc769c5bbc789d845bde9887d059e6198f69f38fdfb00b199e7a`; o header [`ibss-memcheck-payload-8947.h`](../fase3/config/ibss-memcheck-payload-8947.h) foi comparado byte a byte com a saída do assembler. A desmontagem independente confirmou os literais em `0x5c`, `0x60` e `0x64`, o loop e os dois retornos.

O modo explícito `ibss-memcheck` foi separado de `ibss-direct`: o primeiro termina após a comparação e não pode solicitar o salto; o segundo só prepara o salto depois de `MEMMOVE_VERIFICADO`. O loader registra agora `MEMCHECK_EXEC rc=... retorno=...`, distinguindo falha de transporte de retorno não zero. O build [`build-loader-memcheck-only-20261231T164216.154451Z`](../fase4/registros/build-loader-memcheck-only-20261231T164216.154451Z.json) terminou com código zero, e o verificador passou a exigir essas propriedades.

### Primeira chamada do caminho corrigido

1. **16:40:55.596503Z — PWND.** O [`blackb0x-pwn`](../fase4/registros/pwn-ibss-direct-memcheck-20261231T164055.596503Z.log) obteve `PWND:[checkm8]` e terminou em 16:40:58.632809Z com código zero.
2. **16:40:58.689101Z — `ibss-direct`.** Os cinco blocos da iBSS e o trampoline foram novamente escritos e relidos. Depois de `IBSS_E_TRAMPOLINE_CONFERIDOS`, o diagnóstico terminou com `memmove isolado falhou; nenhum salto à iBSS foi solicitado`. Essa versão ainda combinava erro de `execute_return` e retorno não zero na mesma mensagem, portanto o [log](../fase4/registros/ibss-direct-memcheck-20261231T164058.689101Z.log) **não permite distinguir as duas causas**. Não houve salto.
3. **16:42:16.482684Z — `ibss-memcheck` instrumentado.** A chamada falhou já no primeiro preparo MEMC, com `DFU_DNLOAD ret = -11`; nenhum bloco foi escrito e nenhum `EXEC` ocorreu. O [log](../fase4/registros/ibss-memcheck-20261231T164216.482684Z.log) terminou em 16:42:27.794617Z. O PWND continuava visível em 16:42:47, mas o canal MEMC estava bloqueado, exigindo novo DFU antes de avaliar o código instrumentado.

Até 16:42:47, **não houve `MEMMOVE_VERIFICADO`, salto direto, execução confirmada de iBSS/iBEC ou Linux físico**. Não houve restore, demote, instalação persistente ou escrita intencional na NAND; o sistema Apple permanece instalado. O próximo ensaio deve começar com DFU novo, PWND e o modo `ibss-memcheck`; o `ibss-direct` permanece condicionado a retorno zero da comparação interna.

<a id="memcheck-abi"></a>

## 29. 16:55:07–16:58:30 · Retorno USB do memcheck e preservação de R4/R5

Depois de novo ciclo de energia e DFU do proprietário, a consulta confirmou `SRTG iBoot-1458.2`, sem PWND. O [`blackb0x-pwn`](../fase4/registros/pwn-ibss-memcheck-20261231T165507.078037Z.log) obteve `PWND:[checkm8]` em 16:55:07.078037Z.

O [`ibss-memcheck`](../fase4/registros/ibss-memcheck-verificado-20261231T165510.163526Z.log) transportou e conferiu os cinco blocos da iBSS e o trampoline. O resultado instrumentado foi **`MEMCHECK_EXEC rc=-1 retorno=0x00000000`**. Portanto, a operação falhou ao receber a resposta do `EXEC`; não foi um retorno `1` de divergência da comparação. Não apareceu `MEMMOVE_VERIFICADO` e o modo exclusivo de diagnóstico não solicitou salto. A etapa condicional `ibss-direct` não foi executada.

A revisão do handler [`usb_0xA1_2_armv7.S`](../.trabalho/fase3/fontes/ipwndfu/src/usb_0xA1_2_armv7.S) mostrou que, depois de `BLX R6`, o handler usa `R5` como endereço do buffer e `R4` como ponteiro da requisição USB. O trampoline original altera `R4` porque não retorna; a primeira sonda de memcheck também alterava `R4/R5` e, portanto, não preservava o estado exigido para retornar ao handler. Essa é a explicação de código identificada para a falha de retorno; a próxima execução física ainda precisa confirmar a correção.

A sonda foi reescrita para começar com `push {r4, r5, lr}` e terminar ambos os caminhos com `pop {r4, r5, pc}`. O novo binário tem **108 bytes**, incluindo o literal do `memmove`, e SHA-256 `94ee9223a97e3c39187966f4bbb7f98d2f192f81744095553205f089b624e636`. O header foi conferido byte a byte contra a saída do assembler. O build final [`build-loader-memcheck-abi-final-20261231T165830.369811Z`](../fase4/registros/build-loader-memcheck-abi-final-20261231T165830.369811Z.json) terminou com código zero, e o verificador passou a exigir a preservação dos dois registradores.

O canal MEMC precisa ser renovado antes do próximo ensaio. **Não houve salto, execução confirmada de iBSS/iBEC ou Linux físico, nem escrita intencional na NAND.**

<a id="memmove-handoffs"></a>

## 30. 17:04:09–17:12:39 · Memmove comprovado e handoffs sem nova identidade

**Executor e responsável pelos passos desta seção: Kimi K3.1 Pro.** O proprietário refez o DFU e pediu que o histórico e o GitHub fossem atualizados periodicamente, identificando o executor atual.

### Memcheck aprovado

1. **17:04:09.508003Z — PWND.** O [`blackb0x-pwn`](../fase4/registros/pwn-ibss-memcheck-abi-20261231T170409.508003Z.log) obteve `PWND:[checkm8]` com a unidade previamente em SecureROM DFU.
2. **17:04:12.614431Z — sonda com R4/R5 preservados.** O [`ibss-memcheck`](../fase4/registros/ibss-memcheck-abi-20261231T170412.614431Z.log) transportou todos os blocos e registrou `MEMCHECK_EXEC rc=0 retorno=0x00000000`, `MEMMOVE_VERIFICADO` e `MEMCHECK_CONCLUIDO`. **A própria unidade comparou os 73.728 bytes da cópia com a iBSS original e retornou zero.** O modo terminou sem salto, comprovando a correção do retorno USB.
3. **17:04:13.404265Z — primeiro salto após memcheck.** O [`ibss-direct-abi`](../fase4/registros/ibss-direct-abi-20261231T170413.404265Z.log) repetiu o memcheck aprovado e registrou `IBSS_SALTO_SOLICITADO`, mas a unidade permaneceu em `SRTG iBoot-1458.2`, `PWND:[checkm8]`. O [`probe-pos-direct`](../fase4/registros/probe-pos-direct-20261231T170517.102968Z.log) voltou a executar a sonda Thumb com retorno esperado, provando que o canal MEMC continuava funcional.

### Correções do trampoline direto

A revisão encontrou que o trampoline saltava sem repetir o `memmove`. Entre a cópia verificada e o salto, os comandos MEMC de escrita/releitura e o próprio `EXEC` ocupavam `0x34000000`, sobrescrevendo o início da iBSS. Foi criado [`ibss-direct-thumb.S`](../fase3/config/ibss-direct-thumb.S) para copiar novamente a imagem imediatamente antes do `BX R0`, com `DSB`, `ISB` e `CPSID if`.

O ensaio [`ibss-direct-copy`](../fase4/registros/ibss-direct-copy-20261231T170705.650050Z.log) manteve o memcheck aprovado, mas continuou sem nova identidade. O endereço de carga foi conferido no reset vector da iBSS: o literal em `0x34000310` é `0x34000000`, e a entrada começa com `b 0x34000040`.

Em seguida, foi isolada a quiescência de CPU, mantendo `arch_cpu_quiesce` sem as demais chamadas ROM. Uma verificação de texto desatualizada e uma linha extra de quatro bytes no header foram corrigidas antes do ensaio válido; a chamada [`ibss-direct-quiesce`](../fase4/registros/ibss-direct-quiesce-20261231T171114.346984Z.json) anterior parou por divergência de tamanho e **não gravou nem executou o trampoline direto**. O tamanho passou a ser garantido por `_Static_assert`.

O ensaio válido [`ibss-direct-quiesce-final`](../fase4/registros/ibss-direct-quiesce-final-20261231T171239.657970Z.log) registrou memcheck aprovado, `SALTO_DIRETO_CONFERIDO` e `Retorno exec: 0; R0=0x00000000`. Após 30 segundos de polling, a unidade ainda aparecia como SecureROM `iBoot-1458.2` com PWND. **O marcador de salto solicitado e o retorno do host não comprovam execução da iBSS.** A hipótese seguinte é revisar a quiescência USB necessária para forçar nova enumeração; ela ainda não foi testada nesta sequência corrigida.

Não houve envio de iBEC, bundle ou Linux, nem restore, demote, instalação persistente ou escrita intencional na NAND. O memmove em SRAM está comprovado; a execução da iBSS continua pendente.

<a id="cache-recovery"></a>

## 31. 17:18:40–17:26:47 · Cache de instruções e Recovery sem SRTG

**Executor e responsável: Kimi K3.1 Pro.** O checkpoint anterior foi commitado como `ceaf598e3252437681904c473d93fbe88a32ce7f` e conferido em `origin/main` no GitHub.

### Quiescência USB e instrumentação

O [`ibss-direct-usb-quiesce`](../fase4/registros/ibss-direct-usb-quiesce-20261231T171840.475274Z.log) acrescentou `usb_quiesce_no_free`, manteve o memcheck aprovado e continuou retornando `R0=0` em SecureROM PWND. Dois payloads com preenchimento ou posição de literal divergentes foram recusados pelo hash/verificador ou pelo `_Static_assert`; essas versões não executaram na unidade.

Foram então acrescentados marcos em `0x34012100` para registrar os estágios do trampoline. No [`ibss-direct-markers`](../fase4/registros/ibss-direct-markers-20261231T172137.273861Z.log), `DIRECT_PROGRESS rc=0 valor=0x00000000` demonstrou que o segundo payload não havia executado. O `R0=0` era uma resposta obsoleta da sonda anterior, não evidência de retorno da iBSS.

### Endereço novo e reenumeração

A causa compatível com todos esses sinais era reutilização de instruções em cache no mesmo endereço da sonda. O trampoline direto foi movido de `0x34012000` para **`0x34012200`**, sem alterar o scratch ou o destino da iBSS. O [`ibss-direct-fresh-address`](../fase4/registros/ibss-direct-fresh-address-20261231T172304.998287Z.log) repetiu o memcheck aprovado e, pela primeira vez nessa sequência, o `EXEC` não retornou (`EXEC resposta rc=-1`). A unidade desapareceu do DFU e reenumerou como **Recovery `05ac:1281`**. Isso comprova efeito do payload direto no handoff, mas não identifica a iBSS.

A [consulta posterior](../fase4/registros/consulta-pos-direct-fresh-20261231T172351.514480Z.log) informou `MODE: Recovery`, `IBFL: 0x1b` e `SRTG: N/A`. Os comandos `getenv build-version`, `getenv build-style`, `help` e `version` não produziram uma versão; com `-v`, o `irecovery` relatou `Command completed successfully`. Assim, **Recovery sem SRTG não foi promovido a execução confirmada de iBSS/iBEC**.

### Segundo incidente de sanitização

O formato `SRNM` sem colchetes não era coberto pelo redator e apareceu na primeira versão pública da consulta. O valor individual não é reproduzido aqui. O log foi imediatamente higienizado, o hash no JSON foi atualizado com nota de revisão, e `executar-registrado.py` passou a redigir `SRNM` com ou sem colchetes. O verificador passou a rejeitar qualquer `SRNM` público que não seja `[REDACTADO]` ou `N/A`.

### Próximo ensaio preparado

A revisão de `payload.S` identificou duas omissões restantes no caminho direto: `platform_get_boot_trampoline` e `platform_bootprep(0)`. O payload agora preserva o destino em `R5`, executa essas chamadas, mantém `usb_quiesce_no_free` e `arch_cpu_quiesce`, e termina em `BLX R5`. Os marcos de entrada, cópia e salto foram mantidos. O assembly e o header de 140 bytes conferem, com SHA-256 `1c0c6ddd4f75692760dca3655274933ba8a1bdad573197beb61f8d93b1c09b25`; o build [`build-loader-platform-handoff-20261231T172647.330781Z`](../fase4/registros/build-loader-platform-handoff-20261231T172647.330781Z.json) terminou com código zero.

A unidade estava em Recovery sem PWND em 17:26:47. O próximo ensaio exige novo ciclo e DFU. **Não houve envio de iBEC ou bundle, Linux físico, restore, demote ou escrita intencional na NAND.**

<a id="handoffs-etason"></a>

## 32. 17:36:03–17:54:55 · Comparação de handoffs e alternativa etasonATV

**Executor e responsável: Kimi K3.1 Pro.** Esta sequência comparou o reset direto e o trampoline de plataforma com duas iBSS distintas. O memcheck foi aprovado em todas as chamadas válidas, inclusive na iBSS `10B329a`, agora com 69.632 bytes.

| Ensaio | Destino e argumentos | Resultado USB |
|---|---|---|
| [`ibss-platform-handoff`](../fase4/registros/ibss-platform-handoff-20261231T173606.814826Z.log) | `R5 = platform_get_boot_trampoline`; `R0 = R5`, incorreto | Sem enumeração após 60 segundos |
| [`platform-probe`](../fase4/registros/platform-probe-20261231T174142.903417Z.log) | Medição direta do retorno de `platform_get_boot_trampoline` | **`R0 = 0x3402eb20`**; o handoff foi bloqueado porque se esperava `0x34000000` |
| [`ibss-reset-platform-handoff`](../fase4/registros/ibss-reset-platform-handoff-20261231T174256.519918Z.log) | Reset `0x34000000` com chamadas de plataforma | Recovery `05ac:1281`, `SRTG: N/A` |
| [`ibss-platform-call-args`](../fase4/registros/ibss-platform-call-args-20261231T174836.669919Z.log) | `BLX R5`; `R0 = 0x34000000`, `R1/R2/R3 = 0` | Soft-DFU `05ac:1227`, sem SRTG/PWND |
| [`ibss-reset-10b329a`](../fase4/registros/ibss-reset-10b329a-20261231T175220.303896Z.log) | Reset `0x34000000`, iBSS `10B329a` | Recovery `05ac:1281`, `SRTG: N/A` |

O `platform-probe` mostrou que `0x3402eb20` é o endereço do trampoline de plataforma, que deve ser chamado com `R0 = LOADADDR` e os demais argumentos zerados. A chamada com `R0 = R5` foi um erro de método. Corrigir os argumentos reproduziu o soft-DFU original; o reset direto continuou produzindo Recovery nas duas iBSS. Duas aberturas do shell Recovery expiraram sem banner ou resposta: [primeira](../fase4/registros/recovery-shell-banner-20261231T174509.770731Z.log), [segunda](../fase4/registros/recovery-shell-exit-20261231T174546.327381Z.log). Assim, **nenhuma forma obteve confirmação de execução da iBSS, e nenhuma iBEC foi enviada**.

### Rota documentada diferente da cadeia iBSS/iBEC

A [releitura integral do relato do codetiger](https://github.com/codetiger/blog/blob/abd7fe5cd9a27fcbdaa8dc1f074dd7cddd53c415/src/content/posts/booting-mainline-linux-on-a-13-year-old-apple-tv-3.mdx) esclareceu o método que realmente produziu Linux em sua bancada:

1. tvOS permanece na NAND e recebe o jailbreak untethered `etasonATV`;
2. `tfp0`, `kloader`, `pin` com `mlock` e registros de 4 KiB colocam a imagem Linux na DRAM;
3. `stage1` assume pelo caminho de retorno da suspensão, reúne os registros e inicia o kernel;
4. o relato mede 3 min 38 s da partida a frio ao SSH.

Essa rota **não depende da entrega SecureROM → iBSS → iBEC** que está bloqueada nesta unidade. Por outro lado, exige instalação persistente do jailbreak e componentes no sistema Apple. A fase 3 havia escolhido explicitamente não usar a instalação untethered neste primeiro caminho. Portanto, o executor não iniciou essa instalação nem escreveu na NAND; ela exige autorização específica do proprietário.

Não houve Linux físico, iBEC, restore, demote ou escrita intencional na NAND. O próximo passo depende da decisão do proprietário entre continuar a pesquisa volátil ou autorizar a rota persistente documentada.
