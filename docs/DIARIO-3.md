# Apple TV A1469 · Diário da terceira rodada

**30 de dezembro de 2026 · Horários em UTC · Executor desta etapa: Kimi K3.1 Pro**

[Relatório acumulado](../00-RELATORIO.md) · [Primeiro diário](DIARIO.md) · [Segundo diário](DIARIO-2.md) · [Reprodução da segunda etapa](../fase2/README.md)

## Escopo e responsável

Toda a investigação, programação, compilação e intervenção desta terceira rodada está sendo executada por **Kimi K3.1 Pro**. Referências a autores externos identificam o código pesquisado, não outro operador presente na bancada.

O usuário pediu concentração no carregador inicial e registrou nova autorização em 30/12/2026:

> Vamos focar em obter um carregador inicial. Tudo que for feito eu quero que seja registrado no projeto (usando as regras, no mesmo formato que estava sendo feito, avise que quem está executando esta parte é vc (Kimi K3.1 Pro)). Faça o que for necessário (incluindo quebrando a criptografia) para conseguir o carregador compatível com 12H1006.

Kimi K3.1 Pro interpreta a autorização como permissão para estudar e utilizar jailbreak e execução de código pela SecureROM. Não será apresentada como quebra matemática de RSA uma exploração que dispensa essa operação. Permanece a instrução anterior de não remover o sistema Apple antes de o substituto funcionar. A primeira meta é execução volátil em RAM, sem montar ou escrever nas partições Apple.

## Índice cronológico

