# Linux na Apple TV A1469

Pesquisa e testes em 30/12/2026 · [Resumo](../README.md) · [Histórico das tentativas](DIARIO.md) · [Como conferir](REPRODUCAO.md)

> **Atualização de 01/01/2027:** leia primeiro a [estratégia de substituição](ESTRATEGIA-SUBSTITUICAO.md). Este documento permanece como pesquisa histórica. O commit `51f7780` do Velliangiri, já fixado pelo projeto, contém NAND/FTL com escrita, UBI e `nandboot`, contrariando a conclusão anterior de que não havia administração independente da memória interna publicada. O objetivo agora exige Linux-only sem XNU no cold boot; as rotas `kloader` abaixo são evidências de bootstrap, não de substituição completa.

**Há relatos de Linux nativo nesta revisão da Apple TV.** O resultado mais próximo do objetivo é o do ramo J33i do Project Cascadia, que relata uma partida com o computador desconectado. Ainda assim, usou um aparelho previamente preparado e parte da inicialização da Apple. O Velliangiri disponibiliza os drivers e o empacotamento que usamos, mas o autor confirmou que a etapa anterior ao pacote ficou de fora. Nenhuma das fontes consultadas forneceu uma instalação autônoma integral que pudéssemos aplicar pelo serviço USB normal desta unidade.

O dono autorizou descartar o conteúdo antigo, dispensa backup e quer um Linux leve. A instrução mais recente é **preservar o sistema Apple até instalar com sucesso o substituto**. O teste de aceitação adotado exige que o novo sistema inicie fisicamente após desligar e religar o aparelho. Para remover algo do armazenamento, também é preciso demonstrar que o novo sistema dispensa aquele componente.

## Qual placa está na bancada

