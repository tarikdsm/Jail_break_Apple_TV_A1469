# Apple TV A1469 · Diário da segunda rodada

**30 de dezembro de 2026 · Horários em UTC**

[Relatório do projeto](../00-RELATORIO.md) · [Primeiro diário, desde as 18:57:34](DIARIO.md) · [Pesquisa inicial](PESQUISA.md) · [Reprodução da primeira entrega](REPRODUCAO.md) · [Reprodução da segunda rodada](../fase2/README.md)

## O que foi comprovado

**Na Apple TV física**, a conexão USB permitiu consultar o hardware e reler os cinco arquivos enviados na primeira rodada. A unidade permaneceu com o sistema Apple `12H1006`. A equipe não instalou nem iniciou Linux no aparelho e não retirou componentes do sistema original. A [última conferência física](#releituras) distingue o arquivo na unidade das imagens novas compiladas no servidor.

**No servidor**, a equipe compilou os perfis [J33iAP](../fase2/saida/j33i/SHA256SUMS) e [bancada](../fase2/saida/bancada/SHA256SUMS) do Linux ARM 7.3.11. O QEMU executou ambos com placas virtuais. Houve correções comprovadas na [consulta de estado da Ethernet](#ethtool), na [recuperação da fila após perda de notificações](#recuperacao-fila) e no [tratamento de falha do watchdog](#wdt-par). A [revisão do suporte Linux](REVISAO-LINUX.md) delimita quais partes do hardware a bancada representa.

**Para uma instalação física**, continua faltando uma etapa de partida compatível com a J33iAP que aceite a imagem e respeite as verificações de assinatura. As [vias oficiais](VIAS-OFICIAIS.md) e as [alternativas de uso](ALTERNATIVAS.md) documentam os caminhos examinados. A execução no QEMU começa pelo carregamento direto de um kernel no ambiente virtual e não testa a sequência de partida da Apple.

## Índice cronológico

| Horário UTC | Etapa |
|---|---|
| 19:30:39 | [Comprovação da entrega anterior](#entrega-anterior). |
| 19:41:04–19:47:56 | [Instruções do usuário para continuar o projeto](#pedido). |
| 19:48:05 | [Organização do trabalho em paralelo](#escopo). |
| 19:48:11 | [Requisitos oficiais da Apple](#oficiais). |
| 19:48:19 | [Suporte do Linux original e das adaptações](#linux). |
| 19:48:21 | [Periféricos e relógios lidos da Apple TV](#placa). |
| 19:50:07 | [Separação dos perfis de compilação](#perfis). |
| 19:51:00 | [Catálogos de atualização e limites do Configurator](#catalogos). |
| 19:52:10 | [Preparação e primeira falha do QEMU local](#qemu). |
| 19:54:07 | [Alterações de Ethernet e USB](#drivers). |
| 19:54:38 | [Resultado da pesquisa e das pré-compilações](#previas). |
| 19:54:48 | [Desenvolvimento de um modelo parcial da placa para o QEMU](#modelo). |
| 19:56:11 | [Revisão da configuração do emulador e teste do compilador](#qemu-segunda). |
| 19:57:01 | [Testes KUnit e compilação com os novos drivers](#kunit). |
| 19:57:28 | [Testes do modelo sem Linux](#qtest). |
| 19:57:32 | [Construções concluídas e placa de teste registrada no QEMU](#resultados-build). |
| 19:58:25 | [Primeiras quatro partidas no QEMU e pesquisa complementar](#primeiras-partidas). |
| 19:59:23 | [Ampliação da bancada e desenvolvimento do teste de USB](#usb-bancada). |
| 20:00:50 | [Conferência de propriedades da placa física](#conferencia-fisica). |
| 20:01:39 | [Segunda versão da placa simulada com Ethernet](#modelo-rede). |
| 20:02:07 | [Conclusão do teste de 185 segundos do contador de tempo](#wdt-longo). |
| 20:02:48 | [Instrumentação da volta do relógio de 32 bits](#wdt-amostras). |
| 20:03:11 | [Primeiras falhas do teste de Ethernet com Linux](#falhas-link). |
| 20:03:12 | [Quatro verificações do segundo modelo sem Linux](#qtest-rede). |
| 20:03:31 | [Correção do driver e repetição do teste de enlace](#ethtool). |
| 20:04:12 | [Transferência de 1.024 quadros pelo S5L-FE virtual](#quadros-ethernet). |
| 20:05:26 | [Novos testes da PHY USB e dos modos de vídeo](#video-usb). |
| 20:05:56 | [Falha da medição longa e correção da interpretação dos contadores](#wdt-correcao). |
| 20:06:05 | [Pesquisa de aplicativos autorizados e uso por AirPlay](#alternativas). |
| 20:06:38 | [Terceira versão da J33i virtual e hipótese de falha na fila](#modelo-tres). |
| 20:06:48 | [Preparação das rajadas e erro de compilação](#rajada). |
| 20:06:58 | [Revisão do suporte nos repositórios de seis projetos](#repositorios). |
| 20:07:41 | [Reprodução da falha de conclusão de transmissão](#rajada-falha). |
| 20:07:50 | [Seis provas isoladas da versão 3 com QTest](#qtest-tres). |
| 20:08:06 | [Correção da recuperação da fila pelo driver](#recuperacao-fila). |
| 20:08:21 | [Falha de edição e correção do registro do watchdog](#registro-wdt). |
| 20:09:47 | [Validação da inicialização normal dos dois perfis](#registro-normal). |
| 20:10:03 | [Reconstrução independente das imagens Linux](#reconstrucao). |
| 20:10:06 | [Repetições de Ethernet, SSH e VExpress, revisão dos patches](#regressao-normal). |
| 20:10:50 | [Resultado do watchdog com tempo compensado](#tempo-compensado). |
| 20:10:55 | [Primeira falha da compilação com avisos ampliados](#avisos). |
| 20:11:07 | [Releituras do aparelho e integridade da primeira rodada](#releituras). |
| 20:11:46 | [Conferência da separação dos perfis e nova revisão de estilo](#separacao). |
| 20:12:14 | [Revisão da propriedade booleana do DTB de teste](#booleana). |
| 20:12:55 | [Resultados de 185 segundos com e sem registro de watchdog](#wdt-par). |
| 20:13:44 | [Primeira reconstrução concluída e inconsistência no DTB virtual](#reconstrucao-um). |
| 20:14:05 | [Correção do DTB de laboratório e segunda reconstrução](#reconstrucao-dois). |
| 20:14:48 | [Reconstrução isolada do QEMU](#qemu-reconstrucao). |
| 20:15:22 | [Inventário dos registros e conferência ainda sem a nova prova de WDT](#inventario). |
| 20:17:14 | [Execução de 185 segundos com o DTB corrigido](#wdt-final). |
| 20:17:42 | [Guia de reprodução e validação dos sete cenários](#sete-provas). |
| 20:18:31 | [Segunda reconstrução limpa dos kernels](#conferencia-final-kernel). |
| 20:18:32 | [Preparação da entrega acumulada](#pacote). |
| 20:18:33 | [Primeira falha e repetição do empacotamento em pasta temporária](#zip-previo). |
| 20:18:51 | [Resultado do QEMU reconstruído](#qemu-limpo). |
| 20:19:25 | [Controles positivos, falhas simuladas e console sem rede](#controles-finais). |
| Fechamento | [Conferência do pacote final e situação da unidade](#fechamento). |

Pesquisas, leituras do aparelho e compilações se sobrepuseram. O índice indica o início de cada atividade. Os horários dos comandos sem log individual são aproximações comunicadas pela equipe. Os trechos de Bash pressupõem o diretório raiz do projeto.

<a id="entrega-anterior"></a>

## 1. 19:30:39 · Validação final da primeira entrega

A primeira rodada terminou com duas montagens idênticas do arquivo `entrega/AppleTV-A1469-2026-12-30.zip`. O ZIP final contém 114 arquivos, incluindo `MANIFESTO.sha256`, e 70 registros. A verificação dos documentos contabilizou 248 links internos, inclusive as âncoras. A extração passou nas 20 verificações de [evidências](../testes/evidencias.py) e nos nove testes de [operações simuladas](../testes/operacoes.py).

| Referência preservada | Valor |
|---|---|
| Tamanho do ZIP | 10.108.573 bytes |
| SHA-256 do ZIP | `5f51afc82d41a54984abf86f36be5bc94191068ceea0a3170240fe71e311a471` |
| Manifesto externo da primeira entrega | `entrega/SHA256SUMS` |
| SHA-256 da `zImage` inicial | `b5445b34de60eb964d201dc2efaa238bd883a6e902ac29efd3a000b54387018c` |

As duas montagens e os resultados da extração final foram informados pelo responsável pela execução. O [ensaio de extração da edição preliminar](../registros/ensaio-entrega.log) ocorreu às 19:29:30–19:29:35, antes da revisão de encerramento e da montagem final. Os registros dos dois momentos têm escopos diferentes.

### O que estava comprovado ao retomar o trabalho

| Local | Evidência disponível | Limite da conclusão |
|---|---|---|
| Apple TV física | O [diagnóstico após a partida](../registros/aparelho-20261230T191626Z.json) identificou `AppleTV3,2`, placa `J33iAP`, chip `0x8947`, software Apple `8.4.4 / 12H1006` e sessão de confiança. | Os 15 intervalos de registradores e 12 conjuntos de interrupções descrevem a placa. A leitura não testa os drivers Linux nela. |
| Armazenamento da unidade | A [releitura pelo serviço AFC](../registros/afc-20261230T191628Z.json) confirmou cinco arquivos e 9.884.830 bytes em `/Linux-A1469` após o ciclo de alimentação. A [última consulta](../registros/estado-final.log) voltou a conferir os tamanhos. | O conteúdo persistiu como arquivos de dados. A unidade continuou com o sistema Apple. |
| Servidor | A [reconstrução do Linux 7.3.11 ARMv7](../registros/reconstrucao-20261230T192141Z.log) reproduziu os cinco artefatos e o manifesto da primeira entrega. | O perfil inicial usa RAM e desativa o armazenamento NAND. |
| Máquina virtual | A mesma imagem iniciou em uma placa ARM VExpress emulada, com [SSH](../registros/teste-20261230-192650.txt) e em [teste isolado por console](../registros/teste-20261230-192932.txt). | O modelo virtual usa outra árvore de hardware e outros periféricos. Não houve partida comprovada de Linux na J33iAP. |

<a id="pedido"></a>

## 2. 19:41:04–19:47:56 · Instruções do usuário e escopo da continuação

**19:41:04.** O usuário reafirmou que é proprietário da Apple TV A1469 e quer substituir o sistema operacional. O assistente explicou o limite relativo a contornar verificações de assinatura. A investigação concentrou-se nas possibilidades de inicialização que mantêm essas verificações.

**19:46:52.** O usuário solicitou coordenação do trabalho em paralelo, registro de todas as tentativas e um relatório dos requisitos e limites se a instalação não fosse obtida. Este segundo diário mantém a cronologia das tentativas, inclusive falhas, mudanças de método e comprovações. O primeiro diário e o ZIP anterior ficam preservados.

**19:47:56.** O usuário especificou o trabalho autorizado para esta etapa.

> Continue trabalhando na pesquisa, nos drivers, na compilação do kernel e em alternativas de inicialização que não exijam esse contorno.

As mensagens e seus horários vêm do histórico da sessão comunicado pelo responsável pela execução. Continua em vigor a instrução das [19:23:11](DIARIO.md#preservacao) de só remover o sistema Apple depois de instalar o substituto com sucesso. O usuário dispensa backup do conteúdo antigo. A meta é iniciar Linux na unidade real e comprovar a partida sem o computador antes de retirar qualquer componente necessário à inicialização.

<a id="escopo"></a>

## 3. 19:48 · Organização da segunda rodada

O trabalho foi separado em perguntas verificáveis. Uma etapa pode produzir evidência útil mesmo que outra permaneça bloqueada.

| Frente | Pergunta | Evidência procurada |
|---|---|---|
| Pesquisa e partida | Existe um caminho de inicialização para esta revisão e este sistema que respeite a verificação de assinaturas? | Documentação ou demonstração atribuível à J33iAP, com identificação dos pré-requisitos, do código que efetivamente executa e da dependência de um computador. |
| Drivers | O suporte Linux compilado corresponde aos dispositivos presentes e à configuração necessária? | Descrição da placa, seleção efetiva de drivers, constatação de dependências e resultados dos testes possíveis. |
| Compilação e teste | Quais artefatos são gerados e em qual placa foram testados? | Versões, parâmetros, registros de compilação, hashes e resultados separados da unidade física e da emulação. |
| Instalação | O novo sistema inicia fisicamente e volta a funcionar depois de desligar e religar a unidade? | Leitura da identificação da placa, versão do kernel e execução de comandos no aparelho, seguidas de uma partida autônoma comprovada. |

**19:48:05–19:48:14.** A conferência documental abriu o ZIP anterior em modo de leitura, recalculou o SHA-256, contou as entradas, os registros e os links internos e comparou o primeiro diário com a cópia arquivada. As contagens e o hash conferiram. As duas cópias de `DIARIO.md` eram idênticas. Essa conferência não acessou o aparelho.

Na pasta original do projeto, a validação do ZIP anterior usa o manifesto da primeira entrega.

```bash
(cd entrega && sha256sum -c SHA256SUMS)
```

<a id="oficiais"></a>

## 4. 19:48:11–19:50:43 · Pesquisa em paralelo sobre as opções oficiais

**19:48:11–19:48:14.** A frente que investigou as interfaces oficiais começou pelos resultados da [pesquisa inicial](PESQUISA.md) e pelo [último estado da primeira rodada](../registros/estado-final.log). Essa frente trabalhou com documentos, sem se comunicar com a Apple TV.

**19:48:21–19:48:36.** A documentação da Apple confirmou a [identidade do A1469 e a porta micro-USB de serviço](https://support.apple.com/pt-br/101605), o [efeito da restauração de fábrica](https://support.apple.com/pt-br/108897) e a [ausência de App Store](https://support.apple.com/pt-br/102348) nessa geração. A consulta aos [requisitos do Apple Configurator](https://support.apple.com/pt-br/guide/apple-configurator-mac/cadbf9a73b/mac) encontrou, para a terceira geração, suporte limitado à instalação de perfis de configuração. A instalação de um perfil não seleciona um novo kernel.

**19:48:42–19:49:10.** A pesquisa comparou guias gerais de segurança da Apple e procurou uma referência histórica do iOS 6. O buscador localizou um PDF e a página de suporte identificada pelo número `100500`, mas a primeira tentativa de abrir ambos pelo buscador falhou.

**19:49:14.** Os dois endereços oficiais responderam com HTTP 200 na consulta direta por HTTPS. Isso confirmou a disponibilidade dos documentos. O conteúdo de cada um ainda precisava ser examinado para distinguir os modelos e as versões a que se referia.

**19:49:25–19:49:33.** A equipe usou `pdftotext` em memória para consultar a [página 36 do *iOS 6 Education Deployment Guide* de 2013](https://www.apple.com/au/education/docs/ios_6_education_deployment_guide.pdf#page=36) e leu em inglês o [artigo Apple 100500](https://support.apple.com/en-us/100500). Esses documentos permitem confrontar as opções de configuração da época com as apresentadas pelos produtos atuais.

**19:49:39–19:49:51.** Foram examinadas tabelas de gerenciamento de dispositivos móveis (MDM), o escopo de certificados e as políticas para extensões. A possibilidade de administrar um equipamento, confiar em um certificado ou instalar um perfil precisa ser distinguida da autorização para iniciar outro sistema operacional.

**19:49:56–19:50:14.** A pesquisa conferiu Apple Developer, o programa empresarial, assinatura de aplicativos e a apresentação do tvOS em hardware A8 em 2015. Um endereço antigo da documentação de provisionamento devolveu HTTP 404. A equipe encontrou o novo endereço seguindo o índice oficial. A Apple TV da bancada pertence à geração anterior, com A5.

**19:50:19–19:50:26.** A busca pelo identificador `12H1006` no material da Apple não localizou um guia específico para essa compilação. Tabelas de terceiros concordavam no identificador, mas divergiam na numeração interna. A identificação adotada continua sendo a lida diretamente na unidade, `8.4.4 / 12H1006`.

**19:50:31–19:50:43.** A frente de pesquisa verificou o alcance da assinatura local documentada para Macs com Secure Enclave. A tabela da Apple indica esse componente na família Apple TV a partir da Apple TV HD. Por isso, a descrição de um mecanismo disponível em um Mac não estabelece uma via equivalente no A1469.

<a id="linux"></a>

## 5. 19:48:19–19:51:49 · Revisão paralela do suporte Linux

Os fatos desta seção foram relatados pela frente de [revisão do suporte Linux](REVISAO-LINUX.md). Ela examinou arquivos do servidor e fontes públicas, sem comunicação USB ou recompilação própria nesse intervalo.

**19:48:19–19:48:45.** A revisão levantou as dependências entre a árvore de dispositivos, a função USB composta `g_cdc`, os relógios dos controladores OTG e Ethernet, a saída HDMI por meio do I²C2 e a lógica de `/init` do sistema em RAM.

**19:49:01–19:49:09.** A busca por suporte pré-existente examinou referências de placas ARM, U-Boot, barebox, Linux e QEMU. O objetivo era distinguir suporte específico à J33iAP de suporte geral à arquitetura ARMv7.

**19:49:17–19:49:30.** A equipe verificou o hash do arquivo original [Linux 7.3.11](https://cdn.kernel.org/pub/linux/kernel/v7.x/linux-7.3.11.tar.xz) e examinou em memória 24.136 arquivos selecionados antes das alterações do Velliangiri.

| Parte da árvore original consultada | Arquivos |
|---|---:|
| Descrições de hardware ARM de 32 bits | 2.882 |
| Outros arquivos em `arch/arm` | 1.350 |
| Especificações de propriedades da árvore de dispositivos | 5.716 |
| Drivers comuns selecionados | 14.188 |
| **Total** | **24.136** |

Não houve ocorrências dos termos `j33iap`, `s5l8947`, `apple,s5l8940x`, `apple,aic1`, `CONFIG_ARCH_APPLE_S5L`, `CONFIG_S5L_FE` ou `CONFIG_DRM_S5L8947X` nessa seleção. A busca não cobre todos os arquivos da versão Linux nem todas as grafias possíveis. A análise reforçou a necessidade de distinguir o Linux original do conjunto de drivers específicos acrescentado pelo projeto.

**19:49:24–19:49:37.** A pesquisa por código no GitHub também não trouxe resultados para uma referência conhecida do próprio codetiger, usada como controle positivo. Por isso, a ausência de resultados no buscador não serviu como evidência de ausência de suporte. A equipe passou a abrir os arquivos por caminho, inclusive `Makefile`, `Kconfig`, a documentação do Orchard e os arquivos DTS.

**19:49:56–19:50:05.** A leitura dirigida do código do driver da PHY USB confirmou que a ausência do seletor preserva a configuração `OPHYCLK`. A rotina de detecção do dispositivo ainda solicita a referência do relógio de host de índice 32 mesmo com o controlador EHCI desabilitado. Essa dependência precisa ser considerada ao configurar a árvore para um perfil USB periférico.

**19:50:16–19:50:54.** A busca de `OPHYCLK` no GitHub encontrou uma implementação para a família A5 no repositório de rzxvx. O caminho moderno em `devices/a5/` não existia na revisão antiga da J33i. A busca por commit não devolveu resultados. A alternativa foi listar a árvore Git da [revisão `d48217c` do ramo J33i](https://github.com/evnchn-agentic/Project-Cascadia/tree/d48217cf9e77fd46feee04465b2a45e7964a61a6) e consultar os arquivos diretamente por seus caminhos.

**19:51:01–19:51:35.** O código específico da J33i documentava a seleção de relógio 1 e a interface Ethernet RMII. A equipe confrontou essa indicação com as referências da Microchip para o LAN8742A, da SMSC para o LAN8742 e LAN8742i e do driver de PHY do Linux. A revisão distinguiu uma ficha da mesma família da identificação exata do componente na unidade.

**19:51:43–19:51:49.** As árvores de hardware do Cascadia e do Velliangiri foram comparadas quanto aos seletores do relógio de DMA e aos números de interrupção USB. Os dois DTs e o diagnóstico físico concordavam quanto à IRQ 11 do dispositivo USB, apesar de números diferentes em parte da documentação. No caso do CDMA, a referência do Cascadia corresponde ao índice 28, também sugerido pela hipótese da leitura da tabela PMGR, enquanto o Velliangiri usa 85. O responsável pela compilação foi avisado das divergências. O perfil mínimo deixou o CDMA desativado.

<a id="placa"></a>

## 6. 19:48:21–19:49:36 · Leitura ampliada dos periféricos da Apple TV

**19:48:21.** O responsável pela execução conferiu o estado do servidor, o SHA-256 do ZIP anterior e a enumeração normal `05ac:12a7` da Apple TV. Entre 19:48:27 e 19:48:34, revisou a descrição da placa no DTS, a configuração efetiva do kernel, a árvore de relógios, o controlador de rede, a unidade de gerenciamento de energia (PMU), a camada física USB e o terminal `ttyGS0`.

**19:48:52.** A [consulta de periféricos](../fase2/registros/consulta-perifericos.log) confirmou o ZIP anterior, USB normal `05ac:12a7`, produto `AppleTV3,2`, placa `J33iAP`, compilação Apple `12H1006` e confiança ativa. A leitura usou `idevicediagnostics ioreg IODeviceTree` pelo servidor já pareado. Apenas os campos selecionados foram preservados, sem arquivar a árvore completa. Os horários desta seção se sobrepõem à pesquisa documental da seção 4.

| Subsistema | O que a árvore da unidade informou |
|---|---|
| Barramento e interrupções | `arm-io` mapeia a faixa local iniciada em zero para `0x30000000`, tamanho `0x10000000`. Há controladores AIC, GPIO, gerenciamento de energia, watchdog e DMA central. As interrupções do DMA vão de 51 a 92. |
| Serial e I²C | Cinco UARTs com IRQs de 21 a 25, barramentos I²C 0 e 2 com IRQs 18 e 20, e PMU identificada como `d1815` sob o primeiro barramento. |
| USB | O complexo contém descrições de OHCI, EHCI e do controlador de dispositivo, com interrupções 13, 12 e 11, respectivamente. A existência desses nós não demonstra que a porta externa opere como host. |
| Ethernet | Controlador compatível com a família S5L8947X, IRQ 27 e transceptor `smsc8742`. A árvore identifica os componentes mesmo sem executar os drivers Linux. |
| Vídeo e áudio | `rgbout` informa as interrupções 44 e 45, e `hdmi` indica 46 e 47. O ramo HDMI inclui uma descrição principal de áudio e quatro nós numerados de 0 a 3. |

**19:49:09–19:49:10.** A [consulta dos relógios](../fase2/registros/consulta-relogios.log) registrou tamanhos e valores de propriedades de PMGR, Ethernet, PHY Ethernet, USB, PHY USB, PMU, HDMI, RGB e UART1. O campo `device-clocks` do gerenciador de energia ocupava 4.136 bytes. Os dados de habilitação de relógios e os identificadores foram anotados separadamente. O resultado descreve as propriedades publicadas pelo sistema Apple, sem medir frequências elétricas ou acionar controladores.

**19:49:27.** A [análise dos índices](../fase2/registros/indices-relogios.log) encontrou valores declarados de 56 e 128 em `device-clocks-min` e `device-clocks-max`. A primeira tentativa de inferir a largura dos registros a partir desses limites não funcionou. A rotina procurou os nomes de UART0, UART1, I²C0, Ethernet e HDMI e examinou divisores possíveis para o comprimento da tabela. Os nomes das duas UARTs apareciam a 44 bytes de distância. O resultado também preservou as propriedades de ajuste da PHY USB, a seleção de referência `ref-clock-sel=3` e as descrições de reinicialização dos controladores Ethernet e USB. Ler uma propriedade de reinicialização não significa reiniciar o dispositivo.

**19:49:36.** A [segunda leitura dos índices](../fase2/registros/indices-relogios-02.log) sustentou uma hipótese de 94 registros de 44 bytes em `device-clocks`. A interpretação testada lê o identificador lógico no byte 3, a posição dos controles de habilitação dos relógios a partir do byte 12 e o nome a partir do byte 28, com contagem iniciada em zero. Para as entradas simples examinadas de UART, I²C, USB e Ethernet, o índice Linux correspondia à posição do controle menos dois. A concordância nesses exemplos não estabelece a regra para todos os periféricos.

**Decisão sobre DMA central.** O nó Apple do CDMA não ofereceu um `clock-gates` direto para comprovar o valor 85 usado na descrição Linux. A equipe optou por desativar esse controlador opcional no perfil de diagnóstico enquanto a correspondência permanecesse sem confirmação. O número de interrupções conferido para o CDMA na primeira rodada não resolve a questão do relógio. As operações físicas desta etapa limitaram-se à leitura.

<a id="perfis"></a>

## 7. 19:50–19:51 · Separação dos perfis de compilação

O plano passou a prever duas compilações isoladas com as fontes da série 7.3.11. Um perfil de bancada incluiria o controlador virtual USB `dummy_hcd` para testar o sistema sem conectar a placa real. O perfil destinado à Apple TV excluiria o controlador de teste. A separação permite identificar qual código foi executado em ambiente simulado e quais funções ainda precisam de confirmação no A1469.

**19:50:07–19:50:38.** O responsável pela execução examinou o driver Fast Ethernet da placa em conjunto com a documentação do kernel sobre [drivers de rede](https://docs.kernel.org/networking/driver.html), [NAPI](https://docs.kernel.org/networking/napi.html) e [operações DMA](https://docs.kernel.org/core-api/dma-api-howto.html). A revisão incluiu o tratamento de pacotes em interrupções e os dados compartilhados entre CPU e controlador. O uso de DMA pelo controlador de rede precisa ser distinguido do bloco CDMA central desativado na seção 5.

**19:51:19.** O [script de construção da segunda rodada](../fase2/scripts/construir.sh) iniciou os perfis [bancada](../fase2/registros/build-bancada-20261230T195119Z.log) e [j33i](../fase2/registros/build-j33i-20261230T195119Z.log) em paralelo com seis tarefas de compilação por perfil. A preparação conferiu os cinco arquivos de referência da primeira entrega, os 61 pacotes, a revisão `51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d` do Velliangiri e o arquivo `linux-7.3.11.tar.xz`.

| Arquivo de configuração | Decisão nesta primeira passagem |
|---|---|
| [Fragmento comum](../fase2/config/comum.config) | Otimizar tamanho, retirar informações de depuração DWARF e desativar CDMA, acesso de usuário a I²C e GPIO, entradas HID e outros drivers USB dispensáveis. A configuração mantém a proteção ARM PAN e o sistema em RAM do perfil anterior. |
| [Complemento da placa](../fase2/config/placa.dtsi) | Desabilitar o nó CDMA, retirar o endereço Ethernet de exemplo e as propriedades de alimentação e sinalização do rádio HSIC. Deixar UART1 para o controle remoto e desativar as UARTs de teste. O complemento da primeira rodada já desativava UART2 e os dois controladores NAND. |
| [Bancada](../fase2/config/bancada.config) | Usar o sufixo `-a1469-lab`, habilitar `dummy_hcd`, os drivers USB de host CDC ACM e CDC Ethernet, espaços de nomes de rede e a infraestrutura KUnit. |
| [J33iAP](../fase2/config/j33i.config) | Usar o sufixo `-a1469-r2` e excluir o controlador USB de simulação, os drivers CDC do lado host e KUnit. As funções USB periféricas de console e rede permanecem no perfil físico. |

O script usa uma pasta separada por perfil em `.trabalho/fase2/`, com objetos e arquivos de saída independentes. O bloqueio por `flock` impede duas construções simultâneas do mesmo perfil. Os scripts básicos e o perfil da primeira rodada são copiados para a área de compilação antes dos ajustes. O gerador da raiz em RAM usa permissões padrão `0022` nessa cópia e inclui só a parte pública da credencial de diagnóstico. A primeira conferência das opções passou para os dois perfis.

Os comandos abaixo correspondem às duas construções. Na sessão original, foram iniciados separadamente para trabalhar em paralelo.

```bash
JOBS=6 ./fase2/scripts/construir.sh bancada
JOBS=6 ./fase2/scripts/construir.sh j33i
```

**19:51:27.** A frente de revisão do Linux comparou a [ficha do transceptor LAN8742A da Microchip](https://www.microchip.com/en-us/product/lan8742a), a referência SMSC e o driver específico da J33i no Cascadia. O responsável pela execução decidiu corrigir o modo de ligação Ethernet de `mii` para `rmii` na compilação seguinte. Os primeiros perfis já estavam em compilação quando foi tomada a decisão.

**Decisão sobre a referência USB.** A propriedade Apple `ref-clock-sel` lida no diagnóstico vale 3. A outra implementação para a J33i observou 1 em contexto de registro de hardware. A equivalência entre as codificações não estava demonstrada. Por isso o perfil não passou o valor 3 diretamente para a propriedade Linux `apple,ref-clock-sel` e manteve a seleção de entrada da PHY.

<a id="catalogos"></a>

## 8. 19:51:00–19:53:38 · Consultas aos catálogos de atualizações

**19:51:00–19:51:12.** Em paralelo à preparação dos dois kernels, a frente de pesquisa conferiu o alcance do programa MFi, dos aparelhos de pesquisa da Apple e da virtualização para Mac. As opções verificadas para um iPhone de pesquisa e para Mac não estabelecem suporte à inicialização da J33iAP. A equipe localizou também o serviço público de metadados de atualizações da Apple, identificado como Apple Software Lookup Service ou GDMF.

**19:51:22–19:51:27.** A primeira conexão HTTPS ao serviço falhou antes da transferência dos dados. A raiz necessária não estava no conjunto confiável da instalação Python/Ubuntu usada na consulta. A tentativa de abrir o catálogo pela ferramenta de pesquisa também não o disponibilizou.

**19:51:32–19:51:40.** A equipe localizou a infraestrutura pública de certificados da Apple e uma lista do Suporte Apple com os SHA-256 de três certificados raiz. A validação foi feita com os dados publicados pela própria Apple.

**19:51:50–19:51:51.** Com os certificados conferidos e um contexto TLS isolado para essa consulta, a solicitação retornou HTTP 200. Permaneceram ativas a validação do certificado do serviço e a conferência do nome do servidor. Não se alterou o conjunto de confiança do sistema.

| Dado da resposta naquele momento | Resultado |
|---|---|
| JSON recebido | 80.685 bytes |
| Itens ligados à família Apple TV em `PublicAssetSets` | 4 |
| Itens ligados à família Apple TV em `AssetSets` | 16 |
| Modelo mais antigo de Apple TV representado nos itens encontrados | `AppleTV5,3` |
| Ocorrências de `AppleTV3,2`, `AppleTV3,1` ou `12H1006` | Nenhuma |

O resultado descreve a cobertura daquele catálogo de gerenciamento no momento da consulta. Ele não permite concluir que a restauração oficial esteja indisponível para a terceira geração.

**19:52:08–19:52:13.** A pesquisa identificou catálogos de metadados da Apple usados pelo MESU e pelo iTunes. Foram examinadas somente as informações dos índices públicos, sem baixar firmware nem consultar autorização de assinatura de uma imagem.

| Hora UTC | Catálogo consultado | Resultado |
|---|---|---|
| 19:52:24–19:52:25 | MESU específico para TV | 38 itens. Nenhum indicava `AppleTV3,2`. |
| 19:52:25–19:52:26 | iTunes | Três compilações para o modelo, uma delas `12H1006`. A numeração de versão variava entre campos. |
| 19:52:30–19:52:32 | MESU geral | 2.532 itens. Os 12 itens associados a `AppleTV3,2` informavam `8.4.4 / 12H1006`. |

A comparação dos índices explica por que a pesquisa inicial em GDMF e no MESU específico para TV precisava ser ampliada. O MESU geral confirmou o par de versão e compilação obtido na unidade. Os dados de catálogo identificam software da Apple e não demonstram uma via de instalação de Linux.

**19:52:55–19:52:57.** Uma segunda leitura dos metadados dos dois catálogos MESU e do iTunes obteve os mesmos três SHA-256. O MESU TV indicava somente `AppleTV5,3` e `AppleTV6,2`. No MESU geral, a compilação `12H1006` aparecia atribuída à Apple Inc. com pré-requisitos de atualização diferentes entre os itens.

**19:53:03–19:53:38.** A revisão de documentação incluiu o manual Apple de 2012, página 9 sobre micro-USB e página 32 sobre restauração. A recuperação por iPhone encontrada nas fontes é limitada à Apple TV HD ou posterior. Também foram comparados o alcance das políticas de inicialização do Mac e do NetBoot, os procedimentos com imagens IPSW, as restrições por modelo do Configurator e os comandos MDM de atualização de dispositivos supervisionados. Uma instrução genérica para equipamentos gerenciados não demonstra disponibilidade na terceira geração.

<a id="qemu"></a>

## 9. 19:52:10–19:53:37 · Preparação local do código do QEMU

**19:52:10–19:52:12.** A frente de revisão do Linux consultou a documentação da arquitetura ARM e do [U-Boot para as plataformas Apple suportadas](https://docs.u-boot.org/en/latest/board/apple/m1.html). Começou então a estudar o controlador de interrupções AIC1, o temporizador WDT e o gerenciador de relógios PMGR. O objetivo era representar parte desses periféricos em QEMU para testar a interação com os drivers Linux. A proposta de placa parcial não inclui a sequência de inicialização Apple.

Enquanto as duas construções do kernel avançavam, o [preparador do QEMU](../fase2/scripts/fonte-qemu.py) separou o código do emulador e as ferramentas de desenvolvimento em `.trabalho/fase2/qemu/`. A [primeira execução](../fase2/registros/qemu-fonte-01.log) registrou a validação do [índice assinado do Ubuntu Noble](https://archive.ubuntu.com/ubuntu/dists/noble/InRelease) por `gpgv`, a conferência do SHA-256 do índice de fontes e a obtenção de `qemu_8.2.2+ds.orig.tar.xz` com o hash indicado naquele índice. A versão lida na árvore de fontes foi 8.2.2.

O outro ramo da preparação fixou as versões e os resumos de [19 pacotes de desenvolvimento](../fase2/config/qemu-pacotes.tsv), incluindo Ninja, Meson, GLib, Pixman, libfdt e libslirp. Os arquivos foram conferidos individualmente e extraídos no projeto, sem instalação global. A árvore de fontes ficou disponível às 19:52:49. O QEMU usado nos testes da primeira rodada vinha dos pacotes binários da distribuição.

**19:53:18–19:53:37.** A [primeira configuração do emulador](../fase2/registros/emulador-20261230T195318Z.log) pelo [script de compilação](../fase2/scripts/compilar-emulador.sh) selecionou `arm-softmmu`, tradução de instruções TCG, bibliotecas FDT e Pixman e construção sem downloads adicionais. Foram identificados Python 3.12.3, Meson 1.3.2, Ninja 1.11.1, GLib 2.80.0, Pixman 0.42.2 e zlib 1.3. O Meson interrompeu a preparação por falta do arquivo `edk2-aarch64-code.fd.bz2` citado por `pc-bios/meson.build`. A falha ocorreu antes de compilar o executável desse emulador.

**19:53:35.** Em paralelo, foi concluída a [revisão documental do suporte Linux](REVISAO-LINUX.md), com as contagens do arquivo-fonte original, os vínculos de hardware dos drivers e a identificação dos testes que podem ser realizados sem a Apple TV.

<a id="drivers"></a>

## 10. 19:54:07 · Mudanças preparadas para os drivers e a placa

O [complemento do DTS](../fase2/config/placa.dtsi) passou a definir `phy-mode = "rmii"` no controlador Ethernet. A mudança acompanha a documentação da família do transceptor e o código específico da J33i. O registro da alteração no servidor não permite concluir que a Ethernet já negociou enlace com o novo driver na unidade.

O [patch de Ethernet](../fase2/config/0100-ethernet.patch) foi preparado para a cópia de trabalho do driver `s5l_fe.c`. Os objetivos foram os seguintes.

| Trecho do driver | Alteração preparada |
|---|---|
| Anéis de descritores | Reunir a lógica de avanço circular e explicitar as leituras e escritas dos campos de estado compartilhados com o controlador. |
| Transmissão | Coordenar parada e retomada da fila com a atualização dos índices sob o mesmo bloqueio. Usar o preenchimento Ethernet do kernel, contabilizar falhas e registrar o horário do pacote antes de entregá-lo ao dispositivo. |
| Recepção | Conferir os limites de comprimento e os indicadores de erro, descontar o campo de verificação do quadro e calcular a contagem de bytes pelo comprimento recebido. |
| Falta de memória na recepção | Manter o mapeamento DMA anterior até haver substituto. Em caso de falha, devolver o descritor ao controlador com o buffer original e registrar o descarte. |
| Alimentação do PHY | Distinguir um regulador opcional ausente de uma falha na obtenção de uma alimentação especificada pela placa. |
| Testes | Incluir o código de teste somente em configurações com KUnit. A configuração da J33iAP exclui KUnit. |

O [patch da camada física USB](../fase2/config/0101-phy-usb.patch) passou a propagar erros de mapeamento dos recursos de memória do complexo USB e do registro `PCGCCTL` do DWC2 quando declarados pela placa. A alteração evita prosseguir como se recursos requisitados e indisponíveis fossem opcionais. A descrição se refere ao código preparado para as compilações seguintes. Os testes no hardware físico continuam sendo uma etapa separada.

<a id="previas"></a>

## 11. 19:54:38–19:54:46 · Parecer sobre a inicialização e primeiras imagens da rodada

**19:54:38–19:54:43.** O [relatório sobre as vias oficiais](VIAS-OFICIAIS.md) reuniu os requisitos por modelo, as alternativas examinadas e os quatro SHA-256 dos catálogos. Na revisão do documento foram conferidos os 45 links públicos e os quatro caminhos locais, a estrutura das tabelas e a correspondência dos hashes com cada resposta. O relatório não encontrou uma via pública reproduzível para iniciar Linux em uma A1469 de fábrica preservando as verificações de assinatura. A conclusão se restringe às opções pesquisadas.

**19:54:44–19:54:46.** As pré-compilações que haviam começado às 19:51:19 terminaram com código zero. Cada uma comparou o CPIO com o conteúdo incorporado ao kernel e conferiu os quatro itens do manifesto daquele perfil. Nessa primeira passagem os arquivos de configuração já haviam sido preparados antes das mudanças da seção 10.

| Perfil | Fim UTC | Bytes da `zImage` | SHA-256 da `zImage` na primeira passagem |
|---|---|---:|---|
| [j33i](../fase2/registros/build-j33i-20261230T195119Z.log) | 19:54:44 | 4.584.424 | `e445a578a28d015ec4b36809906b707a6ca136b4f745e01bdea35290196d4fbd` |
| [bancada](../fase2/registros/build-bancada-20261230T195119Z.log) | 19:54:46 | 4.628.400 | `db15c9ff6ee196dc6d3b8e537de74d30c5c18aa7da0307845ed95b2e49ad6e0b` |

As duas saídas tinham o mesmo DTB da J33iAP, com 11.078 bytes, e o mesmo DTB VExpress, com 13.957 bytes. Os hashes desta tabela vieram dos manifestos lidos logo após a construção. As pastas de saída por perfil podem receber imagens novas nas execuções seguintes.

O histórico das opções está preservado no [configurador J33iAP](../fase2/registros/build-j33i-20261230T195119Z-configurar.log), [Kconfig J33iAP](../fase2/registros/build-j33i-20261230T195119Z-kconfig.log), [configurador da bancada](../fase2/registros/build-bancada-20261230T195119Z-configurar.log) e [Kconfig da bancada](../fase2/registros/build-bancada-20261230T195119Z-kconfig.log). A finalização da compilação não demonstra inicialização em qualquer uma das placas.

<a id="modelo"></a>

## 12. 19:54:48–19:56:59 · Implementação inicial de uma placa parcial em QEMU

A frente de Linux preparou o [modelo virtual original `j33i-lab`](../fase2/emulador/v1/j33i-lab.c) para QEMU 8.2.2. A implementação inicial ocorreu entre 19:54:48 e 19:56:45. Às 19:56:59, o comentário sobre a opção de compilação do controlador de cache foi corrigido para `CONFIG_PL310`. O responsável pela execução ficou encarregado de compilar o emulador com esse modelo e verificar seu funcionamento.

| Componente do modelo | Função e limite |
|---|---|
| Cortex-A9 com uma CPU | Executar o código ARMv7 de teste no QEMU. |
| Controlador AIC1 e temporizador | Exercitar entrega de interrupções, contador de tempo e eventos programados pelo kernel. A temporização é sintética. |
| WDT e PMGR | Fornecer comportamento de temporizador e habilitação de relógios para os drivers examinados. A transição de estado dos relógios é simulada. |
| L2X0 | Representar o controlador de cache previsto pelo código de inicialização. |
| Console PL011 e registradores de observação | Permitir leitura de mensagens e contadores da bancada sem depender de um cabo da Apple TV. São instrumentos de teste. |

O código é um modelo parcial orientado aos drivers. Não inclui firmware Apple, armazenamento da unidade ou uma reprodução da sequência de partida de fábrica. O ponto de comparação é o comportamento do kernel diante desses dispositivos simulados. Na VExpress, o núcleo usa outro controlador de interrupções e outros temporizadores.

<a id="qemu-segunda"></a>

## 13. 19:56:11–19:56:30 · Nova configuração do emulador e revisão das alternativas

**19:56:11.** Foram preservados em separado os manifestos completos das duas pré-compilações, [J33iAP](../fase2/registros/prebuild-j33i.sha256) e [bancada](../fase2/registros/prebuild-bancada.sha256). Os arquivos identificam as duas imagens da seção 11 mesmo quando a pasta de saída do respectivo perfil recebe outra construção.

**19:56:15.** O arquivo-fonte do QEMU distribuído pelo Ubuntu com o sufixo `+ds` não incluía as imagens de firmware EDK2 que o Meson tentava descompactar. A configuração local já excluía a instalação dessas imagens. O [script de compilação](../fase2/scripts/compilar-emulador.sh) passou a condicionar a descompactação opcional em `pc-bios/meson.build` à opção `install_blobs`. A [segunda execução do QEMU](../fase2/registros/emulador-20261230T195615Z.log) superou o ponto em que a primeira havia parado e iniciou a compilação dos objetos.

**19:56:26.** O compilador cruzado `arm-linux-gnueabihf-gcc` conseguiu compilar um programa C mínimo com `stdio.h`, função `main` e opções `-Os -s -static`. Esse teste local serve para verificar a disponibilidade dos cabeçalhos e da ligação estática ARM no servidor.

**19:56:30.** Foi solicitada à frente de pesquisa oficial uma segunda avaliação independente de aplicativos autorizados capazes de executar uma máquina virtual e de outras alternativas locais. Uma VM executada dentro do sistema Apple, se disponível, seria uma opção de uso distinta da substituição do sistema e da partida nativa do aparelho.

<a id="kunit"></a>

## 14. 19:57:01–19:57:12 · Testes de Ethernet e segunda compilação dos perfis

**19:57:01.** A [suíte KUnit de Ethernet](../fase2/testes/ethernet-kunit.inc) foi separada do código de produção e incluída somente na compilação de bancada. A suíte `s5l-fe-a1469` contém cinco casos.

1. Avançar um índice até o fim do anel e verificar o retorno à primeira posição.
2. Verificar o cálculo do comprimento dos quadros e a rejeição de estados inválidos.
3. Simular a falha de reposição de um buffer e conferir se o descritor pode voltar ao controlador.
4. Simular a reposição bem-sucedida e verificar a separação entre o buffer anterior e o novo.
5. Usar um endereço sintético e memória local para conferir a disposição dos valores nos registradores do controlador Ethernet.

Esses testes exercitam a lógica do driver. Os substitutos usados para identificar buffers não requisitam operações DMA reais. A suíte não mede velocidade, recepção elétrica, estabilidade do transceptor ou desempenho da rede física.

**19:57:12.** Foram atualizados o [processo inicial](../fase2/sistema/init), o [serviço de rede](../fase2/sistema/iniciar-rede) e o [diagnóstico](../fase2/sistema/diagnostico). O modelo parcial se identifica como `J33i laboratorio QEMU`, imprime `LAB_J33I_EMULADA` e abre o terminal `ttyAMA0` sem iniciar o serviço de rede. O perfil da unidade física continua exigindo a identificação `S5L8947X j33iap` e prevê o console USB `ttyGS0`. Para um modelo desconhecido, o processo inicial não oferece acesso remoto. O diagnóstico passou a incluir fontes de relógio, eventos de tempo, estados de interfaces, drivers associados e interrupções.

As novas construções de [bancada](../fase2/registros/build-bancada-20261230T195712Z.log) e [J33iAP](../fase2/registros/build-j33i-20261230T195712Z.log) começaram nesse mesmo segundo. Os dois registros confirmam a aplicação dos patches de Ethernet e de PHY USB antes da compilação. Os scripts voltaram a conferir o arquivo do Linux, a revisão do Velliangiri, os pacotes de desenvolvimento e a integridade dos arquivos da primeira rodada.

<a id="qtest"></a>

## 15. 19:57:28–19:59:13 · Verificação independente do emulador com QTest

**19:57:28–19:59:10.** O coordenador autorizou um teste separado do modelo em um subprocesso. A partir de 19:57:34 a frente de Linux consultou os protocolos QTest e QMP e os dispositivos PL011 e L2X0 do QEMU 8.2.2 local. Entre 19:59:07 e 19:59:10, criou o [programa de verificação do modelo](../fase2/testes/qtest.py) e retirou uma linha residual antes da execução.

**19:59:13.** A primeira execução por `python3 -B fase2/testes/qtest.py` enviou 1.299 comandos e passou em 839 verificações de oito grupos. O [relatório estruturado](../fase2/registros/qtest-20261230T195913225539Z.json) identifica o código, o executável e o [registro completo dos comandos e respostas](../fase2/registros/qtest-20261230T195913225539Z.log) por hash.

| Grupo | Verificação do modelo |
|---|---|
| Memória e cache | Mapa de memória da placa simulada e controlador de cache. |
| PMGR | 128 controles de habilitação de relógios. |
| Temporizador | Evento programado para 1 ms de tempo virtual. |
| Interrupções | Estímulo por software das 192 linhas do AIC. |
| Serial | Interrupção externa 21 acionada pela PL011. |
| Contadores | Retorno a zero do contador de 32 bits a 24 MHz após 178,956970667 s de tempo virtual. |
| Reinício | Evento `guest-reset` pelo watchdog, segundo o monitor QMP. |
| Desligamento | Evento `guest-shutdown` por meio de `syscon`, segundo o monitor QMP. |

A linha de interrupção da CPU apresentou dez transições para o nível ativo e dez de retorno. O programa avançou o relógio virtual sem esperar quase três minutos no servidor. Essa prova examina o funcionamento interno do modelo sem carregar o Linux. Sua utilidade é detectar falhas de emulação separadamente das falhas dos drivers. A fidelidade às características elétricas e temporais da unidade real permanece sem comprovação.

<a id="resultados-build"></a>

## 16. 19:57:32–19:57:47 · Resultado da construção dos kernels e do QEMU

**19:57:32.** A [compilação da base do QEMU](../fase2/registros/emulador-20261230T195615Z.log) completou as 1.778 tarefas do Ninja e o executável local informou a versão 8.2.2. A partir de 19:57:34, uma [nova execução do script](../fase2/registros/emulador-20261230T195734Z.log) integrou o modelo parcial à lista de máquinas ARM.

**19:57:36.** A segunda construção dos dois kernels terminou com código zero. Os dois perfis recompilaram o objeto da PHY USB, o driver Ethernet e o DTB da placa, além de incorporar os arquivos novos da raiz em RAM. Os hashes de `kernel.config` por perfil e da árvore virtual VExpress continuaram iguais aos da primeira passagem. O DTB da J33iAP passou de 11.078 para 11.082 bytes, com o mesmo conteúdo entre os perfis.

| Perfil | Dados da configuração | Bytes da `zImage` | SHA-256 nesta construção |
|---|---|---:|---|
| J33iAP | [Configuração](../fase2/registros/build-j33i-20261230T195712Z-configurar.log), [Kconfig](../fase2/registros/build-j33i-20261230T195712Z-kconfig.log) | 4.583.528 | `dc8c89f60f45f793e5c66392a94da69001c91011e65cf966241d7814b5ab053c` |
| Bancada | [Configuração](../fase2/registros/build-bancada-20261230T195712Z-configurar.log), [Kconfig](../fase2/registros/build-bancada-20261230T195712Z-kconfig.log) | 4.633.304 | `c42fa9158d87b95d800f057c450f3263b01e0094dde61067fa1c86e371cfb701` |

**19:57:41.** Na segunda compilação bem-sucedida do QEMU, a construção do objeto `hw_arm_j33i-lab.c.o` e a ligação do executável foram concluídas. A consulta `-machine help` listou `j33i-lab` como placa ARM sintética de teste. Isso comprova que o binário registrou a máquina. Os ensaios de execução são registrados separadamente.

**19:57:47.** O [gerador de árvore da bancada](../fase2/scripts/arvore-lab.sh) comparou os DTBs da placa física produzidos pelos dois perfis e trabalhou sobre uma cópia. O primeiro [DTB de laboratório](../fase2/saida/virtual/j33i-lab.dtb) tinha 10.626 bytes e SHA-256 `1aed538f74f3dde2c57f4d4bc3ed2baf8bc98fddd12ebb5ccb4255d863ef7f5c`. O [manifesto da árvore virtual](../fase2/saida/virtual/SHA256SUMS) acompanha a versão corrente.

O modelo passou a se chamar `J33i laboratorio QEMU`. Nessa primeira descrição, os dispositivos ativos no barramento principal foram reduzidos ao controlador de interrupções, temporizador, controlador de relógios e porta serial de teste. As zonas térmicas e o framebuffer foram removidos da cópia. A porta serial da bancada usa PL011, IRQ 21 e console `ttyAMA0`. A faixa de memória de 496 MiB da descrição J33iAP foi preservada. Essas alterações são exclusivas da emulação.

<a id="primeiras-partidas"></a>

## 17. 19:58:25–19:59:05 · Quatro partidas com dois kernels e duas máquinas virtuais

O [programa de ensaio](../fase2/testes/maquinas.py) controla os consoles, verifica o modelo, a versão do Linux e a arquitetura `armv7l`, lê o estado do kernel antes e depois da sequência e confere a ausência de dispositivos de memória flash `/dev/mtd0` e `/dev/nand0`. Cada relatório JSON identifica a imagem, a árvore de dispositivos, o executável QEMU e o registro do console por SHA-256. As duas VMs de cada par compartilham a mesma imagem de kernel. Cada máquina recebe um DTB diferente.

| Início | Máquina e perfil | Até o prompt | Duração total | Registros |
|---|---|---:|---:|---|
| 19:58:25 | J33i simulada, bancada | 2,405 s | 5,077 s | [Console](../fase2/registros/boot-j33i-lab-bancada-20261230T195825.042371Z.log) · [Relatório](../fase2/registros/boot-j33i-lab-bancada-20261230T195825.042371Z.json) |
| 19:58:25 | VExpress, bancada | 2,605 s | 5,276 s | [Console](../fase2/registros/boot-vexpress-a9-bancada-20261230T195825.042469Z.log) · [Relatório](../fase2/registros/boot-vexpress-a9-bancada-20261230T195825.042469Z.json) |
| 19:58:59 | VExpress, perfil J33iAP | 2,605 s | 5,377 s | [Console](../fase2/registros/boot-vexpress-a9-j33i-20261230T195859.306864Z.log) · [Relatório](../fase2/registros/boot-vexpress-a9-j33i-20261230T195859.306864Z.json) |
| 19:58:59 | J33i simulada, perfil J33iAP | 2,404 s | 5,778 s | [Console](../fase2/registros/boot-j33i-lab-j33i-20261230T195859.307324Z.log) · [Relatório](../fase2/registros/boot-j33i-lab-j33i-20261230T195859.307324Z.json) |

**19:58:25–19:58:30.** Ambas as máquinas iniciaram o kernel `7.3.11-a1469-lab` e passaram nos cinco testes KUnit de Ethernet, sem casos ignorados. O valor `262144` de `/proc/sys/kernel/tainted` corresponde a `TAINT_TEST`, esperado no perfil com testes internos. Na J33i simulada, o Linux registrou o AIC1 com 192 interrupções e o watchdog a 24 MHz. Selecionou `apple-aic1-time` como fonte de tempo e `apple-aic1-timer` para programar eventos.

O monitor do QEMU, pelo protocolo HMP, permitiu observar o modelo sem consumir as interrupções. Na primeira passagem, os eventos de temporizador atendidos cresceram de 283 para 318, os de hardware de 2 para 3 e os da UART de 2 para 3. O contador do watchdog passou de 21.906.343 para 72.456.780. Houve quatro mudanças acumuladas no controle de relógios do PMGR nas duas leituras e nenhuma interrupção pendente nesses instantes.

**19:58:28.** Durante os ensaios, a resposta da pesquisa adicional de aplicativos autorizados para virtualização foi interrompida por um filtro de risco. A equipe não recebeu um segundo relatório dessa investigação. O [parecer sobre vias oficiais](VIAS-OFICIAIS.md) já estava concluído. O coordenador assumiu a consulta complementar à documentação pública de aplicativos e do AirPlay.

**19:58:59–19:59:05.** O segundo par iniciou o kernel `7.3.11-a1469-r2`, com `tainted=0` e sem executar KUnit. O programa passou a registrar o tempo observado no servidor e o valor de `/proc/uptime` antes e depois de uma espera de dois segundos. Nas duas VMs o intervalo observado no servidor foi de 2,105 s e o do Linux convidado foi de 2,01 s. Na J33i simulada, a sequência solicitou ao PMGR virtual os níveis 212.500, 425.000 e 850.000 kHz por meio do governador `userspace`, leu cada valor e restaurou `ondemand`. Isso testa a interface de controle. Não houve medição das frequências físicas do processador.

Os quatro processos do QEMU terminaram com código zero. A J33i virtual encerrou a sessão por solicitação de reinício e a VExpress por desligamento. O exercício de tráfego USB estava desativado nos quatro ensaios. Nenhuma dessas ordens foi enviada à Apple TV.

Após construir os dois perfis e o emulador, os comandos equivalentes para esses ensaios são os seguintes. Usá-los em uma revisão posterior testa a versão corrente do modelo e os artefatos presentes na pasta de saída. As versões empregadas em cada execução histórica são identificadas nos relatórios individuais.

```bash
./fase2/scripts/arvore-lab.sh
python3 -B fase2/testes/maquinas.py j33i-lab bancada
python3 -B fase2/testes/maquinas.py vexpress-a9 bancada
python3 -B fase2/testes/maquinas.py vexpress-a9 j33i
python3 -B fase2/testes/maquinas.py j33i-lab j33i --frequencias
```

**19:58:59.** Outra instância da J33i simulada, iniciada junto com o segundo par, selecionou `apple-wdt-24m` como fonte de tempo. O intervalo programado foi de 185 s para observar pelo menos uma volta do contador de 32 bits. A execução longa foi contabilizada separadamente das quatro acima.

**19:59:04.** O coordenador voltou a consultar a [página da Apple sobre aplicativos](https://support.apple.com/pt-br/102348). A ausência de App Store na terceira geração limita a obtenção de um aplicativo de virtualização por essa via.

<a id="usb-bancada"></a>

## 18. 19:59:23–20:00:36 · Preparação de rede simulada e prova do enlace USB em memória

**19:59:23–19:59:32.** O coordenador pediu à frente de Linux uma extensão da placa para testar o controlador Fast Ethernet S5L-FE. A tarefa foi recebida às 19:59:25. A partir de 19:59:32, o agente leu o código de `s5l_fe.c` na compilação da bancada e o driver Linux do LAN8742. O plano previa a opção de teste `fe-loopback=on` com o tráfego de retorno inteiramente dentro da máquina virtual, sem usar a rede do servidor.

**20:00:04–20:00:09.** Outra frente criou o [teste de USB em espaço de usuário](../fase2/testes/enlace.c) para o perfil de bancada. A primeira ligação dinâmica não encontrou `libc.so.6`, `libc_nonshared.a` e `ld-linux-armhf.so.3`. O teste anterior com um programa estático, às 19:56:26, não usara esse caminho de ligação. O [registro da repetição do erro e da correção](../fase2/registros/ligacao-enlace.log) mostra o código 1 sem o diretório raiz do ambiente ARM e o código 0 após incluir `--sysroot` apontando para a pasta local dos pacotes de compilação cruzada. A análise do executável confirmou as dependências dinâmicas `libc.so.6` e `ld-linux-armhf.so.3`.

**20:00:09.** Foram preservados os manifestos da compilação de 19:57:36 para os perfis [bancada](../fase2/registros/kernel-bancada-195736.sha256) e [J33iAP](../fase2/registros/kernel-j33i-195736.sha256). Os hashes permitem identificar a geração exata que executou os primeiros testes mesmo depois de atualizar as saídas.

**20:00:14–20:00:30.** O [script de compilação](../fase2/scripts/construir.sh) passou a gerar `sistema/teste-enlace` com `arm-linux-gnueabihf-gcc`, `--sysroot`, `-Wall -Wextra -Werror -Os -s` apenas para o perfil de bancada. A [nova construção](../fase2/registros/build-bancada-20261230T200014Z.log) começou na passagem de 20:00:14 para 20:00:15. O utilitário foi identificado como um executável ARM EABI5 de 32 bits com ligação dinâmica. A [configuração](../fase2/registros/build-bancada-20261230T200014Z-configurar.log) e as [opções do kernel](../fase2/registros/build-bancada-20261230T200014Z-kconfig.log) foram registradas. A nova imagem cresceu 3.256 bytes, chegando a 4.636.560 bytes, SHA-256 `7f283997f8975985929cf66f205c01d87d1f40bdc427531f37613ef447cf7a2d`. Os dois DTBs e o arquivo de configuração mantiveram seus hashes.

O teste exige a versão de laboratório, o nome de uma das duas máquinas virtuais admitidas e os dispositivos gerados por `dummy_hcd` e `dummy_udc`. A parte serial faz quatro passagens em cada sentido por onze tamanhos de mensagem entre 1 e 1.472 bytes. A parte de rede coloca as interfaces em dois espaços de nomes distintos, associa cada socket à interface correspondente e compara os dados recebidos com padrões conhecidos. Essa separação impede que o Linux entregue as mensagens localmente sem passar pelas duas interfaces virtuais. O programa confere também o remetente, o tamanho das mensagens, os contadores de pacotes e o término do processo filho.

**20:00:29.** A frente de Linux arquivou o [código do primeiro modelo](../fase2/emulador/v1/j33i-lab.c). O comando de cópia emitiu um aviso de que a opção `cp -n` não é portável. A conferência por SHA-256 confirmou que as duas cópias correspondiam ao código do ensaio QTest das 19:59:13.

**20:00:30–20:00:36.** No primeiro ensaio com `--usb --frequencias`, o [console da J33i virtual](../fase2/registros/boot-j33i-lab-bancada-20261230T200030.268748Z.log) registrou aprovação dos cinco testes KUnit, identificação dos dois lados do USB simulado e aprovação das duas interfaces. O [relatório](../fase2/registros/boot-j33i-lab-bancada-20261230T200030.268748Z.json) registra 2,405 s até o console, 6,281 s no total e saída zero.

| Função exercitada na VM | Operações por sentido | Carga útil por sentido | Confirmação |
|---|---:|---:|---|
| Serial CDC ACM | 44 transferências | 17.996 bytes | Comparação byte a byte entre `ttyGS0` e `ttyACM0`. |
| Ethernet USB CDC ECM | 88 datagramas UDP | 35.992 bytes | Dois espaços de nomes, 89 pacotes recebidos e 89 transmitidos segundo os contadores da interface observada. |

O exercício passou pelos controladores USB virtuais do próprio Linux. A porta micro-USB, a PHY, o controlador OTG e o driver Fast Ethernet do hardware A1469 ainda precisam de verificação na unidade física.

A repetição do ensaio de USB em bancada usa `python3 -B fase2/testes/maquinas.py j33i-lab bancada --usb --frequencias`.

<a id="conferencia-fisica"></a>

## 19. 20:00:50–20:01:34 · Nova consulta de propriedades da Apple TV

O [registro da segunda consulta à placa](../fase2/registros/consulta-placa-02.log) identificou a conexão USB normal `05ac:12a7` a 480 Mb/s, o produto `AppleTV3,2` e a compilação Apple `12H1006`. A taxa informada pelo USB é a velocidade de sinalização negociada. Não foi realizado um teste de vazão nesse registro.

Foram revistos os valores da função de reinicialização da PHY Ethernet e suas interrupções, os parâmetros da PHY USB em modo dispositivo e em modo host, a PMU no barramento I²C0, o controlador Ethernet, o dispositivo USB, o MCU e os blocos de vídeo RGB e HDMI. A referência USB voltou a apresentar `ref-clock-sel=3`. A tabela `device-clocks` manteve seus 4.136 bytes. As listas de interrupções registradas incluem a linha 27 do controlador Ethernet e a 11 do controlador USB em modo dispositivo. A coleta limitou-se a consultar a descrição publicada pelo sistema Apple em execução.

**20:01:33–20:01:34.** A primeira execução do [programa de conferência entre as árvores da Apple e do Linux](../fase2/scripts/conferir-placa.py) concluiu sem erro. O [relatório da unidade física](../fase2/registros/placa-20261230T200133Z.json) registra o cliente `ideviceinfo 1.4.0`, o sistema da Apple e os hashes do kernel de destino e do seu DTB armazenados **no servidor**. O programa não transferiu imagens para a unidade. O perfil comparado é o `j33i` da construção de 19:57:36.

| Propriedade comparada | Resultado e limites |
|---|---|
| Controladores | Correspondência da primeira faixa de registradores de 15 blocos. As interrupções de 12 deles coincidiram nas comparações previstas. AIC, PMGR e PHY USB não fazem parte dessas 12 comparações. |
| Processador e tempo | Uma CPU Cortex-A9, 850 MHz declarados e base de tempo de 24 MHz. |
| Relógios | A hipótese dos 94 registros de 44 bytes resultou em 17 correspondências de índice. A diferença de dois índices decorre de contar palavras de quatro bytes a partir de `0xf101008` no DTB, com a outra base em `0xf101000`. |
| USB | Os três valores `uotgtune1-device=0x349`, `uotgtune2-device=0x6ff3` e `usbhostset-en-incrx=0xe0` coincidiram. A segunda faixa da PHY correspondeu ao complexo USB. O Linux foi configurado como periférico e sem impor a seleção de referência. |
| Ethernet e energia | A árvore Apple indica `ethphy,smsc8742`. A descrição Linux pressupõe RMII e endereço MDIO zero. A PMU tem endereço I²C `0x74`. A linha 109 coincide, com campos de configuração 1 e 8 nas diferentes representações. A descrição Apple declara IRQ 107 da PHY e o suporte Linux usa consulta periódica. Permanecem sem confirmação elétrica a polaridade e a codificação de interrupções e reinicialização. |
| Vídeo | As duas subfaixas de RGB e as nove de HDMI estavam contidas nas janelas do Linux, algumas maiores. A árvore Apple lista IRQs 44, **45**, 46 e 47. A Linux lista 44, 46 e 47. A interrupção 45 está ausente no DTB de destino. O escalonador de vídeo ficou fora da comparação. |
| Armazenamento e DMA central | Os dois controladores NAND e o CDMA aparecem desabilitados na configuração de destino. O relógio do CDMA permanece fora da comparação. |

Das 17 comparações de relógio, 13 têm o identificador declarado diretamente no bloco correspondente da árvore Apple. Os índices Linux observados foram 60–64 para UART0–4, 68 e 70 para I²C0 e I²C2, 79 para Ethernet, 31 e 32 para USB, 20 e 25 para RGB e 80 para HDMI. Os quatro restantes foram inferidos da tabela para `UPERF` (30), `USB-REG0` (36) e duas entradas de `HPERF-RT` (15 e 21). Uma comparação estática pode passar mesmo com diferenças conhecidas fora dos critérios do programa, como a IRQ 45. Nenhum desses resultados comprova imagem na televisão ou tráfego Ethernet no aparelho.

<a id="modelo-rede"></a>

## 20. 20:01:39–20:02:10 · Segunda versão da J33i virtual com controlador Ethernet

**20:01:39–20:01:51.** A frente de Linux criou a [implementação de Ethernet da bancada](../fase2/emulador/v2/s5l-fe-lab.c) e seu [cabeçalho](../fase2/emulador/v2/s5l-fe-lab.h). A [placa virtual modificada](../fase2/emulador/v2/j33i-lab.c) passou a ter a opção `fe-loopback=on`, desativada por padrão e definida ao criar a máquina. O código representa o subconjunto de registradores e operações usado pelos drivers Linux S5L-FE e SMSC.

A interface usa anéis de 128 descritores de 32 bytes com um único buffer por operação. O modelo responde às operações de gerenciamento MDIO, representa o transceptor com endereço zero e informa ao Linux uma negociação de 100 Mb/s em modo duplex completo. Trata-se de um valor imposto pelo modelo. Cada operação de transferência tem de apontar para a RAM da máquina convidada. Os dados retornam dentro do modelo sem servidor de rede, conexão a uma interface externa ou tráfego recebido da rede local.

**20:02:03–20:02:10.** O [script de compilação do QEMU](../fase2/scripts/compilar-emulador.sh) passou a incorporar os dois componentes. O [registro da nova construção](../fase2/registros/emulador-20261230T200203Z.log) mostra os objetos de `s5l-fe-lab.c` e `j33i-lab.c`, a ligação do executável 8.2.2 e o reconhecimento do nome `j33i-lab`. A presença do modelo no executável ainda precisava ser seguida por testes funcionais.

<a id="wdt-longo"></a>

## 21. 20:02:07 · Resultado do ensaio longo iniciado às 19:58:59

**Revisão posterior.** A [repetição com amostras intermediárias](#wdt-correcao) demonstrou que a inferência de uma volta natural nessa primeira execução não era válida. O resultado original foi conservado para documentar a evolução do teste.

A execução do perfil `j33i` na **primeira versão da J33i simulada** terminou com código zero após 188,306 s. O [console](../fase2/registros/boot-j33i-lab-j33i-20261230T195859.308786Z.log) e o [relatório das medições](../fase2/registros/boot-j33i-lab-j33i-20261230T195859.308786Z.json) documentam a escolha de `apple-wdt-24m` para a contagem de tempo e uma espera programada de 185 s. O teste estava em andamento quando começou a construção da segunda versão do emulador.

| Leitura | Valor inicial | Valor final | Intervalo calculado |
|---|---:|---:|---:|
| Tempo de atividade do Linux convidado | 1,28 s | 186,29 s | 185,01 s |
| Contador WDT a 24 MHz, lido pelo monitor | 23.740.319 | 146.920.783 | 184,08949 s, admitindo uma volta |
| Relógio do servidor durante a espera | — | — | 185,136 s |

O programa inferiu uma volta do contador a partir do intervalo do convidado e das duas leituras de 32 bits. O intervalo foi calculado por `(2³² + 146920783 − 23740319) ÷ 24000000`. A diferença para o intervalo medido no servidor foi de 1,04651 s, dentro da tolerância de 2 s do ensaio. Essa execução não coletou amostras intermediárias imediatamente antes e depois do retorno a zero. Às 20:02:16, a revisão documental sinalizou a diferença e sugeriu observar essa transição diretamente em uma repetição. Os tempos referem-se à máquina virtual.

<a id="wdt-amostras"></a>

## 22. 20:02:48 · Medição direta dos relógios da máquina virtual

O [programa de ensaio do Linux](../fase2/testes/maquinas.py) recebeu uma revisão para comparar três valores durante a espera. Ele lê o watchdog diretamente, o contador AIC de 64 bits e a cópia do watchdog na área de observação do modelo. A análise da resposta de HMP passou a isolar as linhas de dados por endereço. O coordenador iniciou a repetição longa às 20:02:48. O comando equivalente é `python3 -B fase2/testes/maquinas.py j33i-lab j33i --wdt --duracao 185`.

O procedimento passou a recolher amostras no início, ao longo da espera e no fim. O intervalo nominal entre amostras regulares é de 5 s e cai para 0,35 s nos dez segundos anteriores ao limite do contador. A cada par de amostras sucessivas, o programa calcula o avanço módulo 2³² e conta um retorno a zero se o valor seguinte é inferior ao anterior. Os critérios então introduzidos limitam a diferença do WDT para o intervalo do servidor a 0,4 s e para o AIC a 0,03 s. A duração pedida determina o número mínimo de voltas a observar.

<a id="falhas-link"></a>

## 23. 20:03:11–20:03:24 · Primeiras tentativas de ler o estado do enlace no Linux convidado

**20:03:11.** O [gerador de DTB de laboratório](../fase2/scripts/arvore-lab.sh) preservou o DTB virtual anterior e criou uma segunda variante, [j33i-lab-fe.dtb](../fase2/saida/virtual/j33i-lab-fe.dtb), com 10.675 bytes e SHA-256 `91277baa0f2f068c3f2b36a0a8e25aa48fb0c41b465802b63332f2698a9abc32`. Essa cópia habilita o controlador Ethernet e retira a dependência da alimentação da PHY fornecida pela PMU física, ausente na simulação. A configuração preserva as descrições de relógio e de MDIO e identifica o caminho da rede como retorno interno.

A opção `--ethernet` foi adicionada aos ensaios da máquina `j33i-lab`. O programa solicita o segundo DTB, ativa o retorno interno no modelo e acompanha o início, a ativação, o fechamento e a reabertura da interface de rede. O perfil usado nas duas primeiras partidas foi `j33i`, com kernel `7.3.11-a1469-r2`.

| Início | Observação e motivo de interrupção | Evidência |
|---|---|---|
| 20:03:11 | A interface `eth0` foi criada e ativada. O driver SMSC identificou a PHY Microchip LAN8742 em modo de consulta periódica. O controlador anunciou enlace a 100 Mb/s em duplex completo. A verificação agrupada dos atributos em `sysfs` falhou sem detalhar qual leitura falhara. Não apareceu o marcador `APROVADO_LINK_100_FULL`. | [Console](../fase2/registros/boot-j33i-lab-j33i-20261230T200311.387383Z.log) · [Relatório](../fase2/registros/boot-j33i-lab-j33i-20261230T200311.387383Z.json) |
| 20:03:20 | A repetição substituiu a impressão agrupada pela leitura de cada arquivo de estado, com nome e erro visíveis. O atributo `carrier` devolveu 1. As leituras de `speed` e `duplex` devolveram `Invalid argument`. O programa voltou a sinalizar a falta do marcador do enlace. | [Console](../fase2/registros/boot-j33i-lab-j33i-20261230T200320.601735Z.log) · [Relatório](../fase2/registros/boot-j33i-lab-j33i-20261230T200320.601735Z.json) |

A detecção do enlace pelo driver e a leitura dos parâmetros por `sysfs` são verificações diferentes. Nos dois casos a rotina encerrou o processo do QEMU após a falha do comando de inspeção. Não houve desconexão ou reinício da Apple TV.

<a id="qtest-rede"></a>

## 24. 20:03:12–20:03:21 · Exercícios do segundo modelo com e sem rede

**20:03:12.** O [programa QTest](../fase2/testes/qtest.py) ganhou as opções `--fe-loopback` e `--ram-mib`. A frente de Linux usou primeiro o padrão de 512 MiB e depois 496 MiB, capacidade indicada na árvore usada na J33i virtual. O comando-base para as quatro execuções foi `python3 -B fase2/testes/qtest.py`. Todas terminaram com código zero na primeira passagem.

| Hora | Opções adicionais | Grupos | Comandos | Verificações | Evidências |
|---|---|---:|---:|---:|---|
| 20:03:16 | Nenhuma | 8 | 1.300 | 840 | [Registro](../fase2/registros/qtest-20261230T200316405447Z.log) · [Relatório](../fase2/registros/qtest-20261230T200316405447Z.json) |
| 20:03:16 | `--fe-loopback` | 11 | 2.344 | 1.377 | [Registro](../fase2/registros/qtest-20261230T200316572056Z.log) · [Relatório](../fase2/registros/qtest-20261230T200316572056Z.json) |
| 20:03:21 | `--ram-mib 496` | 8 | 1.300 | 840 | [Registro](../fase2/registros/qtest-20261230T200321584968Z.log) · [Relatório](../fase2/registros/qtest-20261230T200321584968Z.json) |
| 20:03:21 | `--ram-mib 496 --fe-loopback` | 11 | 2.344 | 1.377 | [Registro](../fase2/registros/qtest-20261230T200321769407Z.log) · [Relatório](../fase2/registros/qtest-20261230T200321769407Z.json) |

Os três grupos adicionais tratam do barramento de gerenciamento MDIO, dos quadros Ethernet e dos limites das operações DMA em RAM virtual. Em cada execução com rede foram usados os 128 descritores do anel e confirmado o retorno ao começo. A série principal teve 130 transmissões, com 129 quadros de recepção comparados inclusive pela sequência de verificação FCS. Um caso simulou a indisponibilidade temporária do descritor de recepção. Os comprimentos antes do FCS foram 60, 256, 257, 1.514 e 1.518 bytes. A interrupção 27 foi atendida três vezes nessa série.

O teste esperava que o modelo recusasse 13 configurações inválidas de alinhamento, posição e extensão das regiões de memória, comprimentos, elos dos descritores, capacidade de recepção e sobreposição de buffers. Depois dessas recusas houve outra recepção válida. Os resultados cobrem o comportamento do dispositivo virtual isolado. Esses ensaios não carregam o Linux e, por isso, não exercitam a leitura de `speed` ou `duplex` que falhara no sistema convidado.

<a id="ethtool"></a>

## 25. 20:03:31–20:04:04 · Correção da leitura dos parâmetros de enlace

**20:03:31.** O [manifesto da bancada construída às 20:00:30](../fase2/registros/kernel-bancada-200030.sha256) foi preservado antes das novas alterações.

**Diagnóstico.** O coordenador acompanhou no código do Linux 7.3.11 o caminho das funções `speed_show` e `duplex_show` em `net/core/net-sysfs.c` até `sysfs_get_link_ksettings`. O driver adaptado da placa não atribuía a tabela `ndev->ethtool_ops`. Isso explica por que o controlador informava que havia enlace enquanto a leitura da velocidade e do modo duplex falhava. Das 20:03:34 às 20:03:46 a frente de Linux conferiu em paralelo a origem de `EINVAL` no mesmo arquivo e chegou à mesma conclusão.

**20:03:39.** O [patch de consulta do estado da PHY](../fase2/config/0102-estado-phy.patch) acrescentou o cabeçalho `linux/ethtool.h`, registrou a tabela de operações no dispositivo de rede e associou `.get_link` a `ethtool_op_get_link` e `.get_link_ksettings` a `phy_ethtool_get_link_ksettings`. A correção permite obter os valores informados pela PHY. A velocidade esperada permaneceu definida pelo modelo de laboratório.

**20:03:39–20:03:55.** A [recompilação do perfil J33iAP](../fase2/registros/build-j33i-20261230T200339Z.log) terminou com código zero. A [configuração da compilação](../fase2/registros/build-j33i-20261230T200339Z-configurar.log) e o [registro de Kconfig](../fase2/registros/build-j33i-20261230T200339Z-kconfig.log) documentam essa passagem. Os hashes dos dois DTBs e de `kernel.config` permaneceram iguais. A nova `zImage` de 4.587.184 bytes tem SHA-256 `36aa4456dee8e6413a0c4b82642c1ebdfebd651e317309de61affb94b103d92b`.

**20:03:55–20:04:04.** A repetição pelo equivalente a `python3 -B fase2/testes/maquinas.py j33i-lab j33i --ethernet --frequencias` apresentou no [console](../fase2/registros/boot-j33i-lab-j33i-20261230T200355.704113Z.log) os três valores esperados, `carrier=1`, `speed=100` e `duplex=full`. O fechamento, a reabertura e a desativação final da interface passaram. O [relatório estruturado](../fase2/registros/boot-j33i-lab-j33i-20261230T200355.704113Z.json) registra 2,404 s até o console, 8,487 s no total e saída zero. Os contadores de quadros transmitidos e recebidos permaneceram zerados. O teste demonstrou a correção da consulta de estado no convidado. Ainda faltava transmitir e conferir dados pela interface S5L-FE dentro do Linux.

**Decisão sobre o vídeo, informada por volta de 20:04.** Ao revisar o driver DRM adaptado, o coordenador constatou que as três interrupções de vídeo presentes no DTB são usadas para diagnóstico opcional. A sincronização recorre a um temporizador de alta resolução e a um contador de quadros. Como a função elétrica da linha 45 continuava sem comprovação, a descrição Linux não foi alterada para incluí-la. A próxima verificação planejada para esse componente era a lógica dos modos de vídeo.

<a id="quadros-ethernet"></a>

## 26. 20:04:12–20:05:01 · Tráfego bidirecional no controlador Ethernet simulado

**20:04:12.** O [programa do teste de quadros](../fase2/testes/mac.c) verifica se o kernel é o da bancada, se o nome da placa é o da J33i virtual, se a árvore declara o modo de retorno interno, se a interface tem enlace e se o driver associado é o S5L-FE. Cada passagem usa 512 quadros com padrões diferentes de dados, em 16 tamanhos de carga entre 1 e 1.500 bytes, incluindo valores em torno do tamanho mínimo Ethernet. O programa compara comprimentos, preenchimento, origem, conteúdo e contagens de bytes e pacotes e exige ausência de erros e descartes na transmissão e na recepção.

**20:04:17–20:04:34.** A equipe preservou o [manifesto da imagem J33iAP com o patch de estado do enlace](../fase2/registros/kernel-j33i-200355.sha256). A [nova compilação de bancada](../fase2/registros/build-bancada-20261230T200417Z.log) incluiu o utilitário `teste-mac` e o patch do driver. A [configuração](../fase2/registros/build-bancada-20261230T200417Z-configurar.log) e o [registro de Kconfig](../fase2/registros/build-bancada-20261230T200417Z-kconfig.log) acompanham o log. A imagem da bancada passou a 4.639.736 bytes, SHA-256 `4eb1744d7ab6f9631c0d36a0623f10591a99cb66c1e33d0c15f71c1910045ee3`.

**20:04:34–20:04:44.** O [ensaio integrado na J33i virtual](../fase2/registros/boot-j33i-lab-bancada-20261230T200434.536388Z.log) passou na primeira execução. O programa testou os três níveis de frequência do PMGR, os cinco casos KUnit e ambas as funções de USB simulado. Depois verificou o S5L-FE com tráfego antes e depois de fechar e reabrir a interface. O [relatório](../fase2/registros/boot-j33i-lab-bancada-20261230T200434.536388Z.json) informa 2,505 s até o console, 9,489 s ao todo e saída zero.

| Ensaio do S5L-FE | Quadros enviados e recebidos | Bytes em cada sentido, sem FCS | Voltas no anel de 128 posições |
|---|---:|---:|---:|
| Inicial | 512 | 309.280 | 4 |
| Depois de reabrir a interface | 512 | 309.280 | 4 |
| **Total** | **1.024** | **618.560** | **8** |

Os contadores do modelo confirmaram os totais e 1.024 interrupções de Ethernet atendidas. Não houve falta de buffer ou rejeição de descritor na sequência. Os resultados do USB foram novamente 44 transferências ACM em cada sentido e 88 datagramas UDP em cada sentido pelo ECM. A simulação exercitou os drivers reais do Linux dentro da máquina virtual. Não houve conexão desses controladores com a rede física nem com a porta USB da Apple TV.

O comando equivalente para a sequência é `python3 -B fase2/testes/maquinas.py j33i-lab bancada --usb --ethernet --frequencias`.

**20:05:01.** A [revisão de Linux](REVISAO-LINUX.md) passou a incluir as seções 5 e 6 sobre o modelo virtual, as hipóteses das duas versões, a instrumentação e os cinco ensaios QTest. A equipe separou a avaliação de confiabilidade das alterações de código dos resultados de execução na bancada.

<a id="video-usb"></a>

## 27. 20:05:26–20:06:02 · Ampliação dos testes KUnit para USB e vídeo

**20:05:26.** A equipe preservou o [manifesto do perfil de bancada de 20:04:34](../fase2/registros/kernel-bancada-200434.sha256) e preparou mais duas suítes de teste.

| Suíte e código | Casos acrescentados | Alcance |
|---|---:|---|
| [PHY USB](../fase2/testes/usb-phy-kunit.inc) | 3 | Preservar a seleção de relógio quando não indicada, usar um seletor explícito em um cenário simulado e inicializar sem o registrador opcional `PCGCCTL`. |
| [DRM e vídeo](../fase2/testes/video-kunit.inc) | 4 | Verificar o modo padrão, os limites de resolução e de sincronismo, a procura de configurações da PHY e a ordem de preferência entre modos. |

Na suíte USB, uma área de memória representa os registradores. O teste acompanha a inicialização e a saída da PHY e confere seleção de relógio, ajustes, controle de energia e preservação das propriedades esperadas. O cenário com seletor explícito igual a 1 testa o caminho do código para uma configuração fornecida. Ele não altera o seletor na árvore da unidade física.

Na suíte de vídeo, as condições iniciais incluem o teto de 65.000 kHz para o relógio de pixels. O teste compara um modo 720p a 60 Hz com intervalos de apagamento reduzidos e modos CEA. Verifica também rejeição de entrelaçamento e de configurações além dos limites, busca aproximada de frequência e preferência entre modos de mesma proporção. A suíte usa a lógica do driver, sem conectar um monitor nem consultar o EDID de uma televisão.

**20:05:34.** A [construção da nova bancada](../fase2/registros/build-bancada-20261230T200534Z.log) integrou as suítes adicionais aos cinco testes existentes de Ethernet. O [programa de ensaio](../fase2/testes/maquinas.py) passou a exigir os três resultados com 12 casos aprovados, sem falha ou teste ignorado. A mudança afeta apenas a bancada.

**20:05:52–20:06:02.** A compilação terminou com código zero. A [configuração da bancada](../fase2/registros/build-bancada-20261230T200534Z-configurar.log) e o [registro de Kconfig](../fase2/registros/build-bancada-20261230T200534Z-kconfig.log) foram preservados. A imagem chegou a 4.641.720 bytes, SHA-256 `52df2a17be92a8cd29f5603e19c2a40c43833e0e717fd840d4f73f848fc4daec`. A primeira partida com as novas suítes na J33i virtual passou nos 12 casos, nos testes ACM e ECM, nos três níveis do PMGR e nas duas passagens de 512 quadros cada pelo S5L-FE. O [console](../fase2/registros/boot-j33i-lab-bancada-20261230T200552.422481Z.log) apresenta os resultados individuais. O [relatório](../fase2/registros/boot-j33i-lab-bancada-20261230T200552.422481Z.json) confirma as contagens, 2,505 s até o console, 9,491 s ao todo e saída zero. Continuavam pendentes os testes elétricos de USB e de vídeo.

<a id="wdt-correcao"></a>

## 28. 20:05:56–20:06:30 · Falha da repetição longa e identificação dos rearmes

**20:05:56.** A segunda execução de 185 s, iniciada às 20:02:48, **falhou** no critério de coerência dos relógios. A máquina já usava a versão 2 do QEMU. O perfil `j33i` ainda correspondia à imagem `dc8c89f6…`, anterior à alteração de Ethernet. O [console](../fase2/registros/boot-j33i-lab-j33i-20261230T200248.137842Z.log) confirmou `apple-wdt-24m` como fonte de tempo e watchdog com limite de 60 s. O [relatório com 39 amostras](../fase2/registros/boot-j33i-lab-j33i-20261230T200248.137842Z.json) preserva os dados e o erro `Intervalo de WDT divergente`.

| Referência medida | Intervalo |
|---|---:|
| Relógio do servidor | 185,061 s |
| AIC de 64 bits | 185,05990 s |
| Tempo de atividade do Linux convidado | 185,01 s |
| Cálculo incorreto que tratava as seis reduções do WDT como seis voltas naturais | 1.078,79756 s |

**20:06:11–20:06:30.** A inspeção das amostras mostrou seis quedas periódicas, sem o contador ter se aproximado do máximo de 32 bits. Para estimar o instante do último zeramento em cada amostra posterior à queda, a equipe subtraiu o valor bruto do WDT dividido por 24.000.000 do valor de `host_s`. As estimativas foram 31,8416 s, 61,8422 s, 91,8427 s, 121,8437 s, 151,8441 s e 181,8446 s após o início do processo. O intervalo foi de aproximadamente 30 s.

O coordenador verificou o caminho no código local do Linux adaptado e a conferência documental examinou as funções citadas.

1. O [driver do watchdog](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/arch/arm/mach-apple/wdt-dev.c) arma o limite de 60 s e declara `WDOG_HW_RUNNING`.
2. Com `CONFIG_WATCHDOG_HANDLE_BOOT_ENABLED=y`, o núcleo em `drivers/watchdog/watchdog_dev.c` programa a manutenção a cada metade do intervalo, neste caso 30 s.
3. A função `apple_s5l_wdt_rebase_and_arm` na [implementação da fonte de tempo](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/arch/arm/mach-apple/wdt-clocksource.c) lê o valor anterior, zera o contador bruto, incorpora o valor acumulado a `wdt_offset` e reprograma o limite. O relógio entregue ao Linux soma essa compensação ao contador bruto.

A medição externa de HMP observava somente o registrador bruto. O erro estava na interpretação das quedas pelo teste. Não há evidência de uma espera de mais de mil segundos, de seis transbordamentos naturais ou de seis reinícios do Linux. Também não é possível concluir da [primeira execução longa](#wdt-longo) que o contador bruto completou uma volta. Continua válido o exercício isolado de transbordamento em tempo virtual, feito com QTest sem o Linux mantendo o watchdog.

**20:06:15.** O coordenador pediu à frente de Linux uma terceira versão do modelo que registre escritas no contador e contabilize os pulsos acumulados antes dos rearmes. Pediu também um recurso opcional para reter notificações da interface Ethernet e testar a reação do driver a essa condição na máquina virtual.

<a id="alternativas"></a>

## 29. 20:06:05 · Resultado da pesquisa complementar sobre aplicativos

O coordenador concluiu o [relatório de alternativas de uso e inicialização](ALTERNATIVAS.md). A consulta complementar confrontou os requisitos de aplicativos e APIs com a geração real da Apple TV. A primeira tentativa de ler uma página antiga de virtualização não trouxe conteúdo utilizável. A documentação da Apple sobre execução de Linux em máquina virtual no Mac confirmou a plataforma exigida.

| Alternativa considerada | Resultado da verificação |
|---|---|
| Instalar um aplicativo próprio, emulador ou interpretador | A documentação não apresentou um canal para instalar e executar esse aplicativo na terceira geração com o sistema original. O Configurator admite perfis nessa geração. |
| UTM SE | A ficha inclui iOS e iPadOS 15 ou posteriores entre as plataformas compatíveis e não lista a A1469. Mesmo que fosse disponível, a VM dependeria de um sistema hospedeiro. |
| iSH Shell | Requisitos que incluem iOS ou iPadOS 11 ou posteriores, sem suporte declarado para o A1469. A tradução de chamadas de sistema para executar programas tem escopo diferente de inicializar um kernel próprio. |
| Recepção de mídia por AirPlay | A documentação histórica indica suporte do A1469 a AirPlay ponto a ponto com Software Apple TV 7.0 ou posterior. O servidor poderia hospedar a mídia e um cliente compatível cuidar da reprodução. O kernel Linux continuaria no servidor. |

Não se tentou instalar aplicativos incompatíveis, cadastrar contas nem transmitir mídia. Nenhum serviço foi exposto à rede nessa consulta. O funcionamento atual do AirPlay com um cliente específico e uma televisão permanece sem teste. Essa alternativa de reaproveitamento não atende por si só ao objetivo de inicializar Linux no aparelho.

<a id="modelo-tres"></a>

## 30. 20:06:38–20:07:38 · Terceira versão do modelo e ensaio de falha de notificação

**Origem da hipótese, 20:05:10–20:06:17.** Em paralelo à ampliação dos testes, a frente de Linux revisou os três primeiros patches, o código correspondente na árvore de compilação e a documentação de [NAPI](https://docs.kernel.org/networking/napi.html) e [drivers de rede](https://docs.kernel.org/networking/driver.html). A revisão terminou às 20:06:07 e identificou uma hipótese de bloqueio da fila. Se a DMA concluísse as operações sem notificar o driver, reescrever o comando de transmissão ao expirar o prazo talvez não recuperasse a fila. Às 20:06:17 a frente confirmou a solicitação de um ensaio dedicado e da medição dos rearmes do watchdog.

**20:06:38.** Foram preservados os três fontes da versão 2, [placa](../fase2/emulador/v2/j33i-lab.c), [Ethernet](../fase2/emulador/v2/s5l-fe-lab.c) e [cabeçalho](../fase2/emulador/v2/s5l-fe-lab.h). Os três hashes corresponderam aos do [ensaio aprovado de 496 MiB com Ethernet](../fase2/registros/qtest-20261230T200321769407Z.json). A revisão documental repetiu a comparação com o mesmo resultado.

**20:07:08.** A terceira implementação da [placa virtual](../fase2/emulador/j33i-lab.c) acrescentou novas leituras ao monitor do modelo. A faixa de observação de `0x10000060` a `0x1000007c` contém a contagem de escritas no WDT, as somas de 64 bits dos valores anteriores e novos, o contador atual, a quantidade de notificações suprimidas de Ethernet e os transbordamentos naturais.

A [implementação de rede](../fase2/emulador/s5l-fe-lab.c) e seu [cabeçalho](../fase2/emulador/s5l-fe-lab.h) receberam a opção `fe-lost-irq=on` para uso com o retorno interno. A opção suprime somente as notificações de conclusão dos primeiros 127 quadros virtuais, que ocupam todas as posições utilizáveis da fila. Um dos 128 descritores fica reservado pelo driver. O modelo continua registrando os dados transferidos e mantém as notificações de erro e de falta de descritor de recepção. A partir do quadro seguinte as conclusões voltam a ser sinalizadas normalmente.

**20:07:27.** O [ensaio com Linux](../fase2/testes/maquinas.py) passou a aceitar `--perder-irq` apenas em conjunto com Ethernet e o perfil de bancada. Para o watchdog, o cálculo passou a somar o valor atual e os valores retirados das contagens anteriores, subtrair os novos valores escritos e acrescentar 2³² pulsos para cada transbordamento natural. Contadores distintos registram quedas visíveis, rearmes e voltas naturais. O teste compara o resultado ao AIC e ao tempo do servidor e exige crescimento entre amostras consecutivas.

**20:07:30–20:07:38.** A [compilação da terceira versão do QEMU](../fase2/registros/emulador-20261230T200730Z.log) integrou os novos recursos aos objetos da máquina e do controlador Ethernet. O executável continuou a se identificar como QEMU 8.2.2.

<a id="rajada"></a>

## 31. 20:06:48–20:07:30 · Preparação da transferência em rajada

**20:06:48–20:06:53.** O coordenador preservou o [manifesto da bancada das 20:05:52](../fase2/registros/kernel-bancada-200552.sha256). Ao acrescentar a opção de rajada ao [teste do controlador Ethernet](../fase2/testes/mac.c), a primeira compilação do programa falhou. O [registro do erro](../fase2/registros/compilar-mac-rajada-01.log) mostra, na linha 97, caracteres literais de escape destinados a representar quebras de linha e tabulações. O compilador os rejeitou, acusou também a declaração ausente de `padded` e terminou com código 1. A substituição dos caracteres literais por quebras de linha e recuos reais eliminou a causa.

**20:06:53–20:07:11.** A [construção corrigida da bancada](../fase2/registros/build-bancada-20261230T200653Z.log) passou, com [configuração](../fase2/registros/build-bancada-20261230T200653Z-configurar.log) e [Kconfig](../fase2/registros/build-bancada-20261230T200653Z-kconfig.log) registrados. A nova imagem tem 4.642.728 bytes e SHA-256 `2a88fa9058aac0890baefe63da119d28181975af3e1544552844e477675df368`.

Na variante de teste, o convidado submete os primeiros 127 quadros com 64 bytes de carga antes de começar a conferir as respostas. O primeiro quadro pode esperar até 10 s pela recepção, tempo maior do que o limite de 5 s do temporizador de transmissão do driver. A fila de recepção do programa foi dimensionada para receber a rajada. A opção padrão, com leitura logo após cada envio, continuou disponível para comparação. Às 20:07:30 foi guardado o [manifesto da bancada sem a correção da recuperação de fila](../fase2/registros/kernel-bancada-sem-recuperacao.sha256).

<a id="repositorios"></a>

## 32. 20:06:58–20:07:31 · Busca adicional por suporte nativo em seis projetos

A equipe consultou os ramos padrão do U-Boot, barebox, coreboot, EDK II Platforms, iPXE e Linux por meio da busca de código do GitHub. O [registro das dez consultas](../fase2/registros/compatibilidade-github.json) contém os repositórios, termos, amostras de resultados e referências das revisões. As pesquisas por `s5l8947x`, `J33iAP` e `AppleTV3,2` não trouxeram correspondência. A busca por `A1469` trouxe três exemplos do U-Boot, dois em microcódigo x86 e um em dados de teste sem relação com a Apple TV.

Os seis controles positivos usaram `arm` nos respectivos projetos, exceto no iPXE, em que foi procurado `PXE`. Todos localizaram pelo menos uma ocorrência. Esses controles mostram que a busca respondia para cada repositório. Ela continua limitada pela indexação, pela grafia e pelo ramo consultado. A ausência de resultado específico não exclui projetos externos ou código em outros ramos.

Na conferência do relatório, a primeira leitura da lista de repositórios esperava objetos com campos nomeados. O arquivo contém os nomes como texto simples. A correção da leitura permitiu conferir os seis projetos e os controles sem repetir a pesquisa ou modificar o relatório.

<a id="rajada-falha"></a>

## 33. 20:07:41–20:07:54 · Primeiro teste de perda de notificações com Linux

**20:07:41.** O coordenador iniciou duas execuções independentes. A primeira usou o perfil de bancada com `--ethernet --perder-irq`. A segunda repetiu o intervalo de 185 s com o perfil J33iAP e a medição compensada do watchdog.

**20:07:54.** A execução de Ethernet reproduziu a falha prevista na simulação. Os 12 testes KUnit haviam passado. O [console](../fase2/registros/boot-j33i-lab-bancada-20261230T200741.066428Z.log) marcou a submissão da rajada de 127 quadros e registrou `NETDEV WATCHDOG` na fila 0 após 5.004 ms. O diagnóstico de transmissão indicou estado DMA zero, controle 3 e índices da fila em 127 e 0. A espera do programa pelo primeiro quadro não foi satisfeita. O processo terminou sem o marcador `APROVADO_FE_LOOPBACK`.

O [relatório da falha](../fase2/registros/boot-j33i-lab-bancada-20261230T200741.066428Z.json) registra 127 transmissões, 127 recepções e 9.906 bytes por sentido no modelo, com 127 notificações suprimidas e nenhuma interrupção de Ethernet atendida. O emulador havia movimentado os dados, mas o driver não os entregou ao programa no tempo previsto. A execução durou 13,636 s. A falha dependeu de uma condição provocada no emulador. Ainda não se sabe se o controlador físico da A1469 pode apresentar essa combinação de eventos.

<a id="qtest-tres"></a>

## 34. 20:07:50–20:07:57 · Seis ensaios da terceira versão com QTest

A frente de Linux atualizou o [teste do modelo isolado](../fase2/testes/qtest.py) às 20:07:50. Das 20:07:55 às 20:07:57, seis configurações passaram na primeira tentativa. A verificação posterior confirmou os hashes dos seis registros. Os comandos equivalentes usam `python3 -B fase2/testes/qtest.py --ram-mib M`, substituindo `M` pela quantidade de memória da linha e acrescentando as opções indicadas.

| Memória | Opções adicionais | Grupos | Comandos | Verificações | Evidência |
|---|---|---:|---:|---:|---|
| 512 MiB | Nenhuma | 9 | 1.428 | 941 | [Registro](../fase2/registros/qtest-20261230T200755980544Z.log) · [Relatório](../fase2/registros/qtest-20261230T200755980544Z.json) |
| 512 MiB | `--fe-loopback` | 12 | 2.475 | 1.480 | [Registro](../fase2/registros/qtest-20261230T200756155920Z.log) · [Relatório](../fase2/registros/qtest-20261230T200756155920Z.json) |
| 512 MiB | `--fe-loopback --fe-lost-irq` | 12 | 2.491 | 1.492 | [Registro](../fase2/registros/qtest-20261230T200756390416Z.log) · [Relatório](../fase2/registros/qtest-20261230T200756390416Z.json) |
| 496 MiB | Nenhuma | 9 | 1.428 | 941 | [Registro](../fase2/registros/qtest-20261230T200756630035Z.log) · [Relatório](../fase2/registros/qtest-20261230T200756630035Z.json) |
| 496 MiB | `--fe-loopback` | 12 | 2.475 | 1.480 | [Registro](../fase2/registros/qtest-20261230T200756803362Z.log) · [Relatório](../fase2/registros/qtest-20261230T200756803362Z.json) |
| 496 MiB | `--fe-loopback --fe-lost-irq` | 12 | 2.491 | 1.492 | [Registro](../fase2/registros/qtest-20261230T200757038129Z.log) · [Relatório](../fase2/registros/qtest-20261230T200757038129Z.json) |

Os testes verificaram a contabilidade de seis rearmes periódicos de 30 s, que somam 4.320.000.000 pulsos a 24 MHz. Em outro cenário, verificaram dois transbordamentos naturais iniciais e a aritmética das somas de 64 bits. Em tempo virtual acelerado, o QTest controla diretamente os instantes em que as escritas ocorrem. O comportamento do Linux mantendo o watchdog é objeto da execução de 185 s iniciada às 20:07:41.

Nos ensaios com `--fe-lost-irq`, o dispositivo não notificou as primeiras 127 conclusões e a reescrita de `TX_POLL` após 5,1 s virtuais, sem trabalho novo, não gerou interrupção. O quadro 128 gerou uma notificação normalmente. Isso confirma que o modelo executou a condição programada, independentemente do tratamento dado pelo driver Linux.

<a id="recuperacao-fila"></a>

## 35. 20:08:06–20:08:39 · Recuperação de quadros concluídos sem aviso ao Linux

**20:08:06.** O [patch 0103 de retomada de NAPI](../fase2/config/0103-retomada-napi.patch) passou a usar uma função comum para programar a consulta dos descritores pela rotina de rede do kernel. A função confirma que pode agendar o trabalho, suspende as interrupções de recepção e conclusão de transmissão sob proteção do bloqueio do driver e aciona NAPI. A rotina normal de interrupção e a rotina que atende à expiração do prazo de transmissão usam o mesmo caminho. No segundo caso a consulta dos descritores ocorre mesmo quando o comando de transmissão não recebe trabalho novo.

**20:08:06–20:08:25.** Foram recompilados os dois perfis em paralelo. Ambos terminaram com código zero.

| Perfil | Fim | Bytes da imagem | SHA-256 da imagem | Registros |
|---|---|---:|---|---|
| J33iAP | 20:08:24 | 4.586.784 | `63f4c69c56383effc27ce183952643f92d3dca9491e76d8e98f1a1e94b670fd0` | [Construção](../fase2/registros/build-j33i-20261230T200806Z.log) · [Configuração](../fase2/registros/build-j33i-20261230T200806Z-configurar.log) · [Kconfig](../fase2/registros/build-j33i-20261230T200806Z-kconfig.log) |
| Bancada | 20:08:25 | 4.641.392 | `8c8e290f1d405fb31c0961ac3f29192aa539b66ee5e26d9247db7c06dd0a7431` | [Construção](../fase2/registros/build-bancada-20261230T200806Z.log) · [Configuração](../fase2/registros/build-bancada-20261230T200806Z-configurar.log) · [Kconfig](../fase2/registros/build-bancada-20261230T200806Z-kconfig.log) |

**20:08:25–20:08:39.** A repetição com `python3 -B fase2/testes/maquinas.py j33i-lab bancada --ethernet --perder-irq` manteve a perda programada de 127 avisos e o mesmo prazo de transmissão. O [console da repetição](../fase2/registros/boot-j33i-lab-bancada-20261230T200825.853366Z.log) registrou novamente o aviso `NETDEV WATCHDOG` após 5.004 ms e os índices 127 e 0. Desta vez o processamento dos descritores já concluídos permitiu continuar. O [relatório](../fase2/registros/boot-j33i-lab-bancada-20261230T200825.853366Z.json) confirmou saída zero ao fim de 13,8 s.

| Resultado | Antes do patch | Após o patch |
|---|---:|---:|
| Notificações de conclusão suprimidas | 127 | 127 |
| Quadros movimentados por sentido até o fim do ensaio | 127 | 1.024 |
| Bytes por sentido nos contadores do modelo | 9.906 | 552.660 |
| Interrupções de Ethernet atendidas | 0 | 897 |
| Programa recebeu a primeira resposta | Não | Sim |
| Passagem após reabrir a interface | Não alcançada | Aprovada |

A primeira passagem apresentou uma expiração de prazo, 512 quadros e 243.380 bytes por sentido. A segunda, depois de reabrir a interface sem nova supressão, apresentou 512 quadros e 309.280 bytes por sentido, sem expiração. O ensaio demonstra recuperação nessa condição simulada. Não comprova recuperação diante de falha elétrica, de paralisação permanente da DMA ou de todos os casos possíveis de perda de interrupções.

<a id="registro-wdt"></a>

## 36. 20:08:21–20:09:38 · Tratamento da falha de registro do watchdog

**20:08:21–20:08:29.** A frente de revisão de Linux examinou o retorno de `watchdog_register_device` em `wdt-dev.c` e informou ao coordenador que uma falha de registro poderia deixar o watchdog armado sem manutenção periódica.

**20:08:41.** O coordenador informou um erro no editor ao montar a primeira versão do script de reconstrução. A tentativa foi interrompida antes de executar o script ou gravar arquivos. Esse incidente não produziu um log de compilação.

**20:08:57.** A equipe guardou os manifestos dos perfis [J33iAP](../fase2/registros/kernel-j33i-apos-napi.sha256) e [bancada](../fase2/registros/kernel-bancada-apos-napi.sha256) após a alteração de NAPI. Preparou em seguida o [patch 0104 para o registro do watchdog](../fase2/config/0104-wdt-registro.patch). Na versão anterior, o temporizador de reinicialização já tinha sido armado quando o driver solicitava o registro do dispositivo. Se o registro falhasse, o serviço periódico do núcleo não seria iniciado. A correção chama `apple_wdt_stop` e limpa `WDOG_HW_RUNNING` nesse caminho de erro antes de devolver o código de falha. A lógica habitual permanece ativa quando o registro tem sucesso.

**20:09:10.** A equipe acrescentou um [patch de simulação restrito ao kernel de bancada](../fase2/testes/registro-wdt.patch). A simulação requer uma máquina identificada como `laboratorio,j33i-virtual` e uma propriedade de teste no DTB. Quando ambas existem, o kernel de bancada gera o marcador `WDT_LAB_EBUSY` e retorna o erro `-EBUSY` no ponto do registro. O kernel de destino J33iAP recebe o tratamento de erro normal, sem esse recurso de simulação.

**20:09:19–20:09:38.** As construções começaram na transição de 20:09:19 para 20:09:20. Em ambos os perfis estavam definidos `CONFIG_WATCHDOG_HANDLE_BOOT_ENABLED=y` e `CONFIG_WATCHDOG_OPEN_TIMEOUT=0`. As duas compilações terminaram com código zero.

| Perfil | Fim | Bytes da imagem | SHA-256 da imagem | Registros |
|---|---|---:|---|---|
| J33iAP | 20:09:37 | 4.585.832 | `1182b489c80ccebeca81f2724ca655b35688dd7e76cbdedf623f3716e58ec9d8` | [Construção](../fase2/registros/build-j33i-20261230T200919Z.log) · [Configuração](../fase2/registros/build-j33i-20261230T200919Z-configurar.log) · [Kconfig](../fase2/registros/build-j33i-20261230T200919Z-kconfig.log) |
| Bancada | 20:09:38 | 4.642.544 | `87abd23ef634051e18981b168de1f0a4a90b44d428a2f9c83bd384802a9be5ca` | [Construção](../fase2/registros/build-bancada-20261230T200919Z.log) · [Configuração](../fase2/registros/build-bancada-20261230T200919Z-configurar.log) · [Kconfig](../fase2/registros/build-bancada-20261230T200919Z-kconfig.log) |

O [gerador de árvores virtuais](../fase2/scripts/arvore-lab.sh) produziu uma terceira variante, [j33i-lab-wdt.dtb](../fase2/saida/virtual/j33i-lab-wdt.dtb), com 10.671 bytes e SHA-256 `106c84372b002dda01bb83c888f016b00c4e7a7e104d3aedac6f880b9dd38483`. O [manifesto da bancada](../fase2/saida/virtual/SHA256SUMS) registra também os dois DTBs virtuais anteriores, cujos hashes permaneceram iguais.

O programa de ensaio passou a conferir o registro normal e o prazo de 60 s. Na variante `--falha-wdt`, exige os dois marcadores do erro simulado e ausência de `/dev/watchdog` e `/dev/watchdog0`. A verificação de tempo distingue a situação com manutenção periódica daquela em que se espera o contador livre de rearmes. O objetivo é observar se a VM permanece ligada além do prazo original mesmo sem o serviço de manutenção.

**20:09:46.** Foram iniciados lado a lado dois ensaios longos de 185 segundos, um de registro normal e outro com o erro simulado. Os [resultados completos](#wdt-par) ficaram disponíveis às 20:12:55.

<a id="registro-normal"></a>

## 37. 20:09:47–20:10:06 · Registro normal do watchdog nos dois perfis

Dois ensaios de controle na terceira versão da máquina virtual usaram os kernels recém-compilados. A simulação de erro de registro e a supressão de avisos de Ethernet ficaram desativadas. Os dois convidados apresentaram o dispositivo do watchdog com o prazo de 60 s e passaram na seleção dos três níveis de frequência do PMGR.

| Início e término | Perfil | Resultado | Evidência |
|---|---|---|---|
| 20:09:47–20:09:56 | J33iAP | 2,705 s até o console e 8,887 s no total. Abertura, leitura do enlace, reabertura e fechamento da interface aprovados. Sem programa de tráfego da bancada. | [Console](../fase2/registros/boot-j33i-lab-j33i-20261230T200947.282056Z.log) · [Relatório](../fase2/registros/boot-j33i-lab-j33i-20261230T200947.282056Z.json) |
| 20:09:56–20:10:06 | Bancada | 2,504 s até o console e 9,689 s no total. Os 12 casos KUnit passaram, assim como USB ACM e ECM e duas passagens de Ethernet, somando 1.024 quadros e 618.560 bytes por sentido. | [Console](../fase2/registros/boot-j33i-lab-bancada-20261230T200956.331534Z.log) · [Relatório](../fase2/registros/boot-j33i-lab-bancada-20261230T200956.331534Z.json) |

As duas sessões do QEMU terminaram com código zero. A presença do watchdog foi verificada no caminho normal. Para conferir a proteção contra reinício no caminho de falha é necessário um ensaio específico, com duração maior do que o limite de 60 s.

<a id="reconstrucao"></a>

## 38. 20:10:03 · Reconstrução independente dos kernels e das árvores

A equipe concluiu o [script de reconstrução da segunda rodada](../fase2/scripts/reproduzir.sh) e iniciou o [ensaio em pasta limpa](../fase2/registros/reproducao-20261230T201003Z.log). A execução conferiu primeiro os manifestos da primeira rodada e dos três diretórios de saída da segunda. O programa montou uma área temporária nova, referenciou as fontes locais do Linux e do Velliangiri e verificou e extraiu novamente os 61 pacotes do cache, em modo desconectado.

O script obtém da imagem existente somente a parte pública do material de autenticação usada no sistema em RAM. Não copia a chave privada nem reutiliza os objetos compilados dos perfis. Exige o cabeçalho completo de XZ, limita a memória do decodificador a 256 MiB e a saída a 64 MiB. Essa escolha incorpora os resultados das tentativas de extração registradas no [primeiro diário](DIARIO.md).

As duas construções em paralelo devem produzir novamente as imagens, os arquivos de configuração e os DTBs, inclusive as variantes do laboratório. O procedimento compara as árvores de saída por `diff -qr` e então cada arquivo por `cmp`. O critério de aprovação é igualdade byte a byte. O procedimento não reconstrói o executável QEMU nem comunica-se com a Apple TV.

<a id="regressao-normal"></a>

## 39. 20:10:06–20:10:37 · Repetição da rajada, provas VExpress, SSH local e estilo do código

**20:10:06–20:10:21.** A bancada recompilada após a correção de registro do watchdog repetiu o teste de perda das 127 notificações de Ethernet. O [console](../fase2/registros/boot-j33i-lab-bancada-20261230T201006.185790Z.log) registra a expiração provocada de 5.440 ms, recuperação da fila e segunda passagem sem nova expiração. O [relatório](../fase2/registros/boot-j33i-lab-bancada-20261230T201006.185790Z.json) confirma 1.024 quadros por sentido, 552.660 bytes por sentido, 897 interrupções atendidas e os 12 casos KUnit aprovados. Duração de 14,897 s e saída zero.

**20:10:20–20:10:30.** O [ensaio específico de SSH](../fase2/testes/ssh-local.py) usou a placa VExpress com uma CPU Cortex-A9, 512 MiB de memória e o controlador de rede virtual LAN9118. A porta foi encaminhada somente à interface local do servidor e o acesso de rede do convidado ficou restrito. A identificação do servidor SSH da VM veio do console e foi conferida com `StrictHostKeyChecking=yes`. O [console da VM](../fase2/registros/ssh-local-20261230-201020.log) e o [relatório de comandos](../fase2/registros/ssh-local-20261230-201020.txt) documentam a sessão. O programa confirmou os seguintes pontos.

- VExpress identificada como `V2P-CA9`, arquitetura `armv7l` e kernel de destino `7.3.11-a1469-r2`.
- Um processador, um único shell interativo e indicador de integridade do kernel `tainted=0`.
- Autenticação por chave, usuário de teste com UID zero e serviço Dropbear ativo.
- Ausência de NAND, dos programas de teste de enlace e do controlador serial USB simulado do perfil de bancada.
- Raiz em memória. A sessão gravou, leu e removeu um arquivo de teste em `/tmp`, emitiu o marcador `SSH_E_RAM_OK` e desligou a máquina virtual.

Essa sessão dá evidência de acesso remoto ao Linux emulado por uma interface de rede VExpress. Não comprova SSH no sistema Apple ou funcionamento por Ethernet ou USB na unidade real.

**20:10:21–20:10:37.** Em paralelo foram executadas duas partidas adicionais de controle na placa VExpress, sem o modelo J33i de interrupções ou relógios.

| Fase | Resultado | Registros |
|---|---|---|
| 20:10:21–20:10:27, perfil J33iAP | Inicialização normal em ARMv7, sem testes internos da bancada. Console em 3,005 s e execução total de 5,976 s. | [Console](../fase2/registros/boot-vexpress-a9-j33i-20261230T201021.250411Z.log) · [Relatório](../fase2/registros/boot-vexpress-a9-j33i-20261230T201021.250411Z.json) |
| 20:10:27–20:10:37, bancada | Os 12 testes KUnit e a simulação de USB passaram. Por sentido foram 17.996 bytes no ACM e 35.992 bytes de carga UDP no ECM. Console em 5,127 s e execução total de 10,118 s. | [Console](../fase2/registros/boot-vexpress-a9-bancada-20261230T201027.342909Z.log) · [Relatório](../fase2/registros/boot-vexpress-a9-bancada-20261230T201027.342909Z.json) |

**20:10:26–20:10:27.** A [primeira avaliação de estilo dos patches](../fase2/registros/estilo-kernel-01.log) com `checkpatch` examinou os cinco patches 0100 a 0104 e o patch de simulação do erro de registro. Não houve erros de estilo. Cada um dos seis diffs produziu um aviso pela ausência de descrição de commit. Essa análise de formato é independente da compilação e dos testes funcionais.

**20:09:29 e 20:10:23.** Em duas atualizações, a [revisão de Linux](REVISAO-LINUX.md) incorporou a correção do entendimento sobre o watchdog, os limites do modelo de DMA, os efeitos do patch de NAPI, o motivo da alteração de registro do temporizador e os ensaios da versão 3.

**20:10:36.** A frente de Linux conferiu os hashes dos 11 registros QTest com os respectivos relatórios, os fontes arquivados, o executável, a terceira versão dos fontes e o script QTest. Também conferiu os 71 vínculos internos da revisão naquele momento e os hashes dos registros de partida disponíveis. Todas essas verificações passaram.

<a id="tempo-compensado"></a>

## 40. 20:10:50 · Resultado da medição compensada de 185 segundos

A execução iniciada às 20:07:41 usou o perfil `j33i` daquela hora, com imagem `36aa4456…`, anterior às correções 0103 e 0104. O emulador já era o da versão 3. O [registro da partida](../fase2/registros/boot-j33i-lab-j33i-20261230T200741.518359Z.log) e o [relatório com 39 amostras](../fase2/registros/boot-j33i-lab-j33i-20261230T200741.518359Z.json) mostram que a contabilidade externa detectou seis escritas de rearme, seis quedas correspondentes nas amostras do contador bruto e **zero transbordamentos naturais** nesse intervalo.

| Fonte de tempo | Intervalo observado |
|---|---:|
| Relógio do servidor | 185,149 s |
| WDT com compensação das escritas | 185,14746 s |
| AIC de 64 bits | 185,14717 s |
| Tempo de atividade informado pelo convidado | 185,04 s |

A diferença absoluta foi de 0,29 ms entre WDT e AIC e de 1,54 ms entre o WDT e o servidor. O ensaio atingiu o console em 2,505 s, terminou em 188,534 s com código zero e não confundiu as seis escritas do driver com voltas de 32 bits. Isso confirma a explicação da falha observada às 20:05:56 para o modelo emulado. A concordância entre dois contadores derivados do relógio virtual do QEMU não é uma medida da precisão do oscilador da Apple TV.

**20:10:56–20:11:01.** A frente de Linux recalculou separadamente os intervalos e verificou as 39 amostras, os seis rearmes e a ausência de transbordamento natural. Os resultados coincidiram com o relatório.

<a id="avisos"></a>

## 41. 20:10:55–20:11:26 · Primeira passagem da compilação com avisos ampliados

**20:10:55.** O [programa de auditoria da compilação](../fase2/scripts/avisos.sh) preparou a verificação `W=1` de oito objetos por perfil, relacionados a Ethernet, PHY USB, DRM, dispositivo do watchdog, fonte de tempo do watchdog, suporte à plataforma S5L8947X, AIC1 e controlador de relógios PMGR. A auditoria usa um diretório de objetos separado e copia para ele a configuração e o CPIO do perfil.

**20:11:13–20:11:15.** A [primeira tentativa](../fase2/registros/avisos-20261230T201055Z.log) falhou no perfil J33iAP. O log apresenta duas invocações de compilação do mesmo `arch/arm/mach-apple/wdt-dev.o`. O programa `fixdep` não conseguiu abrir o arquivo de dependências correspondente `.wdt-dev.o.d`. A disputa entre as duas invocações levou o Make a encerrar com erro 2, antes de concluir a auditoria dos dois perfis. As imagens já produzidas estavam em pastas diferentes.

**20:11:26.** A equipe iniciou a [segunda tentativa](../fase2/registros/avisos-20261230T201126Z.log) em diretórios novos e alterou a auditoria para `make -j1`, de modo que os alvos sejam processados em série. A alteração foi aplicada ao teste de avisos. As construções normais dos kernels em pastas separadas podem continuar em paralelo.

<a id="releituras"></a>

## 42. 20:11:07–20:11:32 · Releituras da unidade real e verificação do arquivo original

**20:11:07–20:11:08.** O coordenador repetiu a [conferência por USB pareado](../fase2/scripts/conferir-placa.py) com a unidade em modo normal. O [novo relatório da placa](../fase2/registros/placa-20261230T201107Z.json) contém o mesmo modelo, sistema e propriedades do [relatório das 20:01:33](../fase2/registros/placa-20261230T200133Z.json). A comparação documental dos dois objetos JSON constatou que somente `utc` e `zImage_sha256` mudaram. O hash novo `1182b489…` identifica a imagem recompilada no servidor às 20:09:37. A unidade continuava executando o sistema Apple.

**20:11:09–20:11:13.** O [programa de releitura AFC](../fase2/scripts/reler-afc.py) acessou exclusivamente os cinco arquivos da primeira rodada em `/Linux-A1469`. O [registro de integridade](../fase2/registros/afc-20261230T201109Z.json) confirma a igualdade de todos os arquivos e respectivos SHA-256 e indica 4.727.578.624 bytes livres antes da operação. O programa não enviou dados nem modificou a inicialização.

| Arquivo de dados da primeira etapa | Bytes relidos | Coincidiu com o arquivo local |
|---|---:|---|
| `zImage` | 4.913.968 | Sim, SHA-256 inicial `b5445b34…` |
| `s5l8947x-j33iap.dtb` | 11.210 | Sim |
| `boot-bundle-s5l8947x-j33iap.bin` | 4.958.432 | Sim |
| `LEIA-ME.txt` | 885 | Sim |
| `SHA256SUMS` | 335 | Sim |
| **Total** | **9.884.830** | **5 de 5** |

**20:11:32.** O coordenador comparou com o ZIP original os 113 arquivos da primeira entrega, excluindo da contagem o manifesto adicionado no empacotamento. Todos continuavam idênticos. O ZIP preservado tem 114 entradas contando o manifesto. A conferência distingue as duas gerações de arquivos. A imagem da primeira rodada continua no espaço de dados da Apple TV. As imagens da segunda rodada estavam no servidor e foram executadas no QEMU.

<a id="separacao"></a>

## 43. 20:11:46–20:12:31 · Separação dos perfis, descrições dos patches e conclusão da auditoria

**20:11:46–20:11:51.** A frente de Linux comparou byte a byte a imagem, o DTB da J33iAP e a configuração de cada perfil com as saídas das respectivas áreas de compilação. Os dois conjuntos corresponderam aos arquivos exportados. A inspeção dos símbolos em `System.map` confirmou a presença dos drivers nos dois perfis e a ausência, no perfil de destino, dos símbolos de teste `a1469_` e da mensagem de erro simulado `WDT_LAB_EBUSY`. Às 20:12:00, a equipe registrou os resultados na seção 6.4 da [revisão de Linux](REVISAO-LINUX.md).

**20:11:59–20:12:01.** Foram inseridos títulos e descrições nos cinco patches destinados aos drivers e no patch exclusivo de bancada, para resolver os seis avisos da primeira passagem de `checkpatch`. A [segunda verificação de estilo](../fase2/registros/estilo-kernel-02.log) registrou zero erros e zero avisos nos seis arquivos. A quantidade de linhas de código examinadas em cada diff permaneceu igual à da primeira revisão.

**20:12:31.** A [repetição da compilação com avisos ampliados](../fase2/registros/avisos-20261230T201126Z.log) concluiu os oito objetos selecionados em cada perfil e confirmou que a configuração permaneceu idêntica à de entrada. O registro não contém diagnósticos de erro ou de aviso do compilador. O comando em série eliminou a falha anterior de `fixdep`. O alcance dessa verificação é o conjunto de objetos selecionados em cada perfil.

<a id="booleana"></a>

## 44. 20:12:14–20:12:34 · Revisão da árvore de teste de falha do watchdog

**20:12:14–20:12:21.** A primeira variante `j33i-lab-wdt.dtb` declarava a propriedade `laboratorio,simula-falha-wdt` com uma célula numérica de valor 1. A frente de Linux reviu no código local de `drivers/of/property.c`, linhas 45–57 do Linux 7.3.11, o comportamento de `of_property_read_bool`. A presença da propriedade habilita a simulação, mas se houver conteúdo a função também emite um aviso. Uma propriedade booleana deve estar presente sem valor ou estar ausente.

**20:12:34.** O agente de revisão testou a forma sem valor em uma cópia anônima do DTB na memória do servidor, usando `memfd`. A gravação da propriedade sem dados por `fdtput` e sua consulta por `fdtget` confirmaram a presença com comprimento zero. O arquivo original permaneceu íntegro. A equipe reservou a alteração do gerador para depois da comparação da reconstrução limpa em andamento, para que a referência não mudasse durante o ensaio.

<a id="wdt-par"></a>

## 45. 20:12:55 · Resultado dos dois ensaios iniciados às 20:09:46

Os dois convidados da J33i simulada permaneceram ativos por mais de 185 s. O ensaio com o kernel de destino usou o caminho de registro normal. O de bancada usou o DTB de teste da primeira versão, com a propriedade booleana presente e uma célula de valor 1. Esse desenho permitiu comparar o caminho normal com o retorno de erro do registro na mesma versão do modelo.

| Medição | J33iAP, registro normal | Bancada, registro recusado |
|---|---:|---:|
| Amostras | 39 | 61 |
| Intervalo do servidor | 185,086 s | 185,087 s |
| WDT compensado | 185,08456 s | 185,08548 s |
| AIC de 64 bits | 185,08393 s | 185,08527 s |
| Tempo de atividade do Linux entre as duas leituras | 185,03 s | 185,03 s |
| Quedas observadas no valor bruto | 6 | 1 |
| Rearmes registrados | 6 | 0 |
| Transbordamentos naturais | 0 | 1 |
| Duração total | 188,763 s | 188,914 s |
| Registro | [Console](../fase2/registros/boot-j33i-lab-j33i-20261230T200946.858502Z.log) · [Relatório](../fase2/registros/boot-j33i-lab-j33i-20261230T200946.858502Z.json) | [Console](../fase2/registros/boot-j33i-lab-bancada-20261230T200946.859159Z.log) · [Relatório](../fase2/registros/boot-j33i-lab-bancada-20261230T200946.859159Z.json) |

No ensaio normal, o dispositivo foi registrado com limite de 60 s. A manutenção periódica continuou ativa. No ensaio de bancada apareceram `WDT_LAB_EBUSY`, o erro esperado `-16` e a confirmação de que os nós de dispositivo do watchdog não foram criados. Houve também o [aviso sobre a propriedade booleana](#booleana) previsto pela revisão de código. Os 12 casos KUnit passaram nessa VM.

Sem rearmes na execução de bancada, a queda natural ficou registrada entre as amostras de 180,84166 s e 181,24839 s no relógio do processo do servidor. O valor de 32 bits passou de 4.289.474.913 para 4.212.443. O contador acumulado se manteve crescente. A partida continuou além do prazo de reinício original, resultado esperado do tratamento de erro do patch 0104. Não se provocou uma falha desse tipo na Apple TV.

Os ensaios equivalentes na máquina virtual usam os comandos abaixo. O gerador de DTBs determina qual versão da propriedade booleana será usada na repetição.

```bash
python3 -B fase2/testes/maquinas.py j33i-lab j33i --wdt --duracao 185
python3 -B fase2/testes/maquinas.py j33i-lab bancada --wdt --falha-wdt --duracao 185
```

**20:13:00–20:13:17.** A frente de Linux recalculou as 39 e 61 amostras dos dois ensaios e conferiu os hashes dos consoles. Às 20:13:11, incorporou os resultados à [revisão de Linux](REVISAO-LINUX.md). Às 20:13:17, validou os 80 vínculos locais e leu os 21 relatórios JSON citados naquele documento. A versão conferida tinha SHA-256 `36aa57aa90f89e588d3be0efa0bf317531e16140551f73c761af2cfe157a7f2d`.

<a id="reconstrucao-um"></a>

## 46. 20:13:44–20:13:55 · Primeiro resultado da reconstrução e teste negativo do verificador

**20:13:44–20:13:45.** A equipe criou o [verificador de evidências da segunda rodada](../fase2/testes/verificar.py). O programa examina os arquivos de saída e os registros capturados anteriormente. A conferência do relatório físico usa os dados locais. Não é uma nova leitura por USB.

**20:13:52–20:13:54.** A [primeira reconstrução limpa](../fase2/registros/reproducao-20261230T201003Z.log), iniciada às 20:10:03, produziu os **14 arquivos idênticos byte a byte**. As duas compilações internas começaram às 20:10:05. Os registros específicos de cada perfil foram preservados antes da retirada da área temporária.

| Perfil | Fim | Resultado | Evidência |
|---|---|---|---|
| J33iAP | 20:13:52 | Mesmos cinco arquivos do perfil de destino. A imagem tem 4.585.832 bytes. | [Compilação](../fase2/registros/reproducao-20261230T201003Z-build-j33i-20261230T201005Z.log) · [Configuração](../fase2/registros/reproducao-20261230T201003Z-build-j33i-20261230T201005Z-configurar.log) · [Kconfig](../fase2/registros/reproducao-20261230T201003Z-build-j33i-20261230T201005Z-kconfig.log) |
| Bancada | 20:13:54 | Mesmos cinco arquivos do perfil de testes. A imagem tem 4.642.544 bytes. | [Compilação](../fase2/registros/reproducao-20261230T201003Z-build-bancada-20261230T201005Z.log) · [Configuração](../fase2/registros/reproducao-20261230T201003Z-build-bancada-20261230T201005Z-configurar.log) · [Kconfig](../fase2/registros/reproducao-20261230T201003Z-build-bancada-20261230T201005Z-kconfig.log) |

Cada perfil compreende a imagem, o arquivo de configuração, os dois DTBs e o manifesto. A pasta virtual contém mais três DTBs e seu manifesto. A igualdade reproduziu inclusive a célula de valor 1 da primeira árvore de teste de falha do watchdog. A reconstrução mede a repetibilidade das saídas, sem decidir se cada propriedade é adequada.

**20:13:55.** O [teste negativo do verificador local](../fase2/registros/verificacao-01.log) identificou 43 entradas CPIO na imagem de destino e 45 na de bancada e conferiu os dados da placa e dos cinco arquivos AFC. Ao examinar os DTBs de laboratório, recusou a célula ainda presente no DTB de teste. O erro `Propriedade booleana com valor` corresponde à inconsistência já observada no console. A leitura das evidências foi interrompida nesse ponto.

<a id="reconstrucao-dois"></a>

## 47. 20:14:05 · Correção da propriedade booleana e novas execuções

O coordenador preservou o [manifesto anterior dos DTBs virtuais](../fase2/registros/dtb-virtual-anterior.sha256) e alterou o [gerador do laboratório](../fase2/scripts/arvore-lab.sh) para produzir `laboratorio,simula-falha-wdt` sem conteúdo. O nome e a presença da propriedade foram mantidos. O [DTB de simulação de falha](../fase2/saida/virtual/j33i-lab-wdt.dtb) diminuiu quatro bytes, de 10.671 para 10.667, passando a ter SHA-256 `0448ff0b2efb8d27e5a5363a0d2bb07d78a21a9a883e8aa834ea3ff72e327b11`. Os outros dois DTBs do laboratório mantiveram seus hashes. A modificação não alterou a árvore de destino da Apple TV.

A equipe iniciou uma nova execução de 185 s no perfil de bancada com erro de registro simulado para confirmar o desaparecimento do aviso e preservar o teste do caminho de falha. Começou também a [segunda reconstrução em área limpa](../fase2/registros/reproducao-20261230T201405Z.log) com as descrições acrescentadas aos patches e a versão sem célula da propriedade de teste.

**20:14:31.** O coordenador consultou novamente, pelo GitHub, a [resposta de 22 de novembro de 2026 do autor de Velliangiri](https://github.com/codetiger/velliangiri/issues/1#issuecomment-7075212975). A resposta confirma que o autor não publicou o primeiro carregador. Essa ausência continua separando o código de suporte do kernel, que pode ser compilado e testado, da possibilidade de iniciar a Apple TV por uma rota documentada e compatível com as verificações originais.

<a id="qemu-reconstrucao"></a>

## 48. 20:14:48 · Reconstrução do emulador em pasta separada

O coordenador preparou um [segundo procedimento de reprodução, específico do QEMU](../fase2/scripts/reproduzir-emulador.sh). O [registro da reconstrução do emulador](../fase2/registros/emulador-limpo-20261230T201448Z.log) mostra nova verificação do índice assinado do Ubuntu e do arquivo `qemu_8.2.2+ds.orig.tar.xz`, SHA-256 `5e692dd20950a819ff6550cd3974e00319a93f47c0a15f808c58df1a9e4d2478`. Os 19 pacotes de desenvolvimento foram conferidos e extraídos localmente, sem instalação global.

O procedimento usa o cache de fontes e dependências em outra pasta, recompila a máquina virtual e executa o teste QTest de 496 MiB com Ethernet e perda de notificações. Também compara os três arquivos-fonte do modelo com as cópias usadas no diretório de compilação. O critério da reconstrução do QEMU é funcional e inclui a identidade desses três fontes. A comparação byte a byte das imagens Linux é feita separadamente.

<a id="inventario"></a>

## 49. 20:15:22–20:16:14 · Inventário dos ensaios e verificação antes do fim do novo teste de tempo

**20:15:22.** A conferência documental contou 150 arquivos de evidência já referenciados em `fase2/registros`. Os três manifestos dos diretórios de saída correspondiam aos 11 arquivos que enumeravam. Com os três manifestos, o conjunto tinha 14 arquivos. Naquele momento havia 22 relatórios de partida com Linux produzidos por `maquinas.py`, mais o ensaio separado por SSH. Os hashes dos 22 consoles correspondiam aos valores dos relatórios.

| Máquina e perfil | Aprovados pelo critério usado na época | Interrompidos por falha |
|---|---:|---:|
| J33i virtual, perfil de destino | 6 | 3 |
| J33i virtual, bancada | 8 | 1 |
| VExpress, perfil de destino | 2 | 0 |
| VExpress, bancada | 2 | 0 |
| **Total no momento da contagem** | **18** | **4** |

As quatro falhas foram as duas leituras de velocidade e duplex, a medição do intervalo do WDT que contava rearmes como transbordamentos e o teste de rajada que revelou uma fila de Ethernet presa. A primeira execução longa, registrada como aprovada por seu critério original, continua no total histórico de aprovações. A [revisão posterior](#wdt-correcao) corrigiu a interpretação desse resultado. A contagem histórica inclui várias versões dos kernels e do modelo de placa.

**20:15:59.** O coordenador preparou o [relatório principal](../00-RELATORIO.md), com a situação da unidade, fontes utilizadas, limites das alternativas, imagens compiladas e requisitos pendentes para um futuro ensaio de hardware e eventual uso como servidor ou TV box.

**20:16:14.** A suíte de [evidências da primeira rodada](../testes/evidencias.py) passou novamente. A [segunda execução do verificador local da fase 2](../fase2/registros/verificacao-02.log) avançou além do teste da propriedade booleana e parou com a indicação de caso final ausente, `wdt-falha`. A execução de 185 segundos com o DTB corrigido ainda estava em curso. O verificador exige resultados da árvore correspondente e ausência do aviso de propriedade com valor, por isso o ensaio das 20:09:46 com o DTB anterior não atendia a esse requisito.

<a id="wdt-final"></a>

## 50. 20:17:14 · Prova com o DTB de watchdog sem valor na propriedade booleana

A repetição iniciada às 20:14:05 passou. O [console da bancada](../fase2/registros/boot-j33i-lab-bancada-20261230T201405.261073Z.log) deixou de apresentar o aviso sobre a propriedade booleana. O marcador `WDT_LAB_EBUSY`, o retorno `-16` e a confirmação de ausência do dispositivo de watchdog continuaram presentes. Assim, o desaparecimento do aviso não foi consequência de desativar a simulação.

O [relatório das 61 amostras](../fase2/registros/boot-j33i-lab-bancada-20261230T201405.261073Z.json) identifica o novo DTB pelo hash `0448ff0b…`. A espera de 185 s correspondeu a 185,110 s no servidor, 185,10929 s no WDT e 185,10669 s no AIC. A diferença entre os dois relógios simulados foi de 2,60 ms. Não houve rearme e o contador completou uma volta natural. Ele passou de 4.288.248.276 para 3.039.061 entre as amostras de 180,69746 s e 181,10708 s do processo no servidor.

A execução completa durou 188,843 s. Os 12 casos KUnit passaram e o QEMU terminou com código zero. O histórico de `maquinas.py` passou a contar 23 execuções, sendo 19 aprovadas por seus critérios originais e quatro falhas preservadas. A sessão de SSH local ficou fora dessa contagem.

<a id="sete-provas"></a>

## 51. 20:17:42–20:17:46 · Guia de reprodução e aprovação das evidências

**20:17:42.** O coordenador concluiu o [guia da segunda etapa](../fase2/README.md). O documento distingue conferência local de arquivos, execução das máquinas virtuais, preparação das dependências, reconstrução em pastas separadas e consultas opcionais de leitura do aparelho.

**20:17:46.** A [terceira execução do verificador](../fase2/registros/verificacao-03.log) terminou com sucesso. A conferência usou a versão de cada imagem e os hashes correspondentes. A primeira falha, de representação booleana, e a segunda, de ausência da prova com o DTB atualizado, foram resolvidas sem remover a exigência de teste.

| Caso exigido pelo [verificador](../fase2/testes/verificar.py) | Evidência aprovada |
|---|---|
| Perfil de destino na VExpress | [Partida às 20:10:21](../fase2/registros/boot-vexpress-a9-j33i-20261230T201021.250411Z.json) |
| Perfil de bancada na VExpress com USB simulado | [Partida às 20:10:27](../fase2/registros/boot-vexpress-a9-bancada-20261230T201027.342909Z.json) |
| Perfil de destino na J33i virtual com Ethernet e frequência | [Partida às 20:09:47](../fase2/registros/boot-j33i-lab-j33i-20261230T200947.282056Z.json) |
| Bancada com tráfego USB e Ethernet, sem suprimir notificações | [Partida às 20:09:56](../fase2/registros/boot-j33i-lab-bancada-20261230T200956.331534Z.json) |
| Recuperação após a perda de 127 notificações | [Partida às 20:10:06](../fase2/registros/boot-j33i-lab-bancada-20261230T201006.185790Z.json) |
| Watchdog em funcionamento normal por 185 s | [Partida às 20:09:46](../fase2/registros/boot-j33i-lab-j33i-20261230T200946.858502Z.json) |
| Falha simulada de registro do watchdog por 185 s sem o aviso de propriedade | [Partida às 20:14:05](../fase2/registros/boot-j33i-lab-bancada-20261230T201405.261073Z.json) |

O verificador também aprovou a [prova local de SSH](../fase2/registros/ssh-local-20261230-201020.txt), as seis configurações QTest da versão 3 do emulador e os registros físicos de placa e integridade AFC. Além dos sete cenários da tabela, preservou 12 aprovações históricas e quatro falhas de versões anteriores. O comando de conferência local é `python3 fase2/testes/verificar.py`.

<a id="conferencia-final-kernel"></a>

## 52. 20:18:31–20:18:33 · Segunda reconstrução em pasta limpa

O [ensaio iniciado às 20:14:05](../fase2/registros/reproducao-20261230T201405Z.log) voltou a extrair e verificar os 61 pacotes. Às 20:14:07 começaram as duas compilações internas. Todas as comparações de diretórios e arquivos passaram, agora com os títulos e descrições dos patches e com o DTB de simulação de falha corrigido.

| Perfil | Fim e imagem | Evidência |
|---|---|---|
| J33iAP | 20:18:31 · 4.585.832 bytes | [Compilação](../fase2/registros/reproducao-20261230T201405Z-build-j33i-20261230T201407Z.log) · [Configuração](../fase2/registros/reproducao-20261230T201405Z-build-j33i-20261230T201407Z-configurar.log) · [Kconfig](../fase2/registros/reproducao-20261230T201405Z-build-j33i-20261230T201407Z-kconfig.log) |
| Bancada | 20:18:33 · 4.642.544 bytes | [Compilação](../fase2/registros/reproducao-20261230T201405Z-build-bancada-20261230T201407Z.log) · [Configuração](../fase2/registros/reproducao-20261230T201405Z-build-bancada-20261230T201407Z-configurar.log) · [Kconfig](../fase2/registros/reproducao-20261230T201405Z-build-bancada-20261230T201407Z-kconfig.log) |

Os 14 arquivos voltaram a ser idênticos **às referências vigentes nessa segunda execução**. Entre os dois ensaios de reconstrução, o DTB `j33i-lab-wdt.dtb` e o manifesto virtual foram atualizados. O restante do conjunto, incluindo o kernel [J33iAP](../fase2/saida/j33i/zImage), sua [descrição de hardware](../fase2/saida/j33i/s5l8947x-j33iap.dtb) e a [imagem de bancada](../fase2/saida/bancada/zImage), conservou os mesmos hashes.

<a id="pacote"></a>

## 53. 20:18:32 · Preparação da entrega acumulada

O [programa de empacotamento](../fase2/scripts/entrega.py) separa os documentos, scripts, registros e artefatos das áreas privadas de compilação. O procedimento confere nomes e tipos de arquivo, rejeita links simbólicos e material sensível, interpreta os JSONs, verifica a sintaxe de Python e shell e confere os links internos dos documentos. Na presença do ZIP original, também confere seu SHA-256 e compara os 113 arquivos preservados da primeira rodada.

O fluxo da entrega inclui o manifesto interno `MANIFESTO.sha256`, a validação do CRC, a comparação dos nomes e conteúdos de cada entrada e a extração numa nova pasta, sem `.trabalho`. As provas de evidência das duas rodadas são executadas a partir dessa extração, sem conexão ao aparelho. A opção `--ensaio` usa uma cópia temporária. A opção `--conferir` compara um ZIP já montado com os arquivos correntes do projeto.

<a id="zip-previo"></a>

## 54. 20:18:33–20:18:53 · Primeiras montagens temporárias do ZIP

**20:18:33–20:18:38.** O [primeiro ensaio de empacotamento](../fase2/registros/zip-ensaio-01.log) confirmou os 113 arquivos da primeira rodada e foi interrompido ao encontrar no índice deste diário o link `#sete-provas` sem destino. O documento estava em edição e o índice havia sido atualizado antes da inclusão da seção correspondente. A verificação detectou essa diferença transitória. A [seção com o identificador correto](#sete-provas) foi incluída e a checagem do vínculo foi mantida.

**20:18:49–20:18:53.** O [segundo ensaio em pasta temporária](../fase2/registros/zip-ensaio-02.log) preservou os 113 arquivos históricos, validou 727 vínculos internos na versão daquele momento, conferiu a extração e executou com sucesso os verificadores de evidências das duas rodadas. O ZIP provisório continha 334 arquivos incluindo o manifesto e tinha 20.343.246 bytes. O hash daquele ensaio identifica exclusivamente sua cópia temporária. A inclusão de novos resultados e registros altera o pacote final.

<a id="qemu-limpo"></a>

## 55. 20:18:51–20:19:09 · Verificação funcional do QEMU reconstruído

**20:18:51.** O [procedimento iniciado às 20:14:48](../fase2/registros/emulador-limpo-20261230T201448Z.log) concluiu a [compilação independente do QEMU 8.2.2](../fase2/registros/emulador-limpo-20261230T201448Z-emulador-20261230T201454Z.log), iniciada às 20:14:54. O Ninja completou 1.780 tarefas. A nova cópia reconheceu a placa `j33i-lab`. A execução de QTest com 496 MiB, Ethernet interna e supressão de notificações passou nas 1.492 verificações, com 2.491 comandos em 12 grupos e saída zero. O [relatório individual](../fase2/registros/emulador-limpo-20261230T201448Z-qtest-20261230T201851290548Z.json) e o [registro dos comandos e respostas](../fase2/registros/emulador-limpo-20261230T201448Z-qtest-20261230T201851290548Z.log) foram copiados antes da retirada da área de compilação.

A comparação com o [ensaio de referência de 20:07:57](../fase2/registros/qtest-20261230T200757038129Z.json) confirmou os hashes dos três fontes do modelo, de suas cópias na árvore de compilação e do programa de teste. Coincidiram a configuração, os totais, os resultados de cada grupo e o comportamento do WDT e da supressão de avisos de Ethernet. O SHA-256 do registro de comandos reproduzido correspondeu ao valor armazenado no JSON.

**Os binários do QEMU diferiram.** O SHA-256 do primeiro executável começava por `a20dd1b6…` e o do executável criado em pasta independente por `4daf1ca5…`. A verificação demonstrou equivalência funcional no cenário testado. Somente os conjuntos de saídas da reconstrução do Linux foram demonstrados idênticos byte a byte às suas respectivas referências.

**20:19:09.** O coordenador atualizou o [relatório principal](../00-RELATORIO.md) com os resultados disponíveis e preservou os registros dos dois primeiros ensaios de ZIP no projeto.

<a id="controles-finais"></a>

## 56. 20:19:25–20:19:45 · Auditoria das evidências e execução sem rede

**20:19:25.** A [quarta execução do verificador](../fase2/registros/verificacao-04.log) passou depois da inclusão de duas exigências adicionais. O programa conferiu a lista das 14 comparações de arquivos na segunda reconstrução do Linux e o vínculo entre o relatório e o registro de comandos da execução independente das 1.492 verificações de QTest. As duas verificações se somam às imagens, ao CPIO, aos relatórios físicos, aos sete cenários de Linux, ao ensaio de SSH e às seis configurações do QTest da versão 3.

**20:19:37–20:19:43.** O [programa de controles](../fase2/testes/controles.py) criou uma cópia temporária do material. O primeiro controle positivo verificou o conjunto íntegro. Depois, para cada caso, o programa alterou um único arquivo da cópia, exigiu a rejeição pelo motivo previsto e repôs o conteúdo anterior. O [registro dos controles](../fase2/registros/controles-01.log) mostra que as sete alterações foram identificadas e que o controle positivo final voltou a passar.

| Alteração realizada exclusivamente na cópia de teste | Motivo de rejeição verificado |
|---|---|
| Truncar a imagem do perfil J33iAP | Hash da imagem divergente. |
| Truncar o DTB virtual com Ethernet | Hash da árvore divergente. |
| Truncar o console da partida de bancada de 20:09:56 | Conteúdo do console diferente do registrado no JSON. |
| Retirar o relatório da partida de recuperação da fila de 20:10:06 | Cenário obrigatório ausente. |
| Retirar o relatório da consulta da placa de 20:11:07 | Imagem sem o relatório de conferência física correspondente. |
| Truncar o registro do QTest independente | Registro da reconstrução do emulador inconsistente. |
| Truncar o relatório da segunda reconstrução dos kernels | Lista incompleta dos arquivos comparados. |

**20:19:41–20:19:45.** A segunda modalidade do [programa de teste local](../fase2/testes/ssh-local.py) usou `--somente-console`. A VExpress recebeu o kernel J33iAP da segunda rodada. O [relatório](../fase2/registros/ssh-local-20261230-201941.txt) confirmou o console em 2,50 s, CPU ARMv7, placa virtual, diagnóstico e desligamento. O [registro do console](../fase2/registros/ssh-local-20261230-201941.log) documenta a execução sem interface de rede, sem SSH e sem acesso à chave do projeto.

<a id="fechamento"></a>

## 57. Fechamento e situação da unidade

O [programa de entrega](../fase2/scripts/entrega.py) gera e testa o pacote acumulado `entrega/AppleTV-A1469-fase2.zip`. O próprio pacote contém o manifesto de seus arquivos. O SHA-256 definitivo do ZIP fica em `entrega/AppleTV-A1469-fase2.zip.sha256`. Os demais comprovantes de fechamento ficam na pasta `entrega/`, fora do pacote. Assim, o registro da última conferência pode identificar o arquivo já fechado sem alterar o conteúdo cujo hash foi calculado. Os comprovantes dos ensaios temporários identificam apenas aquelas versões intermediárias.

**Até o fechamento deste diário**, o Linux iniciou no QEMU. A Apple TV física foi identificada e respondeu às consultas do sistema Apple pelo USB. Os cinco arquivos enviados na primeira etapa foram relidos como dados comuns e permaneceram íntegros. Os kernels novos, DTBs e testes desta segunda etapa ficaram no servidor. Não houve instalação de Linux na unidade, gravação de partições, restauração, remoção do sistema Apple ou comprovação de partida autônoma. O [relatório do projeto](../00-RELATORIO.md) reúne os requisitos ainda pendentes para um primeiro ensaio em RAM no hardware, validação dos periféricos, persistência e eventual substituição do sistema original.