| Horário UTC | Etapa |
|---|---|
| 21:44:44 | [Estado inicial e identificação da unidade](#inicial). |
| 21:44–21:46 | [Pesquisa da cadeia pública Blackb0x/checkm8/libbootkit](#pesquisa-inicial). |
| 21:47–22:07 | [Fontes, adaptação Python 3 e sonda ARM](#preparacao). |
| 22:07–22:12 | [Testes offline e entrada em DFU sem HDMI](#dfu). |
| 22:13–22:36 | [Tentativas checkm8 em Python 3](#python-pwn). |
| 22:40–22:46 | [Tentativas checkm8 em C/libusb](#native-pwn). |
| 22:48–22:59 | [Tentativas com gaster](#gaster-pwn). |
| 23:02–23:03 | [pwnedDFU específico do Legacy iOS Kit](#ipwnder). |
| 23:04–23:10 | [Migração para MacBook e preparação IOKit](#mac). |
| 23:10–23:12 | [Pacote macOS e validação acumulada](#validacao). |

<a id="inicial"></a>

## 1. 21:44:44 · Estado inicial e identificação

Kimi K3.1 Pro consultou `date -u`, `lsusb` e `ideviceinfo -s` usando as ferramentas locais já extraídas pelo projeto. A unidade apareceu como `05ac:12a7`, modo USB normal, uma única Apple TV conectada. A identificação útil ao ensaio é a seguinte.

| Campo | Valor |
|---|---|
| Produto | `AppleTV3,2` |
| Placa | `J33iAP` |
| Chip | `0x8947` (`35143` decimal) |
| BoardId | `0` |
| Sistema | `8.4.4` |
| Build | `12H1006` |
| Classe | `AppleTV` |
| Estado neste momento | Sistema Apple em execução |

Identificadores únicos e chaves do aparelho foram consultados pelo comando, mas não são necessários ao trabalho e não foram copiados para este diário. Nenhum comando de escrita, restauração ou reinício foi enviado nesta leitura.

Foram criados `fase3/{config,registros,scripts,saida}` e a área privada `.trabalho/fase3/{cache,fontes}` para separar o trabalho novo das evidências anteriores.

<a id="pesquisa-inicial"></a>

## 2. 21:44–21:46 · Pesquisa da cadeia pública de execução inicial

Uma frente de pesquisa examinou Blackb0x no commit `226a1e64f529dfcb510e356e2ec3f05c4be92b63`, ipwndfu no commit `0e28932ec6a2a570b10fd77e50bda4216418cd98` e checkm8_bootkit no commit `030a4f2872511d965ae4a160d00aa9996e088021`. O resumo com as fontes está em [pesquisa-inicial-01.log](../fase3/registros/pesquisa-inicial-01.log).

A conclusão acionável é que o build `12H1006` não precisa ser descriptografado para obter a primeira execução. A SecureROM do CPID `0x8947` é alcançada pelo checkm8 em DFU. O protocolo libbootkit pode executar uma imagem ARM raw pequena em SRAM. Para o Linux, será necessário escrever o pacote em DRAM e saltar para ele, porque o destino do libbootkit comporta aproximadamente 176 KiB e o bundle tem 4,63 MB.

| Item verificado | Resultado |
|---|---|
| Suporte ao hardware | CPID `0x8947`, ARMv7 e `iBoot-1458.2` aparecem no código. |
| Dependência do build instalado | A execução raw pela SecureROM não consulta `12H1006`. |
| Host Linux | ipwndfu tem suporte documentado; o bootkit pronto depende de macOS/iOS e exigirá adaptação. |
| Carga útil imediata | Imagem ARM com vetor inicial esperado, em SRAM `0x34000000`, limite de aproximadamente 176 KiB. |
| Caminho para o bundle | Comandos `memc`/escrita em memória para DRAM, seguidos de um shim de salto. |
| Persistência | Esse caminho é volátil e não exige instalar o jailbreak untethered nem montar a NAND. |

Duas consultas paralelas adicionais, sobre Cascadia e o stage-1 do Velliangiri, não foram executadas porque o serviço de agentes informou limite de créditos com outras tarefas em andamento (`ses_d37165f02ffe6v9G1CvyqtpTcV` e `ses_d37165ef5ffeHgR2qO2TZsmg0d`). A pesquisa principal concluiu normalmente (`ses_d37165f10ffe761S5Q3R8a02sr`). Kimi K3.1 Pro prosseguirá pela cadeia raw e fará a revisão local das fontes necessárias, sem depender dessas duas consultas.

### Decisão

O primeiro marco será uma carga mínima em SRAM que comprove execução própria sem alterar o armazenamento. Depois, o carregador deverá verificar a gravação do bundle em DRAM e transferir o controle. Só haverá tentativa de iniciar o Linux depois de esses dois estágios estarem implementados e conferidos. Não será usada a instalação untethered do Blackb0x neste primeiro caminho.

<a id="preparacao"></a>

## 3. 21:47–22:07 · Fontes, adaptação Python 3 e sonda ARM

Kimi K3.1 Pro baixou os tarballs dos commits fixados de ipwndfu e checkm8_bootkit para `.trabalho/fase3/cache` e os extraiu na área privada. O pacote Ubuntu `python3-lib2to3` foi baixado e extraído sem instalação global. PyUSB 1.3.1 foi instalado em `.trabalho/fase3/venv`, também isolado. Os hashes estão no [registro de preparação](../fase3/registros/preparacao-01.log).

| Componente | Identificação e SHA-256 do arquivo obtido |
|---|---|
| ipwndfu | `0e28932ec6a2a570b10fd77e50bda4216418cd98`; tarball `8f5ca9a9213d9549424e8af20fc1c36bb6f1221d45164b284a368a7bddc906a9` |
| checkm8_bootkit | `030a4f2872511d965ae4a160d00aa9996e088021`; tarball `5f86483da2abc5a6abf6a4e7177b7c9a95fdd4b1234ce2dd3448cb0d6ba1b8a9` |
| python3-lib2to3 | `3.12.3-0ubuntu1`; pacote `06cbae734284b04d2fc0d114e6955123bac8b69577dd23b4a8553bfe7e43cf31`, conferido com o índice APT |

A conversão automática do ipwndfu completo foi registrada em [conversao-python3-01.log](../fase3/registros/conversao-python3-01.log). A primeira execução não converteu o arquivo executável sem extensão `ipwndfu`; ele foi convertido em uma segunda chamada. A revisão encontrou também as esperadas diferenças entre `str` e `bytes`. Para reduzir a superfície e não depender da conversão global, Kimi K3.1 Pro escreveu módulos Python 3 restritos ao CPID `0x8947`: [dfu.py](../fase3/scripts/dfu.py), [checkm8.py](../fase3/scripts/checkm8.py) e [usbexec.py](../fase3/scripts/usbexec.py). Eles preservam as sequências do código-fonte fixado e rejeitam outras plataformas.

O [carregador](../fase3/scripts/carregador.py) tem três ações: `pwn`, `probe` e `boot`. A ação `boot` exige `--confirmar`, grava em blocos de 128 KiB, relê cada bloco e distingue `transporte_verificado_salto_solicitado` de um boot Linux comprovado. Os relatórios omitem ECID, UDID e demais identificadores individuais.

### Falhas de compilação da sonda

1. O primeiro comando do GCC cruzado falhou com `-mfloat-abi=hard: selected architecture lacks an FPU`. Foi acrescentado `-mfloat-abi=soft`.
2. A ligação seguinte falhou com `PHDR segment not covered by LOAD segment`. O executável genérico foi substituído por compilação em objeto e pelo [linker script bare-metal](../fase3/config/sonda.ld).
3. A primeira verificação de tamanho esperava incorretamente 12 bytes. O desmontado mostrou que `eor.w` ocupa quatro bytes, totalizando 14; a verificação foi corrigida depois de revisar as instruções, sem alterar a lógica da sonda.

A [sonda Thumb](../fase3/config/sonda-thumb.S) final foi compilada pelo [script](../fase3/scripts/construir-sonda.sh). O [desmontado](../fase3/saida/sonda-thumb.objdump.txt) contém somente `movw`, `movt`, `eor.w` e `bx lr`; o binário tem 14 bytes. Ela devolve `R0 XOR 0xa1469003` e não acessa periféricos ou armazenamento. O payload checkm8 gerado tem 676 bytes, dentro do limite de 704 bytes da configuração.

Às 22:07:01, `lsusb` ainda mostrava a unidade em modo normal `05ac:12a7`. Nenhuma exploração, reinicialização ou escrita no aparelho havia sido executada. O código de preparação passou por `py_compile`; o teste de execução ARM na unidade ainda dependia de entrar em SecureROM DFU.

<a id="dfu"></a>

## 4. 22:07–22:12 · Testes offline e entrada em DFU sem HDMI

Os [seis testes offline](../fase3/testes/unitarios.py) cobriram payload, MEMC, EXEC, retorno simulado, limites, sonda e recusa de `boot` sem confirmação. Duas constantes esperadas estavam erradas nos próprios testes: o marcador MEMC correto é `cmemcmem`, e o binário da sonda tem o hexadecimal `49f20301caf2461180ea01007047`. As expectativas foram corrigidas após comparação com o código e o desmontado; todos os seis testes passaram na repetição.

O proprietário informou que não havia espaço para conectar HDMI e USB ao mesmo tempo. Kimi K3.1 Pro confirmou que HDMI era desnecessário: toda a transição seria verificada pelo LED e pelo USB. A sequência do assistente Blackb0x foi aplicada sem tela: DOWN+MENU até piscar rapidamente, depois MENU+PLAY/PAUSE. Em 22:12:53, a unidade apareceu como `05ac:1227`, com descritor `CPID:8947 CPRV:00 ... SRTG:[iBoot-1458.2]`.

A primeira leitura PyUSB falhou com `The device has no langid`. O nó estava como `root root`, sem escrita para o usuário. `sudo -n` estava disponível e foi usado somente para acesso USB; os relatórios criados como root foram posteriormente devolvidos a `tarik:tarik`. O descritor e a leitura privilegiada confirmaram novamente CPID/SRTG antes de qualquer payload.

<a id="python-pwn"></a>

## 5. 22:13–22:36 · Tentativas checkm8 em Python 3

Todas as chamadas usaram o carregador com logs incrementais. Nenhuma obteve `PWND:[checkm8]`.

| Início UTC | Resultado e evidência |
|---|---|
| ~22:13 | Timeout de 120 s sem JSON final. Foi criado [registro manual](../fase3/registros/pwn-20261230T221300Z-interrompido.log) para não perder a tentativa. |
| 22:15:40 | `no langid` na fase 2 após preparação do heap. [Log](../fase3/registros/pwn-20261230T221540.log) · [JSON](../fase3/registros/pwn-20261230T221540.json). |
| 22:16:07 | Recusa antes do exploit: unidade em Recovery `05ac:1281`. [Log](../fase3/registros/pwn-20261230T221607.log). |
| 22:17:38 | Timeout de 600 s na transferência assíncrona/abort. [Log incremental](../fase3/registros/pwn-20261230T221738.log). O host passou a usar 100 ms de espera máxima no abort. |
| 22:27:53 | Unidade não reencontrada após o primeiro reset. [Log](../fase3/registros/pwn-20261230T222753.log). |
| 22:32:48 | Sequência completa, retorno a DFU comum, sem PWND. [Log](../fase3/registros/pwn-20261230T223248.log). |
| 22:32:59 | Sem reenumeração após o primeiro reset. [Log](../fase3/registros/pwn-20261230T223259.log). |
| 22:34:10 | Teste de 100 ms causou assert no cancelamento; passou a ser aceito `LIBUSB_ERROR_NOT_FOUND` quando a transferência já terminou. [Log](../fase3/registros/pwn-20261230T223410.log). |
| 22:34:21 | Sem reenumeração após o primeiro reset. [Log](../fase3/registros/pwn-20261230T223421.log). |
| 22:34:58 | Sequência completa e identidade final sem PWND. [Log](../fase3/registros/pwn-20261230T223458.log). |
| 22:35:03 | Sem reenumeração após o primeiro reset. [Log](../fase3/registros/pwn-20261230T223503.log). |
| 22:36:37 | Callback libusb concluído com zero byte e sequência completa, ainda sem PWND. [Log](../fase3/registros/pwn-20261230T223637.log). |

O payload gerado foi comparado com o array Blackb0x: os 676 bytes são idênticos. O overwrite também coincide. O texto Blackb0x declara 678 bytes, mas o array tem 676 úteis; uma variante com dois zeros explícitos foi testada posteriormente, sem sucesso. As tentativas de interpretar `ns_time` como 100 ns ou 100 ms foram descartadas pela implementação `usleep(u_time)` e pela assinatura nativa. O valor específico correto é 100 µs, ou 0,1 ms.

<a id="native-pwn"></a>

## 6. 22:40–22:46 · Tentativas checkm8 em C/libusb

Kimi K3.1 Pro escreveu [checkm8-native.c](../fase3/scripts/checkm8-native.c), somente com o CPID 8947, e o [script de compilação](../fase3/scripts/construir-checkm8-native.sh). A primeira compilação foi recusada por `-Werror` porque o código lia `PAYLOAD_MAX+1` em um buffer de `PAYLOAD_MAX`; a alocação foi corrigida. O `STALL` retornou `-9` (`LIBUSB_ERROR_PIPE`) e os vazamentos `-7` (`LIBUSB_ERROR_TIMEOUT`), confirmando o preparo USB. Uma anotação inicial que dizia esperar `-2` estava errada e foi corrigida.

| Início UTC | Resultado |
|---|---|
| 22:40:32 | Reset `-5`; unidade não reencontrada na fase 2. [Log](../fase3/registros/pwn-native-20261230T224032.log). |
| 22:41:27 | Retornos USB corretos, payload enviado, unidade não reencontrada no final. [Log](../fase3/registros/pwn-native-20261230T224127.log). |
| 22:42:43 | Mesmo resultado, sem PWND e sem reenumeração. [Log](../fase3/registros/pwn-native-20261230T224243.log). |
| 22:44:30 | Mesmo resultado após acrescentar as esperas de 100 µs do Blackb0x. [Log](../fase3/registros/pwn-native-20261230T224430.log). |
| 22:45:56 | Payload de 678 bytes com dois zeros explícitos também sem PWND. [Log](../fase3/registros/pwn-native-20261230T224556.log). |

O host informou `systemd-detect-virt: none`, portanto a limitação de execução em VM não se aplica. A revisão do `checkm8-a5` encontrou suporte somente a 8940/8942/8945 e dependência de Arduino/MAX3421E; ele não oferece uma implementação para o 8947.

<a id="gaster-pwn"></a>

## 7. 22:48–22:59 · Tentativas com gaster

O gaster foi obtido no commit `7fffffff38a1bed1cdc1c5bae0df70f14395129b`, com tarball SHA-256 `6f871c2a84fff3621716653b7bf10e5264a483e67156b665533ff241c12cd436`. A compilação exigiu os diretórios multiarch de OpenSSL e foi registrada no [script](../fase3/scripts/construir-gaster.sh). A primeira execução não mostrou saída porque o stdout em pipe foi armazenado em buffer; `stdbuf` foi acrescentado.

| Início UTC | Parâmetros e resultado |
|---|---|
| 22:48:05 | Timeout de 90 s sem saída capturada. [Log](../fase3/registros/pwn-gaster-20261230T224805.log). |
| 22:50:27 | 5 ms. RESET e SETUP aprovados; sem reenumeração antes de SPRAY. [Log](../fase3/registros/pwn-gaster-20261230T225027.log). |
| 22:53:48 | 1 ms. SETUP não concluiu; unidade foi para Recovery. [Log](../fase3/registros/pwn-gaster-20261230T225348.log). |
| 22:56:09 | 10 ms. RESET e SETUP aprovados; sem reenumeração antes de SPRAY. [Log](../fase3/registros/pwn-gaster-20261230T225609.log). |
| 22:59:10 | 5 ms em outra porta física, mesmo resultado. [Log](../fase3/registros/pwn-gaster-20261230T225910.log). |

`lsusb -t` mostrou `xhci_hcd` nas portas. A mudança de porta não alterou o controlador nem o resultado. O gaster chama `libusb_set_configuration(..., 1)` e tem ajuste de timeouts, mas a unidade continuou desaparecendo após SETUP.

<a id="ipwnder"></a>

## 8. 23:02–23:03 · pwnedDFU específico do Legacy iOS Kit

O binário estático `pwnedDFU` foi obtido do Legacy iOS Kit no commit `46b9fb750538ac942e457b1960da64d807066e34`, com SHA-256 `bbb678c9c2d915ac8dbe949190cdc1442f554ad9f55e35144f0aecda4d2fda5b`. A documentação informa correções para placeholders, cancelamento UaF e reconexão, com sequência dedicada ao `0x8947` de AppleTV3,2. Somente a opção `-p` foi usada; `-d` e `-f` não foram executados.

| Início UTC | Resultado |
|---|---|
| 23:02:45 | As seis fases executaram em cerca de 2 s; espera de 20 s terminou sem PWND. [Log](../fase3/registros/pwn-ipwnder-20261230T230245.log). |
| 23:03:14 | Repetição falhou na reenumeração após o primeiro reset. [Log](../fase3/registros/pwn-ipwnder-20261230T230314.log). |

A ferramenta confirmou `Using exact axi0mX/ipwndfu 0x8947 ... payload (676 bytes)`. A ausência de PWND não foi causada por escolha de outro payload. O binário orientou ciclo de energia para nova tentativa.

<a id="mac"></a>

## 9. 23:04–23:10 · Decisão de continuar no MacBook e preparação IOKit

O proprietário perguntou se um MacBook facilitaria e decidiu continuar nele, pedindo atualização completa do projeto e registro explícito da mudança de host. Kimi K3.1 Pro encerrou as tentativas no Linux. **Nenhuma das 24 tentativas produziu PWND, nenhuma sonda executou e nenhum Linux físico iniciou.** Não houve restore, demote, instalação untethered ou escrita NAND intencional.

A migração usa IOKit para eliminar a diferença de comportamento observada com libusb. Não será aberto o Blackb0x nem usada a opção Install Jailbreak. O [guia macOS](../fase3/macos/README.md) exige Xcode Command Line Tools, mas não Homebrew ou PyUSB.

### Artefatos preparados para o Mac

- [construir-gaster-macos.sh](../fase3/scripts/construir-gaster-macos.sh): compila o gaster com IOKit.
- [a1469-loader.c](../fase3/scripts/a1469-loader.c): loader nativo com `probe` e `boot`, MEMC, releitura e EXEC.
- [construir-loader-macos.sh](../fase3/scripts/construir-loader-macos.sh): liga o loader ao `lilirecovery` no commit `c1632c255cf602fa5949de9eedae41b65f9e621a`.
- [preparar-macos.sh](../fase3/scripts/preparar-macos.sh) e [verificar-macos.sh](../fase3/scripts/verificar-macos.sh): compilação e conferência sem abrir a unidade.
- [carregador.py](../fase3/scripts/carregador.py): seleciona IOKit no Darwin e mantém o formato `.log` + `.json`.

O submódulo `lilirecovery` não vinha no tarball do bootkit; seu commit foi identificado na árvore Git e obtido com SHA-256 `ffb6a33687c1ce4a4a6adad59d11d321f599676187fed8ff50b0847bba34a671`.

A revisão estática do loader encontrou `memcmp(code, returned, sizeof(code))`, que media o ponteiro em vez do buffer. Foi corrigido para `sizeof(returned)`. A compilação `-fsyntax-only` terminou sem erros após a correção, restando apenas os avisos já característicos das constantes multichar e do cabeçalho upstream. **A compilação e a execução IOKit ainda não ocorreram no Mac e não são apresentadas como validação física.**

O próximo marco continua sendo `PWND`, seguido da sonda. Só depois será usado o bundle r2. O sistema Apple permanece instalado e a continuação está explicitamente designada para o **MacBook do proprietário**.

<a id="validacao"></a>

## 10. 23:10–23:12 · Pacote macOS e validação acumulada

O [empacotador](../fase3/scripts/pacote-macos.py) reuniu fontes, documentação, registros, sonda e bundle, excluindo `pwnedDFU` x86_64, `checkm8-native` e o gaster compilado para Linux. A primeira extração detectou um hash divergente porque a saída do empacotador havia sido acrescentada ao log depois do cálculo do manifesto. Uma segunda autorreferência, do `.zip.sha256` anterior, também foi corrigida. Na versão final, a extração e todos os hashes do `MANIFESTO.sha256` foram aprovados.

| Item | Resultado |
|---|---|
| Pacote | [AppleTV-A1469-fase3-macos.zip](../fase3/saida/AppleTV-A1469-fase3-macos.zip) |
| Integridade | Conferir o arquivo externo `AppleTV-A1469-fase3-macos.zip.sha256` e o `MANIFESTO.sha256` interno |
| Conteúdo | Fontes, documentação, registros, sonda e bundle; sem binários x86_64 |
| Verificação | [validacao-local-01.log](../fase3/registros/validacao-local-01.log) e [validacao-acumulada-01.log](../fase3/registros/validacao-acumulada-01.log) |

Os seis testes offline, `py_compile`, `bash -n` e `-fsyntax-only` foram concluídos. A validação acumulada executou `fase2/testes/verificar.py`, os testes de evidências e o empacotamento de ensaio com 447 arquivos e 849 links internos. A primeira entrega continua preservada em 113 arquivos. Nenhum desses resultados substitui a compilação e o ensaio IOKit pendentes no MacBook.