A [identificação da Apple](https://support.apple.com/pt-br/101605) distingue a revisão A da outra Apple TV de terceira geração e identifica a porta micro-USB de serviço. A [tabela de dispositivos do libirecovery](https://cgit.libimobiledevice.org/libirecovery.git/tree/src/libirecovery.c?id=afd16aca61a611cdac8595ec5d3dd0e6fabbdb8c) e o [catálogo da The Apple Wiki](https://theapplewiki.com/wiki/Apple_TV_%283rd_generation%29) permitem ligar o modelo externo ao chip. O servidor leu a identidade em modo normal e também os códigos do chip e da placa [durante a recuperação](../registros/recuperacao.log).

| Modelo | Produto | Placa | Chip e placa | Aplicação neste projeto |
|---|---|---|---|---|
| A1469, 2013 | `AppleTV3,2` | `J33iAP` | `0x8947`, `0x00` | Combinação conferida no USB e no diagnóstico. |
| A1427, 2012 | `AppleTV3,1` | `J33AP` | `0x8942`, `0x08` | Outra placa. O verificador recusa essa identidade. |

**Leituras do aparelho.** O [relatório obtido depois do ciclo de alimentação](../registros/aparelho-20261230T191626Z.json) identifica CPU ARMv7f, Cortex-A9 com um núcleo, frequência declarada de 850 MHz e referência de 24 MHz. A família do chip também consta da [tabela de SoCs do Asahi](https://asahilinux.org/docs/hw/soc/soc-codenames/). O USB negociou 480 Mb/s. Essa taxa mede o enlace, sem indicar a velocidade de leitura da memória interna. A capacidade lógica reportada foi de 7.927.234.560 bytes, dos quais 6.523.650.048 pertencem à área de dados. A conexão de rede observada correspondia à interface Ethernet. O produto oferece Ethernet 10/100 e HDMI.

**Versão em execução.** O cliente USB leu `ProductVersion 8.4.4`, `BuildVersion 12H1006` e `iBoot-2261.30.37` antes e depois do reinício. A [tabela de atualizações da terceira geração](https://theapplewiki.com/wiki/OTA_Updates/Apple_TV/7.9) associa esses campos a Apple TV Software 7.9, de 14/03/2022. Nas referências que usam nomes diferentes, o código de compilação e a leitura direta prevalecem.

**Memória.** A [ficha da revisão A](https://everymac.com/systems/apple/apple-tv/specs/apple-tv-3rd-generation-early-2013-specs.html) informa 512 MB. O [DTS do Velliangiri](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/arch/arm/boot/dts/apple/s5l8947x-j33iap.dts) oferece ao Linux uma janela de 496 MiB a partir de `0x80000000`, com 8 MiB reservados para vídeo dentro dela. Na [árvore Apple](../registros/memoria-consulta.log), o nó de memória devolveu dois zeros. A [segunda consulta](../registros/memoria-diagnostico.log) confirmou a arquitetura, sem informar a capacidade. Assim, os 512 MiB configurados no emulador são uma escolha de teste. A RAM utilizável no aparelho sob Linux continua sem medição.

## Quem relatou execução nativa

### Harishankar N. (codetiger) e Velliangiri

No [relato original de 25/10/2026](https://github.com/codetiger/blog/blob/abd7fe5cd9a27fcbdaa8dc1f074dd7cddd53c415/src/content/posts/booting-mainline-linux-on-a-13-year-old-apple-tv-3.mdx), o autor descreveu Linux 6.12 em RAM, console via HDMI e acesso por Ethernet e SSH. O sistema Apple já preparado participava do início. O autor relatou 3 min 38 s da partida a frio até o SSH. É um tempo de outra bancada. O artigo pôde ser conferido no fonte do blog após falhar o acesso à página publicada.

A releitura de 31/12/2026 detalhou a cadeia: `etasonATV` aplica um jailbreak untethered, `kloader` usa `tfp0`, `pin` mantém os registros Linux em páginas físicas com `mlock`, e `stage1` entra pelo retorno da suspensão. **O sucesso publicado não usa a entrega volátil SecureROM → iBSS → iBEC.** A rota exige instalação persistente no sistema Apple, que não foi autorizada ou executada neste projeto.

O autor [indicou o repositório do código](https://github.com/codetiger/blog/issues/3). A [revisão usada aqui](https://github.com/codetiger/velliangiri/tree/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d), de 06/11/2026, tem suporte para a série 7.3 e uma árvore própria da J33iAP. O projeto aplica um conjunto de alterações sobre o Linux oficial. Compilar apenas o Linux genérico para ARMv7 deixaria de fora o suporte de placa fornecido por esse projeto.

Os [testes de desempenho do projeto](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/docs/benchmarks.md) cobrem 6.12.79 e 7.3.1. O [relatório do hardware](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/docs/progress.md) documenta Ethernet, USB periférico, HDMI, áudio e experimentos com memória interna. Ainda registra dificuldades com o decodificador H.264/MPEG-4 e com a porta micro-USB externa em modo host. O suporte anunciado pelo autor não equivale a testes nesta placa ou a todos esses recursos habilitados na nossa imagem.

**O que falta.** Na [resposta de 22/11/2026](https://github.com/codetiger/velliangiri/issues/1#issuecomment-7075212975), o autor explicou que não publicou o carregador do primeiro estágio porque os caminhos que conhece dependem de firmware que não pode redistribuir. A parte de inicialização incluída no pacote já pressupõe que outro componente tenha preparado a memória e transferido o controle. Ter um arquivo chamado `boot-bundle` não preenche essa lacuna.

### evnchn-agentic e o ramo J33i do Project Cascadia

A [adaptação para AppleTV3,2](https://github.com/evnchn-agentic/Project-Cascadia/tree/d48217cf9e77fd46feee04465b2a45e7964a61a6) é um ramo do [Project Cascadia de rzxvx](https://github.com/rzxvx/Project-Cascadia). O texto de abertura, a captura HDMI e as [notas específicas da J33i](https://github.com/evnchn-agentic/Project-Cascadia/blob/d48217cf9e77fd46feee04465b2a45e7964a61a6/docs/UPSTREAMING-j33i.md) são mais úteis que as seções herdadas sobre iPad. O responsável relata Linux 6.12 carregado do armazenamento interno sem computador, com iBoot ainda no percurso, Ethernet, tela 1080p, som HDMI, controle infravermelho e gráficos SGX543 com OpenGL ES 2.0.

Três resultados delimitam o que se pode concluir.

* O [teste com raiz NFS](https://github.com/evnchn-agentic/Project-Cascadia/commit/2f28776ca47d6b9e856138e59e88497b06db4838) mostra uma maneira de manter arquivos do Linux em outro servidor via Ethernet depois que o kernel já está em execução. A disponibilidade desses arquivos não dá início ao kernel.
* O [registro da pesquisa sobre a NAND](https://github.com/evnchn-agentic/Project-Cascadia/commit/12beed4b4661c9df1efe6602a827836595c69aa6) não demonstra, nessa revisão, que o Linux consiga administrar de forma independente a memória flash da J33i. Carregar um arquivo salvo pelo sistema anterior é uma operação distinta de instalar um novo sistema de arquivos permanente.
* A [demonstração de gráficos](https://github.com/evnchn-agentic/Project-Cascadia/commit/9316cf18b3f1248bdb7090d2ab23fb73cee98fff) e a [medição de vídeo por software](https://github.com/evnchn-agentic/Project-Cascadia/commit/8259bb9b9bcfd94ffdc24afd160032028f02895d) avaliam tarefas diferentes. Uma interface gráfica fluida não garante reprodução de vídeo.

### Como foram filtrados os demais resultados

Foram cruzados modelo, identificador de produto, placa, processador, compilação do firmware e termos de inicialização e armazenamento. A triagem deu preferência a código específico da revisão A, históricos de alterações, registros de console e relatos do responsável. Menções em catálogos, cópias de documentação e testes conduzidos no computador foram classificados separadamente.

| Resultado encontrado | Por que não resolve a instalação neste aparelho |
|---|---|
| [Orchard Linux para A1469](https://orchardlinux.org/devices/apple-tv-3rd-generation-rev-a/) e [matriz do projeto](https://github.com/OrchardLinux/orchard/blob/main/docs/compatibility.md) | O estado consultado era de identificação da placa, sem imagem pronta ou árvore compilada para esta revisão. |
| [A5Linux](https://github.com/redneck7194/a5linux) | Trabalho anterior no A5 de outro equipamento, com chip 8942. A família A5 foi uma pista de busca, insuficiente para selecionar a placa. |
| [R8s6](https://github.com/R8s6/Linux-on-Apple-TV-3) | Na consulta, o README era o mesmo objeto Git do Velliangiri. Contamos uma fonte de evidência. |
| [Outra adaptação do Cascadia](https://github.com/muhammadfikri-dev/project-cascadia-apple-linux) | O estado experimental para Apple TV não trouxe uma demonstração independente de substituição integral no modelo e firmware em questão. |
| [OSMC](https://osmc.tv/2015/11/osmc-arrives-for-original-apple-tv/) e [fim do suporte à primeira Apple TV](https://osmc.tv/2017/09/saying-goodbye-to-apple-tv/) | Material sobre o modelo original. As imagens de instalação dessa plataforma não se aplicam ao A5 ARMv7. |
| [Asahi Linux](https://asahilinux.org/about/) | O projeto tem como alvo Macs com Apple Silicon a partir do M1. Sua tabela de chips é uma referência útil para identificar a CPU. |
| [Visualização de VNC por Kodi](https://github.com/evnchn-utilities/mjpeg-vnc-viewer) e acesso remoto por SSH ao software original | Ver um desktop ou obter um terminal não identifica o kernel que está executando no aparelho. Um projeto para o mesmo 12H1006 também citava um kernel Linux no computador, sem demonstrar Linux na Apple TV. |

## Por que o USB não concluiu a instalação

A [Apple descreve a porta de serviço](https://support.apple.com/pt-br/108807) e o [efeito de uma restauração na terceira geração](https://support.apple.com/pt-br/108897). A restauração reinstala o software Apple. A [documentação da App Store](https://support.apple.com/pt-br/102348) também exclui a terceira geração da loja. Uma propriedade sobre instalação de aplicativos não estabelece permissão para trocar o kernel.

O [guia de segurança da Apple](https://help.apple.com/pdf/security/en_US/apple-platform-security-guide.pdf#page=30) descreve a arquitetura compartilhada de inicialização verificada. A [descrição de iPhone e iPad](https://support.apple.com/guide/security/boot-process-for-ipad-and-iphone-devices-secb3000f149/web) explica o papel das assinaturas nessa família e serve como contexto, sem especificar o procedimento para a J33i. Para esta placa, a referência mais direta é a resposta do mantenedor do Velliangiri. A pesquisa não identificou um instalador Linux autorizado para o A1469 nem uma opção documentada de partida por mídia externa.

O servidor abriu uma sessão de confiança com o [libimobiledevice](https://libimobiledevice.org/) e usou o [cliente AFC 1.4.0](https://github.com/libimobiledevice/libimobiledevice/blob/1.4.0/tools/afcclient.c). Nesse serviço, a barra inicial de `/Linux-A1469` indica a raiz da área exposta para troca de arquivos. O servidor não recebeu uma unidade de bloco nem acesso administrativo ao sistema. Não há uma operação AFC para escolher um novo kernel de inicialização.

No reinício comum com o micro-USB ligado, o servidor viu o aparelho sair do modo normal e entrar em recuperação. O dono então o ligou sem USB, aguardou e reconectou. A unidade voltou com a mesma compilação Apple e os cinco arquivos intactos. O servidor não entregou uma imagem de firmware ao modo de recuperação. Não houve um teste de rejeição de assinatura do Linux. Não se tentou contornar a verificação de assinaturas, formatar a NAND ou restaurar o sistema.

## Estratégia adotada e resultado

| Etapa | Critério verificável | Resultado em 30/12/2026 |
|---|---|---|
| Acesso | Obter sessão confiável e conferir placa e CPU | Atingido via USB após trocar o cabo e atualizar o cliente local. |
| Compatibilidade | Comparar dados físicos com o DTB do Linux | 15 primeiras faixas de registradores e 12 listas de interrupções conferem. Esses dados não testam os drivers. |
| Construção | Gerar kernel, árvore da placa, sistema inicial mínimo e pacote | Atingido com Linux 7.3.11, ARMv7, BusyBox e Dropbear. |
| Execução de controle | Iniciar a mesma imagem de kernel em CPU ARM compatível | Atingido em [QEMU VExpress](https://www.qemu.org/docs/master/system/arm/vexpress.html), com o DTB virtual. A VM não emula o A5 da Apple TV. |
| Transferência | Conferir o conteúdo do aparelho antes e depois de desligar | Atingido. Três leituras completas. Uma consulta intermediária a `devinfo` falhou antes da leitura. |
| Partida física Linux | Observar o console da placa, a versão do Linux e uma resposta a comandos | Pendente. A etapa de carga inicial não está disponível por uma interface autorizada identificada. |
| Operação autônoma | Partir da tomada sem o servidor fornecendo o kernel e verificar que o sistema continua utilizável | Pendente. O sistema inicial de teste usa RAM volátil. |
| Substituição integral | Demonstrar que o novo sistema independe de cada parte a remover e mantém os dados que precisar entre partidas | Pendente. O sistema Apple permanece instalado por instrução do dono. |

O perfil de teste desativa a pilha de armazenamento interno antes de se conhecer o comportamento dos drivers na unidade. É uma escolha local reversível para o primeiro teste. Não há exigência de preservar dados antigos depois de uma substituição comprovada. A área AFC recebeu só a pasta do projeto. O pareamento estabeleceu uma relação de confiança com o servidor. Não foi feito backup do conteúdo da Apple TV.

## Qual uso vale testar primeiro

**Servidor leve por Ethernet.** Se a partida física ficar disponível, começar por um serviço de baixa carga, por exemplo um painel de estado na rede local. Medir RAM livre, estabilidade da Ethernet, temperatura e recuperação após falta de energia. Persistência de configurações e registros exige armazenamento confiável. A imagem atual mantém a raiz em RAM e deixa o acesso de diagnóstico do perfil físico restrito ao USB, sem serviço aberto na LAN.

**TV box.** No teste de H.264 do [ramo J33i](https://github.com/evnchn-agentic/Project-Cascadia/commit/8259bb9b9bcfd94ffdc24afd160032028f02895d), a decodificação por CPU de material a 30 quadros/s, sem contabilizar a composição e a exibição, atingiu os seguintes valores aproximados.

| Resolução | Taxa do vídeo | Decodificação medida pelo autor |
|---|---:|---:|
| 854 × 480 | 1,2 Mb/s | 60 quadros/s |
| 1280 × 720 | 2,5 Mb/s | 29 quadros/s |
| 1920 × 1080 | 5 Mb/s | 14 quadros/s |

O teste deixa pouca margem para 720p30 e fica abaixo do necessário para 1080p30 por CPU. A imagem local foi feita para diagnóstico e não inclui player, áudio nem aceleração de vídeo. Por isso a opção de servidor leve é a mais promissora depois que houver uma partida nativa demonstrada.
