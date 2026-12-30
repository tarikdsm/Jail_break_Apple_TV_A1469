# Diário de execução da Apple TV A1469

**30 de dezembro de 2026 · Horários em UTC · Servidor `bosgame`**

[Resumo do projeto](../README.md) · [Pesquisa e estratégia](PESQUISA.md) · [Guia de reprodução](REPRODUCAO.md)

Este diário acompanha a tentativa de reaproveitar uma Apple TV de 3ª geração, revisão A. O primeiro marco é iniciar um kernel Linux no aparelho. Às 19:22:22 o usuário esclareceu o objetivo final de substituir o sistema antigo por um Linux leve que inicie sozinho ao ligar a tomada. Às 19:23:11, determinou que o sistema Apple seja mantido até o sucesso da instalação do substituto na unidade real. Um servidor doméstico ou uma TV box seria uma etapa posterior.

**A Apple TV recebeu o kernel como arquivo. O Linux iniciou somente no QEMU.** Falta uma forma disponível de entregar o controle da CPU da placa ao pacote ARM, limitação descrita pelo [autor da adaptação](https://github.com/codetiger/velliangiri/issues/1). Uma evidência de execução física seria obter, no console da unidade, o modelo `S5L8947X j33iap` e a versão do kernel iniciado. O perfil dessa placa também imprime o marcador `ATV_RAM_INIT_J33I` no console inicial.

| Onde foi feita a verificação | O que se observou |
|---|---|
| Apple TV física | A troca do cabo permitiu o acesso USB. O servidor validou o pareamento, leu o modelo, a versão do sistema e a árvore de hardware. A unidade recebeu cinco arquivos em `/Linux-A1469` pelo serviço de dados AFC. O servidor confirmou os 9.884.830 bytes antes e depois de a Apple TV ser desligada da tomada. |
| Rede local | A identidade anunciada pelo AirPlay coincidiu com a identidade Ethernet lida via USB. A conexão SSH foi recusada. |
| Servidor | O kernel ARMv7 recebeu os drivers específicos da placa, um sistema mínimo em RAM e uma configuração para testar a mesma `zImage` em uma segunda placa. A reconstrução em nova pasta de objetos gerou os mesmos cinco arquivos e o mesmo manifesto, byte a byte. |
| QEMU | A imagem iniciou na ARM Versatile Express V2P-CA9 emulada. Passaram os testes integrados com SSH e o ensaio isolado pelo console. O console, os temporizadores e o controlador de rede da VExpress diferem dos da Apple TV. |
| Reinício da unidade física | Com o cabo conectado, o aparelho reapareceu em modo de recuperação `05ac:1281` às 19:12:29. Após a desconexão, voltou ao modo normal `05ac:12a7` às 19:15:36, com o sistema Apple e o pareamento preservados. |
| Inicialização física | O pareamento oferece diagnósticos. Ele não autoriza iniciar um kernel alternativo. Não houve restauração, substituição do sistema de inicialização nem comprovação de um boot Linux nesse aparelho. |
| Substituição integral | O usuário dispensa backup dos dados antigos e autoriza a remoção do sistema Apple somente após instalar e comprovar o funcionamento do substituto na unidade física. O sistema Apple foi mantido. Nenhum conteúdo pessoal foi copiado para backup. |

## Linha do tempo

| Horário UTC | Etapa e evidência principal |
|---|---|
| 18:57:34 | [Pedido inicial e inventário do servidor](#inicio). |
| 18:57:49 | [Pesquisa dos modelos e projetos](#pesquisa). |
| 18:58:10 | [Monitor de conexões USB](#inicio). |
| 18:58:48 | [Seleção do código, do kernel e das dependências](#fontes). |
| 19:00:15 | [Aparelho reconhecido com outro cabo](#usb). |
| 19:00:53 | [Primeira falha da sessão de pareamento](#pareamento). |
| 19:02:50 | [Falhas de aplicação do quarto patch e correção](#kernel). |
| 19:03:00 | [Pareamento confirmado com o cliente atualizado](#pareamento). |
| 19:03:28 | [Primeira compilação](#kernel). |
| 19:03:35 | [Diagnóstico direto da placa](#placa) e [checagem da rede](#rede). |
| 19:05:13 | [Primeiro sistema em RAM](#ram). |
| 19:05:43 | [Início dos ensaios de boot virtual](#qemu). |
| 19:06:48 | [Pedido para documentar tudo desde o início](#documentacao). |
| 19:07:19 | [Primeira conexão SSH à VM](#primeira-vm). |
| 19:09:03 | [Teste integrado de console, SSH, memória e desligamento](#teste-vm). |
| 19:09:27 | [Acesso ao serviço AFC do aparelho](#afc). |
| 19:10:32 | [Comparação de 15 blocos do equipamento com o DTB](#afc). |
| 19:11:15 | [Validação do conteúdo do pacote](#imagem). |
| 19:11:40 | [Cópia de cinco arquivos para o armazenamento da unidade e leitura de volta](#copia). |
| 19:12:06 | [Segunda leitura e reinício físico observado por USB](#reinicio). |
| 19:12:29 | [Aparecimento do modo de recuperação e tentativa de diagnóstico](#reinicio). |
| 19:14:01 | [Registro dos hashes dos 61 pacotes e conferência das fontes](#conferencia). |
| 19:14:41 | [Fim da janela de reinício e verificação de retorno por leitura](#retorno). |
| 19:15:36 | [Aparelho em modo normal e novas tentativas de leitura AFC](#persistencia). |
| 19:16:28 | [Persistência dos cinco arquivos confirmada após o ciclo de alimentação](#persistencia). |
| 19:17:18 | [Reconstrução em diretório novo e limite inicial do descompactador XZ](#reconstrucao). |
| 19:19:11 | [Segunda consulta de memória da Apple TV e distinção entre RAM declarada e observada](#memoria). |
| 19:20:14 | [Diferença na primeira reconstrução concluída](#divergencia). |
| 19:20:19 | [Verificação independente da imagem e dos registros preservados](#evidencias). |
| 19:20:24 | [Análise das diferenças entre os binários](#origem-diferencas). |
| 19:21:41 | [Terceira reconstrução com ajuste dos caminhos registrados pelo compilador](#segunda-compilacao). |
| 19:22:22 | [Objetivo esclarecido pelo usuário e critérios para a substituição integral do sistema](#substituicao). |
| 19:23:11 | [Condição expressa para remover o sistema Apple](#preservacao). |
| 19:24:05 | [Reconstrução idêntica aos arquivos de referência](#sucesso-reconstrucao). |
| 19:24:14 | [Consolidação das referências e limites da pesquisa](#mapa-pesquisa). |
| 19:24:22 | [Segunda validação estática e segundo teste integrado da VM](#reteste). |
| 19:25:00 | [Preservação das evidências e limpeza dos diretórios temporários](#arquivamento). |
| 19:25:27 | [Ajustes do teste de reinício e execução virtual somente pelo console](#somente-console). |
| 19:25:59 | [Endereços de origem dos pacotes e nova conferência da rede](#origens). |
| 19:26:45 | [Nove cenários com USB simulado e terceiro ensaio integrado da VM](#simulacoes). |
| 19:27:19 | [Preparação do ambiente com pacotes locais e repetição do teste sem rede](#offline). |
| 19:28:34 | [Resumo da entrega e instruções de reprodução](#guias). |
| 19:29:21 | [Criação do ZIP e ensaio em pasta vazia](#entrega). |
| 19:29:49 | [Último diagnóstico físico e estado de encerramento](#encerramento). |

## Como ler o registro

Os horários são aproximados quando a única evidência é a saída do terminal. Os eventos do USB têm horário registrado pelo servidor. As pesquisas, os downloads, a compilação e os testes se sobrepuseram. Os trechos em Bash reproduzem verificações ou resumem sequências repetidas. O diretório de referência é `/home/tarik/Projetos/Apple_TV_antigo`.

Os passos que precederam a criação dos arquivos de log e os erros que ficaram só no terminal foram reconstruídos a partir do histórico desta conversa. Quando falta a saída original, o diário resume o resultado observado na sessão. Alguns scripts redirecionaram a saída de novas execuções aos mesmos arquivos de log. Assim, o log disponível pode mostrar o sucesso final de uma etapa que falhou antes. Foram omitidos números de série, endereços físicos, identificadores de pareamento, chaves e dados dos demais dispositivos da rede. Os hashes SHA-256 referem-se a arquivos, sem identificar a unidade.

<a id="inicio"></a>

## 1. 18:57–18:59 · Verificação física e primeira reconexão

**18:57:34.** O usuário informou que uma Apple TV A1469 antiga estava na tomada e conectada por USB. Disse que o conteúdo interno podia ser descartado e pediu pesquisa abrangente, planejamento e uma tentativa real de acesso e instalação do Linux.

**18:57:34–18:57:41.** A pasta do projeto estava vazia, sem repositório Git inicializado. A consulta às instruções locais e dos diretórios superiores não encontrou nenhum arquivo `AGENTS.md` aplicável nesse ponto. O servidor executava Ubuntu 24.04.5 LTS x86-64, Linux `6.8.0-155-generic`. A verificação de virtualização retornou `none`. Havia 16 processadores lógicos, 28 GiB de RAM e cerca de 394 GiB livres no sistema de arquivos do projeto. A sessão era de usuário comum.

```bash
pwd
ls -la
git status --short --branch
uname -a
cat /etc/os-release
id
systemd-detect-virt
nproc
free -h
df -h .
lsusb
lsusb -t
lsusb -d 05ac:
systemctl is-active usbmuxd
```

**18:57:41–18:57:44.** O fabricante USB `05ac` não apareceu em `lsusb` nem em `/sys/bus/usb/devices`. Os controladores e outros periféricos estavam visíveis. O histórico do kernel continha conexões anteriores de outros dispositivos, porém nenhuma conexão recente da Apple TV. Essas conexões anteriores, incluindo a de uma unidade USB removida em 28 de dezembro, precederam o projeto e foram apenas lidas no diário do sistema. O serviço `usbmuxd` estava instalado e inativo. Faltavam os executáveis `ideviceinfo`, `idevice_id` e `irecovery`.

O diagnóstico separou três condições. Primeiro era necessário que o kernel do servidor detectasse a interface física. Depois, `usbmuxd` poderia disponibilizar os serviços da Apple em modo normal. Algumas consultas desses serviços ainda exigiriam uma sessão pareada. O teste negativo do primeiro nível explica por que a investigação se concentrou no cabo antes de tentar corrigir a biblioteca do cliente.

**18:57:52–18:58:07.** Foi solicitada a sequência indicada pela [Apple para a conexão de serviço da 3ª geração](https://support.apple.com/pt-br/108807). Desligar HDMI e alimentação, ligar o micro-USB diretamente ao servidor e então religar a alimentação. Às 18:57:57, o usuário respondeu “Reconectei nessa ordem”. Repetiram-se as leituras de USB e do diário, ainda sem qualquer evento de conexão ou erro. As portas livres apareciam como `not attached`, os controladores aceitavam dispositivos por padrão e não havia socket ativo em `/run/usbmuxd`.

```bash
journalctl -k -b --since '2026-12-30 18:50:00' --no-pager -o short-iso \
  --grep='usb|xhci|apple|insufficient power' | sed -E 's/SerialNumber: .*/SerialNumber: (omitido)/'
grep -lix 05ac /sys/bus/usb/devices/*/idVendor
cat /sys/bus/usb/devices/usb*/authorized_default
cat /sys/bus/usb/devices/usb*/[0-9]*:*/usb*-port*/state
test -S /run/usbmuxd
command -v ideviceinfo idevice_id idevicepair irecovery
```

**18:58:10.** Iniciou-se um monitor de eventos USB, limitado a 1.800 segundos, com filtro para a Apple. O objetivo era capturar conexões que durassem menos que o intervalo entre duas consultas. O [registro de eventos](../registros/eventos-apple-usb.log) preserva as linhas de `add`, `bind`, `remove` e `unbind` relacionadas à interface.

```bash
timeout 1800s stdbuf -oL udevadm monitor --kernel --subsystem-match=usb --property |
  awk '/^KERNEL/ {line=$0}
       /^PRODUCT=/ && /^(PRODUCT=5ac\/|PRODUCT=05ac\/)/ {
         print strftime("%FT%TZ",systime(),1), line, $0
         fflush()
       }'
```

**18:58:32–18:59:44.** Como o servidor continuava sem registrar a Apple TV, foi pedido outro cabo micro-USB comprovadamente capaz de transmitir dados. Também foram sugeridos o teste de outra porta, um dispositivo de controle e a observação da luz frontal. Perguntou-se se a Apple TV estava na rede por Ethernet ou Wi-Fi. O usuário confirmou a troca do cabo às 19:00:44. O software permitiu confirmar a identidade Ethernet mais tarde. Não houve confirmação de troca de porta ou do estado do LED nessa etapa.

<a id="pesquisa"></a>

## 2. 18:57–19:04 · Pesquisa e escolha da estratégia

Entre 18:57:49 e 18:58:18, a pesquisa começou com o número do modelo e se estendeu a `AppleTV3,2`, `J33iAP`, `j33i`, `s5l8947x`, `Apple A5`, `armv7`, `Linux kernel`, `device tree`, `Linux 6.12`, `Linux 7.3` e `12H1006`. Foram consultados buscadores, repositórios públicos, históricos e discussões dos autores. Às 18:58:19, a primeira consulta programática ao GitHub retornou campos vazios porque o resultado tinha outra estrutura. Às 18:58:22, a segunda usou os nomes dos campos efetivamente retornados e permitiu localizar os projetos. Entre 18:58:27 e 18:58:59, foram comparados os READMEs, os arquivos da placa, as notas do Cascadia e os scripts do Velliangiri. Entre 18:59:51 e 19:00:09, as buscas nas discussões do GitHub esclareceram a lacuna na primeira etapa de inicialização. A partir das 19:01, as consultas passaram a incluir o firmware realmente encontrado, a compatibilidade do cliente USB e as condições de inicialização documentadas pela Apple.

| Evidência | Conclusão para esta unidade |
|---|---|
| [Apple, identificação dos modelos](https://support.apple.com/pt-br/101605) e [especificações da revisão A](https://everymac.com/systems/apple/apple-tv/specs/apple-tv-3rd-generation-early-2013-specs.html) | A1469 é a revisão A de 2013. A porta micro-USB é de serviço. A referência de capacidade é 512 MB de RAM e 8 GB de armazenamento. |
| [Tabela de placas da Apple TV 3](https://theapplewiki.com/wiki/Apple_TV_%283rd_generation%29), [libirecovery](https://cgit.libimobiledevice.org/libirecovery.git/tree/src/libirecovery.c?id=afd16aca61a611cdac8595ec5d3dd0e6fabbdb8c) e [Asahi Linux](https://asahilinux.org/docs/hw/soc/soc-codenames/) | O modelo esperado é `AppleTV3,2`, placa `J33iAP`, A5 `S5L8947`, Cortex-A9 de um núcleo. O modelo A1427 corresponde a `AppleTV3,1`, `J33AP`, chip `0x8942` e placa `0x08`. Essas imagens não são intercambiáveis. |
| [Ficha do Orchard Linux](https://orchardlinux.org/devices/apple-tv-3rd-generation-rev-a/) e [matriz de compatibilidade](https://github.com/OrchardLinux/orchard/blob/main/docs/compatibility.md) | O estado `known` registra identidade e metadados. A matriz consultada indicava zero placas em compilação e zero árvores de dispositivo para esse SoC. Não havia instalação pronta do Orchard para o A1469. |
| [Harishankar N., codetiger](https://in.linkedin.com/in/code42tiger), [discussão sobre a publicação das fontes](https://github.com/codetiger/blog/issues/3) e [Velliangiri](https://github.com/codetiger/velliangiri) | O relato inicial descrevia Linux 6.12 em RAM, iniciado a partir do sistema Apple. A publicação posterior traz uma adaptação para 7.3, com DTS, drivers e empacotamento específicos para a J33iAP. A página do artigo original não abriu na ferramenta de busca. A discussão do blog confirmou a localização do código. |
| [Limitação confirmada pelo autor em 22/11/2026](https://github.com/codetiger/velliangiri/issues/1#issuecomment-7075212975) | O autor explicou que não publicou o primeiro carregador. O pacote gerado pressupõe que já exista uma forma de iniciar seu código em RAM. Essa etapa precede a execução do Linux. |
| [Project Cascadia de evnchn-agentic, ramo j33i](https://github.com/evnchn-agentic/Project-Cascadia/tree/j33i) e [notas da adaptação](https://github.com/evnchn-agentic/Project-Cascadia/blob/j33i/docs/UPSTREAMING-j33i.md) | O autor relata Linux 6.12, Ethernet, controle IR, gráficos, áudio e HDMI, além de uma opção de inicialização sem computador em equipamento já preparado. A adaptação é um ramo separado do [projeto de rzxvx](https://github.com/rzxvx/Project-Cascadia). As notas mencionam ferramentas e pressupostos próprios da bancada do autor. |
| [Estado dos drivers do Velliangiri](https://github.com/codetiger/velliangiri/blob/main/docs/progress.md) | As capacidades relatadas pelos mantenedores incluem Ethernet, USB como periférico, HDMI e outros dispositivos. A aceleração de vídeo H.264/MPEG-4 e o uso da porta externa como host USB permaneciam incompletos. Isso favoreceu o teste inicial de console e rede. |
| [Outros arquivos de referência](https://github.com/R8s6/Linux-on-Apple-TV-3) e [visualização de desktops via Kodi](https://github.com/evnchn-utilities/mjpeg-vnc-viewer) | Um repositório com nome semelhante não comprova por si só uma reprodução independente. Exibir um Linux remoto via VNC também não demonstra execução nativa. |
| [Segurança das plataformas Apple](https://help.apple.com/pdf/security/en_US/apple-platform-security-guide.pdf#page=30) e [procedimento oficial de restauração](https://support.apple.com/pt-br/108807) | Restaurar pelo procedimento oficial reinstala o software da Apple. A presença de USB de serviço e uma sessão confiável não bastam para autorizar uma imagem Linux. |

**A estratégia escolhida** foi usar os drivers do Velliangiri, compilar um sistema mínimo em RAM, desativar o acesso do Linux à memória flash interna (NAND) e comparar os dispositivos descritos no kernel com o equipamento conectado. O plano incluiu testar o kernel e o ambiente de usuário em QEMU e manter o sistema original disponível, pois uma das rotas relatadas depende dele. A autorização para descartar os dados da Apple TV não tornava tecnicamente útil uma restauração.

### O que o código de referência oferece e o que entrou no teste

O [README da revisão usada](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/README.md) descreve Alpine Linux ARMv7, uma construção em contêiner e uma preparação de hardware para a J33iAP. O [relatório dos mantenedores](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/docs/progress.md) identifica 02/11/2026 como data de verificação no equipamento deles. Os resultados publicados ajudam a selecionar os recursos que valem um teste local.

| Objetivo do usuário | Evidência externa considerada | Limite concreto desta execução |
|---|---|---|
| Iniciar o Linux | O Velliangiri fornece drivers, árvore de dispositivo, configuração e montagem do pacote para a J33iAP. A documentação assume que já se consegue iniciar um programa em RAM. | Foi possível produzir e validar o pacote. Faltou a etapa anterior ao repasse do controle da CPU ao pacote. |
| Operar um servidor | A documentação relata Ethernet de 10/100 Mb/s, gerenciamento térmico, console USB e rede USB. | O kernel da bancada inclui esses drivers. A configuração de diagnóstico ativa somente a rede USB no perfil físico. O teste SSH completo usou a rede emulada do QEMU. Não foi provisionado serviço de rede persistente. |
| Guardar arquivos | A versão de referência descreve uso da NAND para persistência. | O kernel de diagnóstico exclui os controladores de armazenamento e o acesso aos volumes. A única persistência comprovada no aparelho foi a dos arquivos da seção 16, gravados pelo serviço da Apple. |
| Usar como TV box | A revisão de referência relata HDMI até 1080p30, áudio e controle remoto. A aceleração de H.264/MPEG-4 e o uso externo da porta USB como host permaneciam pendentes ou parciais. | O perfil inclui suporte a tela e controle remoto. Som, decodificador de vídeo, GPU 3D e rede sem fio foram excluídos. O QEMU não comprova o funcionamento do HDMI, da reprodução de vídeo ou do controle remoto. |

No primeiro objetivo, os critérios de êxito foram separados em identificar o equipamento, comunicar-se com ele, construir um kernel compatível com a descrição da placa, verificar a imagem, testar a execução ARM e, por fim, obter evidência de execução na unidade física. Cada etapa tem uma evidência diferente. Um resultado da máquina virtual ou da transferência de arquivos não substitui a última etapa.

<a id="fontes"></a>

## 3. 18:58–19:03 · Preparação no servidor

### Fontes e versões

Às 18:58:48, `git ls-remote` identificou as revisões de referência. Foi baixada uma cópia rasa do Velliangiri sem checkout automático para examinar os arquivos de compilação e a configuração antes de usar o código. A revisão selecionada foi [51f7780, de 06/11/2026](https://github.com/codetiger/velliangiri/tree/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d). O [ramo comparado do Cascadia](https://github.com/evnchn-agentic/Project-Cascadia/tree/d48217cf9e77fd46feee04465b2a45e7964a61a6) apontava para `d48217cf9e77fd46feee04465b2a45e7964a61a6`. O kernel local usa o Velliangiri.

O texto de contribuição do Velliangiri ainda citava Linux 6.12. O README já indicava 7.3 e o [script de download daquela revisão](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/scripts/fetch-kernel.sh) escolhia 7.3.1 por padrão. Consultas HTTP para os arquivos de 6.12 e 7.3 retornaram sucesso. Escolheu-se **7.3.11**, uma revisão de manutenção da mesma série, publicada no [arquivo do kernel](https://www.kernel.org/). A mudança exigiu ajustar o contexto de um patch, descrito na seção 6.

Entre 18:59:18 e 18:59:44, o arquivo [linux-7.3.11.tar.xz](https://cdn.kernel.org/pub/linux/kernel/v7.x/linux-7.3.11.tar.xz) foi baixado para um nome temporário, conferido contra o [SHA-256 de kernel.org](https://cdn.kernel.org/pub/linux/kernel/v7.x/sha256sums.asc) e extraído sem preservar proprietários ou permissões especiais. O arquivo tinha 162.726.684 bytes. O `Makefile` confirmou `VERSION=7`, `PATCHLEVEL=3` e `SUBLEVEL=11`. A conferência registrada para o arquivo do Linux foi de hash. A validação GPG descrita adiante refere-se aos índices do Ubuntu.

```bash
git ls-remote https://github.com/codetiger/velliangiri.git HEAD
git ls-remote https://github.com/evnchn-agentic/Project-Cascadia.git refs/heads/j33i
git -C .trabalho/fontes/velliangiri rev-parse HEAD
git -C .trabalho/fontes/velliangiri diff --exit-code HEAD -- arch drivers include sound config scripts
echo '8113b22d40f3b971283e134e5c666b3ad7f3874d9c1e9bbc0356ca3ff6cfc65e  .trabalho/fontes/linux-7.3.11.tar.xz' | sha256sum -c -
```

### Dependências locais e desvios

1. **18:58:32.** `sudo -n true` informou que a sessão tinha `no new privileges`. Faltavam compilador cruzado, QEMU ARM, compilador de árvores de dispositivos, Flex, Bison e cabeçalhos de desenvolvimento. O Docker estava disponível, mas a montagem local permitia usar diretamente os arquivos verificados sem mudar os pacotes do servidor.
2. **18:58:48–18:59:08.** A consulta à raiz do espelho HTTPS do Ubuntu resultou em HTTP 403. O pacote específico de `irecovery` no espelho principal retornou HTTP 200. O espelho brasileiro apresentou divergência de nome no certificado TLS. Utilizaram-se os endereços oficiais com certificados válidos. O nome do utilitário nesta distribuição é `irecovery`. A simulação inicial do APT listou 41 pacotes novos.
3. **18:59:40–18:59:53.** O [preparador de ferramentas](../scripts/ferramentas-locais.py) ampliou a seleção para incluir `pkg-config` e Avahi. Ele simulou a resolução com `apt-get -s --no-install-recommends install`, consultou os índices locais pelo módulo Python `apt`, verificou os hashes e extraiu 46 pacotes em `.trabalho/host` usando `dpkg-deb --extract`. Ver [resultado da extração](../registros/ferramentas.log).
4. **19:00:03–19:01:07.** Conferiram-se QEMU 8.2.2, GCC cruzado 13.3.0, binutils 2.42 e as opções dos utilitários de USB. Antes da conexão física, `idevice_id -l` informou que não conseguiu obter a lista. Para o `irecovery`, consultou-se apenas a ajuda. Um programa C mínimo compilado com `arm-linux-gnueabihf-gcc -static` gerou um ELF ARM de 32 bits, EABI5, little-endian e estático.
5. **19:01:44–19:03:04.** O [segundo preparador](../scripts/pacotes.py) usou os arquivos `InRelease` de [Noble](https://ports.ubuntu.com/ubuntu-ports/dists/noble/InRelease), [Noble Updates](https://ports.ubuntu.com/ubuntu-ports/dists/noble-updates/InRelease) e [Resolute](https://archive.ubuntu.com/ubuntu/dists/resolute/InRelease). `gpgv` validou as três assinaturas com o chaveiro oficial instalado no servidor. O script verificou os seis índices `main` e `universe` e os arquivos de cada pacote por SHA-256. Os binários para o equipamento vieram de Noble `armhf`. O cliente USB 1.4.0 e suas dependências vieram de Resolute `amd64`, em uma pasta independente.
6. **Correção das bibliotecas.** A primeira seleção ARM não continha `libgmp10`. A dependência transitiva vinha de `libtomcrypt1`. Ela foi incluída e o extrator executado de novo. `readelf -d` permitiu conferir as dependências de Dropbear, do gerador de chaves e das bibliotecas. A seleção final dessa rodada teve nove pacotes ARM e seis para o cliente USB. Ver [pacotes e versões](../registros/pacotes.log).

Às 18:59:40, o projeto já separava a pasta de trabalho e os arquivos gerados pelo Python dos arquivos de código por meio do [`.gitignore`](../.gitignore). As fontes extraídas, as ferramentas e os dados temporários permaneceram em `.trabalho/`. A lista completa de pacotes ganhou manifestos próprios na seção 14. Os treze alvos diretos da simulação final podem ser conferidos sem instalar pacotes.

```bash
apt-get -s --no-install-recommends install \
  gcc-arm-linux-gnueabihf libc6-dev-armhf-cross flex bison \
  libelf-dev libssl-dev zlib1g-dev device-tree-compiler \
  libimobiledevice-utils irecovery qemu-system-arm pkg-config avahi-utils
```

O preparador selecionou os alvos e suas dependências disponíveis no cache local do APT. `curl` exigiu HTTPS. Cada arquivo concluído foi comparado com o SHA-256 do índice antes da extração via `dpkg-deb`, sem executar scripts de pós-instalação. Os comandos seguintes refazem a preparação local e conferem os manifestos de trabalho.

```bash
./scripts/ferramentas-locais.py
./scripts/pacotes.py --extrair
(
  cd .trabalho/pacotes
  sha256sum -c ../pacotes.sha256
  sha256sum -c ../armhf/pacotes.sha256
  sha256sum -c ../usb/pacotes.sha256
)
```

As [variáveis de compilação](../scripts/ambiente.sh) e as [variáveis para comunicação USB](../scripts/usb.sh) entram em vigor no processo que carrega o respectivo arquivo. As dependências foram extraídas no projeto, sem instalar pacotes globalmente ou alterar a política TLS do servidor.

<a id="usb"></a>

## 4. 19:00–19:04 · O que funcionou na unidade conectada

### Enumeração USB e leitura básica

**19:00:03–19:00:15.** Antes de o USB aparecer, a consulta a anúncios locais de `_airplay._tcp`, `_raop._tcp` e `_appletv-v2._tcp` encontrou um `AppleTV3,2` em um endereço IPv4 da rede local. Houve respostas repetidas em interfaces e protocolos diferentes. Algumas consultas expiraram. A identificação ainda era provisória.

**19:00:15.** O monitor capturou a chegada de `PRODUCT=5ac/12a7/320` na porta `3-1`. A sequência incluiu reconfiguração da interface USB dentro do mesmo segundo. A Apple TV permaneceu enumerada após essa sequência. Às 19:00:20, `lsusb` indicou barramento 003, dispositivo 004, `05ac:12a7 Apple, Inc. TV Device`. Às 19:00:44, o usuário confirmou a intervenção com a mensagem “liguei outro cabo”. O cabo novo comprovadamente transmitiu dados. O defeito exato do cabo anterior não foi medido.

**19:00:26.** `lsusb -v` avisou que não conseguia abrir diretamente o dispositivo para obter todos os descritores. Os metadados disponíveis indicavam USB 2.0, uma configuração e interface de fabricante. O arquivo de dispositivo pertencia a `usbmux`, o serviço `usbmuxd` havia sido ativado e existia um único dispositivo listado. A comunicação pelo serviço funcionou, sem alteração de permissões do USB. O atributo `speed` indicou 480 Mb/s, a velocidade de enlace negociada.

```bash
lsusb -d 05ac:
lsusb -t
systemctl is-active usbmuxd
cat /sys/bus/usb/devices/3-1/{idVendor,idProduct,bcdDevice,speed,manufacturer,product}
(
  source scripts/usb.sh
  idevice_id -l | wc -l
  ideviceinfo -s -k ProductType
  ideviceinfo -s -k HardwareModel
  ideviceinfo -s -k ProductVersion
  ideviceinfo -s -k BuildVersion
  ideviceinfo -s -k ChipID
  ideviceinfo -s -k BoardId
)
```

A porta e o número do dispositivo acima são os da primeira enumeração. Podem mudar a cada conexão. O procedimento de leitura simples usou `-s` para consultar as propriedades básicas sem iniciar pareamento automático. Alguns campos, como arquitetura da CPU e plataforma completa, vieram vazios nesse modo.

<a id="pareamento"></a>

### Erro de sessão e recuperação

| Hora | Tentativa | Resultado observado |
|---|---|---|
| 19:00:53 | `idevicepair validate` com o cliente Ubuntu 24.04, versão 1.3.0 | Falha com `unhandled error code -5`. |
| 19:01:07–19:01:31 | Leitura de propriedades em sessão completa, `ideviceinfo -k HardwarePlatform`, seguida de verificação das bibliotecas carregadas com `ldd` | `SSL error (-5)`. O cliente usava `libssl.so.3` e `libcrypto.so.3`. A conexão básica continuava funcionando. |
| 19:01:39–19:02:54 | Consulta às [versões do libimobiledevice](https://github.com/libimobiledevice/libimobiledevice/releases), à [documentação do projeto](https://libimobiledevice.org/) e ao [relato de falha semelhante](https://github.com/libimobiledevice/libimobiledevice/issues/1606). Preparação isolada do cliente mais recente | `libimobiledevice` 1.4.0, `libusbmuxd` 2.1.1, `libplist` 2.7.0 e bibliotecas auxiliares em `.trabalho/usb`. |
| 19:03:00 | Repetição da validação com a versão 1.4.0 e consulta a `HardwarePlatform` | Pareamento validado com sucesso. A plataforma retornou `s5l8947x`. |
| 19:03:12 | Confirmação por `TrustedHostAttached`, `HostAttached` e domínio de capacidade | Ambos os indicadores de conexão eram verdadeiros. O serviço informou a capacidade interna. |
| 19:03:35 | Segunda leitura com `idevicediagnostics mobilegestalt` e `idevicediagnostics ioreg IODeviceTree` | O primeiro serviço retornou sucesso. O segundo entregou uma árvore de 299.344 bytes, analisada em memória. A consulta `RAMSize` não devolveu um valor. |

O código `-5` de sessão SSL acima pertence à operação de pareamento. A falha de conexão SSH por USB, descrita a seguir, pertence a outra operação da biblioteca. Uma não demonstra a causa da outra.

```bash
(
  source scripts/usb.sh
  ideviceinfo --version
  idevicepair validate 2>&1 | sed -E 's/[0-9A-Fa-f]{16,}/(omitido)/g'
  ideviceinfo -k TrustedHostAttached
  ideviceinfo -k HardwarePlatform
  idevicediagnostics mobilegestalt ProductType HardwarePlatform CPUArchitecture \
    BoardId ChipID DeviceClass ProductVersion BuildVersion FirmwareVersion RAMSize
  ideviceinfo -q com.apple.disk_usage |
    grep -E '^(TotalDiskCapacity|TotalDataCapacity|TotalSystemCapacity):'
)
```

### Resultado das consultas físicas

| Propriedade | Valor observado |
|---|---|
| Produto e placa | `AppleTV3,2`, `J33iAP`, `MD199` |
| Plataforma e arquitetura | `s5l8947x`, `armv7f` |
| Identificação de chip e placa | `35143` em decimal, equivalente a `0x8947`, e placa `0x00` |
| Sistema | `ProductVersion 8.4.4`, `BuildVersion 12H1006`, equivalente comercial [Apple TV Software 7.9](https://theapplewiki.com/wiki/OTA_Updates/Apple_TV/7.9) |
| Firmware | `iBoot-2261.30.37` |
| Armazenamento | Total de 7.927.234.560 bytes. O serviço informou 6.523.650.048 para dados e 1.403.584.512 para sistema. São capacidades de partição, sem estimativa de espaço livre. |
| CPU, segundo a árvore do sistema em execução | Um nó de CPU ARM Cortex-A9, frequência declarada de 850 MHz, barramento de 212,5 MHz e base de tempo de 24 MHz. Esses valores são propriedades declaradas, sem aferição de desempenho. |
| RAM | A referência pública informa 512 MB. O campo `reg` do nó de memória do diagnóstico veio zerado. O ensaio com 512 MiB no QEMU é uma configuração virtual. |

<a id="rede"></a>

### Identidade da rede e tentativa de SSH

1. **19:00:20.** A consulta `ip route get "$IP_APPLE_TV"`, com o endereço IPv4 encontrado nos anúncios, mostrou rota local por Ethernet. O `ping` não pôde criar o socket na sessão corrente e devolveu `Operation not permitted`. Esse erro local não indica ausência do aparelho.
2. **19:00:20–19:00:36.** Uma segunda passagem pelos serviços Bonjour localizou AirPlay e RAOP na porta 7000 e o anúncio `_appletv-v2._tcp` na porta 3689. Também foram consultados os anúncios `_ssh._tcp` e `_apple-mobdev2._tcp`. O nome e a versão do sistema foram comparados com a leitura USB.
3. **19:00:53–19:01:00.** O nome coincidiu, porém o identificador anunciado não correspondia ao endereço Wi-Fi. O endereço Ethernet ainda não estava disponível na sessão simples. A primeira tentativa de conexão via rede foi suspensa até confirmar a identidade.
4. **19:03:12.** Com o único equipamento USB identificado, uma chamada normal de `idevice_connect` à porta 22 retornou `-5`, sem conexão e sem diálogo de autenticação.
5. **19:03:52–19:04:01.** A sessão completa disponibilizou o endereço Ethernet. A comparação em memória desse campo com o anúncio AirPlay confirmou que o IPv4 observado pertencia à mesma unidade. Uma conexão TCP normal à porta SSH padrão foi recusada, `Errno 111`. Não houve tentativa de adivinhar senhas, envio de credenciais à Apple TV ou varredura de portas.

Não se deve concluir, só com esse teste, que não exista nenhum serviço em outra configuração. O resultado é específico das vias SSH convencionais verificadas no estado encontrado.

<a id="placa"></a>

## 5. 19:03–19:04 · Conferência da placa física com a árvore compilada

O serviço de diagnóstico retornou uma árvore Apple em formato plist. O sistema Linux usa uma descrição de placa que é compilada para DTB. A comparação considerou as diferenças de representação. Foram lidas propriedades de CPU e periféricos, os intervalos dos barramentos, endereços-base e interrupções. Os registros Apple foram lidos em palavras de 32 bits little-endian. As propriedades do DTB Linux foram lidas por `fdtget`.

A faixa de periféricos `arm-io` começava em `0x30000000`. A controladora USB de dispositivo ficava dentro de outro barramento, `usb0-complex`. Seu endereço local zero corresponde ao deslocamento `0x06100000` no barramento principal.

| Bloco | Deslocamento em relação ao barramento principal | Interrupção observada |
|---|---|---|
| Controlador de interrupções AIC | `0x0f200000` | — |
| GPIO | `0x0fa00000` | 119 |
| Gerenciador de energia PMGR | `0x0f100000` | — |
| Temporizador WDT | `0x0f103020` | 4 |
| UART 0 a 4 | De `0x02500000` a `0x02900000`, passo `0x00100000` | 21 a 25 |
| I²C 0 e 2 | `0x03200000`, `0x03400000` | 18 e 20 |
| PHY USB e porta de dispositivo | `0x06000000`, `0x06100000` | 11 para a porta |
| Ethernet | `0x0b000000` | 27 |
| DMA central | `0x07000000` | Série iniciada em 51 |
| Saída RGB e HDMI | `0x0a200000`, `0x09700000` | RGB 44/45 e HDMI 46/47 |

A descrição Linux reúne saída RGB e HDMI em um nó, usa faixas de tamanho diferente e lista 44, 46 e 47. A leitura física descrevia os blocos separadamente. A coincidência de endereços principais aumenta a confiança na seleção da placa. Ela não demonstra que o vídeo, os temporizadores, o USB ou a rede já funcionaram com esse kernel no A1469.

```bash
(
  source scripts/ambiente.sh
  dtb=saida/s5l8947x-j33iap.dtb
  fdtget -t s "$dtb" / compatible
  fdtget -l "$dtb" /soc@30000000
  fdtget -t x "$dtb" /soc@30000000/usb@6100000 reg
  fdtget -t x "$dtb" /soc@30000000/ethernet@b000000 interrupts
  fdtget -t s "$dtb" /soc@30000000/nand-controller@1200000 status
  fdtget -t s "$dtb" /soc@30000000/nand-controller@1300000 status
)
```

<a id="kernel"></a>

## 6. 19:02–19:05 · Adaptação do Linux 7.3.11

### Separação das fontes

A revisão original do Velliangiri ficou em `.trabalho/fontes/velliangiri`. O [script de configuração](../scripts/configurar.sh) confere o commit e se os arquivos correspondem à revisão escolhida. Uma cópia dos diretórios `arch`, `drivers`, `include` e `sound`, do script de aplicação e dos seis patches selecionados foi extraída por `git archive` para `.trabalho/overlay`. A integração ocorre na árvore local do Linux. Os objetos ficam em `.trabalho/obj`.

| Patch da revisão selecionada | Função |
|---|---|
| `0001` | Inclui a plataforma e os drivers da placa no Kconfig e nos Makefiles. |
| `0002` | Habilita o suporte dos controladores seriais Samsung usados nessa família. |
| `0003` | Reinicializa o controlador de interrupções AIC1 no início da execução do kernel. |
| `0004` | Ajusta o tratamento de acessos desalinhados a endereços de usuário no ARM. |
| `0005` | Ajusta a espera da mudança de modo do controlador USB DWC2. |
| `0006` | Altera a configuração inicial de `DELAY_DEQUEUE` no escalonador. |

Os patches seguintes do repositório, ligados a Wi-Fi, HFS+ e Bluetooth, ficaram fora desta construção. A seleção do código-fonte copiado é mais ampla que o conjunto de drivers efetivamente compilados. A [configuração gerada](../saida/kernel.config) permite conferir a diferença.

### Tentativas do quarto patch

1. **19:02:50.** O primeiro `scripts/configurar.sh` aplicou `0001` a `0003`. A quarta alteração não encontrou o trecho esperado em `arch/arm/mm/alignment.c:545`. A versão 7.3.11 já declarava `ua_flags` fora do bloco e registrava `ua_saved = true`.
2. **19:03:17.** Uma primeira correção textual com `sed` ajustou a variável, mas consumiu a linha do laço `for` usada como contexto. O aplicador reverteu os três patches registrados, reaplicou-os e voltou a falhar no quarto.
3. **19:03:21.** `git apply --verbose --check` mostrou que os três primeiros trechos de `0004` encaixavam com deslocamentos de 3, 9 e 15 linhas. A comparação de `tail` e `sed` com `cat -A` isolou a divergência na última seção.
4. **19:03:28.** A correção definitiva foi gerada com `difflib.unified_diff` e registrada em [adaptar-0004.diff](../config/adaptar-0004.diff). O arquivo ajusta apenas o contexto da última seção, preserva o laço e a lógica de restauração do kernel e é aplicado à cópia do patch. Os seis patches passaram. Em nova execução, o [aplicador reconheceu os seis já instalados](../registros/configurar.log).

Estas leituras permitem comparar a divergência sem reaplicar as alterações.

```bash
tail -n 14 .trabalho/fontes/velliangiri/scripts/patches/0004-*.patch | cat -A
tail -n 14 .trabalho/overlay/scripts/patches/0004-*.patch | cat -A
sed -n '560,582p' .trabalho/fontes/linux-7.3.11/arch/arm/mm/alignment.c | cat -A
```

### Configuração e primeira compilação

A configuração inicial partiu de `multi_v7_defconfig`. As opções marcadas como módulos foram desativadas antes da combinação dos fragmentos para não incorporar automaticamente drivers opcionais. `merge_config.sh` combinou `s5l8947x.config`, `s5l8947x-trim.config` e o [perfil local de RAM](../config/ram.config). Depois, `olddefconfig` resolveu as dependências. O [registro do Kconfig](../registros/kconfig.log) contém as substituições entre fragmentos. O resultado efetivo é o arquivo [kernel.config](../saida/kernel.config).

O perfil conserva o suporte da placa Apple, UART, timer, controle térmico, Ethernet, DWC2, USB CDC composto com serial e Ethernet, vídeo e framebuffer. O [complemento da árvore J33iAP](../config/placa-ram.dtsi) desliga os dois controladores de memória flash. O kernel também exclui MTD, o controlador FMI e a camada FTL, HFS+, MMC, SCSI, ATA, acesso por `/dev/mem`, módulos carregáveis e transmissão de logs por rede. Desativaram-se os subsistemas de mídia, GPU 3D, Bluetooth e Wi-Fi não necessários à prova inicial.

Para testar o mesmo binário ARMv7 com outra placa, o perfil também contém Versatile Express, GIC, PL011, SP804 e Ethernet SMSC911x. O script confere a presença dos principais símbolos e interrompe a compilação se detectar as opções de armazenamento proibidas pelo perfil de diagnóstico.

**19:03:28–19:05:38.** A [pré-compilação com dez tarefas](../registros/precompilar.log) produziu uma `Image` de cerca de 11 MiB, uma `zImage` de cerca de 2,6 MiB e os dois DTBs. Essa primeira passagem tinha `CONFIG_INITRAMFS_SOURCE=""`. O sistema de usuário foi fornecido externamente aos primeiros testes. A pasta de objetos foi reaproveitada na compilação posterior.

```bash
(
  source scripts/ambiente.sh
  nice -n 10 make -C "$LINUX" O="$OBJ" -j10 zImage \
    apple/s5l8947x-j33iap.dtb arm/vexpress-v2p-ca9.dtb
  file "$OBJ/arch/arm/boot/zImage"
)
```

O horário fixo `00:00:00 UTC` mostrado por `uname` no kernel de teste vem de `KBUILD_BUILD_TIMESTAMP`. Ele não representa a hora em que a compilação ou o teste ocorreu.

<a id="ram"></a>

## 7. 19:04–19:05 · Sistema de arquivos em RAM

A inspeção de `readelf -d` conferiu o interpretador ARM e as bibliotecas necessárias. A lista de comandos do BusyBox foi consultada para verificar a presença de `init`, `sh`, `ip`, `mount`, `free`, `poweroff`, `uname` e outros utilitários. O sistema inicial ficou independente do conteúdo armazenado na Apple TV.

| Componente | Função na imagem |
|---|---|
| [ramfs.sh](../scripts/ramfs.sh) | Monta uma árvore temporária, inclui BusyBox estático 1.36.1, Dropbear 2022.83, o interpretador ARM e bibliotecas. Cria uma chave de cliente dedicada somente se ela ainda não existir. Apenas a parte pública passa para `authorized_keys` dentro da imagem. |
| [init](../sistema/init) | Monta `devtmpfs`, `proc`, `sysfs`, `devpts` e áreas voláteis de `tmpfs`. Seleciona o perfil pelo modelo da árvore de dispositivo e entrega a supervisão ao `init` do BusyBox. |
| [console-local](../sistema/console-local) | Abre o console local configurado para a placa. O perfil de laboratório concede um shell administrativo no console físico. |
| [iniciar-rede](../sistema/iniciar-rede) | Espera a interface de diagnóstico, configura o endereço, cria a chave de host em `/run` e inicia SSH com senha e encaminhamentos de portas desativados. |
| [diagnostico](../sistema/diagnostico) | Informa placa, kernel, CPU, memória, rede, sensores disponíveis e montagens. Sinaliza erro se encontrar `/dev/mtd0` ou `/dev/nand0`. |

O primeiro empacotamento de 19:05:13 usou `find`, ordenação e GNU `cpio` com proprietário 0:0. Às 19:05:34 passou-se ao gerador `usr/gen_init_cpio.c` do próprio kernel, compilado localmente. Essa segunda versão descreveu `/dev/console` e `/dev/null` dentro do arquivo sem precisar criar dispositivos no servidor. A listagem do `.cpio` comprovou a presença dos dois nós, de `/init`, de `/bin/sh` e dos arquivos de acesso, com as permissões previstas. O arquivo tinha aproximadamente 4,8 MiB antes da compressão conjunta com o kernel.

```bash
./scripts/ramfs.sh
cpio --quiet -itv < .trabalho/initramfs.cpio |
  grep -E 'dropbear|init$|console|/null|bin/sh|authorized_keys'
```

| Perfil da imagem | Modelo esperado | Shell local | Interface prevista de SSH | Marcador do início de `/init` |
|---|---|---|---|---|
| Apple TV A1469 | `S5L8947X j33iap` | `ttyGS0` | `usb0`, `10.55.0.2` | `ATV_RAM_INIT_J33I` |
| QEMU | `V2P-CA9` | `ttyAMA0` | `eth0`, `10.0.2.15` | `TESTE_QEMU_VEXPRESS_INICIADO` |

Os endereços acima pertencem ao Linux de teste. O endereço encontrado anteriormente via AirPlay pertencia ao sistema Apple em execução. O perfil real da imagem limita o SSH ao USB. O servidor SSH da VM é acessível pela porta temporária encaminhada apenas no loopback do servidor.

Na descrição da Apple TV, o parâmetro do kernel é `console=tty0`. As mensagens iniciais de `/init` seguem para `/dev/console`. O BusyBox abre o shell USB em `ttyGS0` mais tarde. A presença da mensagem inicial nessa porta serial não é garantida. Uma sessão USB funcional permitiria consultar o modelo em `/run/placa`, a versão com `uname -a` e os dispositivos com `diagnostico`. Nada disso foi observado na Apple TV física nessa fase.

<a id="qemu"></a>

## 8. 19:05–19:07 · Primeiros ensaios de inicialização no QEMU

Os ensaios usaram a máquina `vexpress-a9`, CPU `cortex-a9`, 512 MiB de memória, um núcleo e rede de usuário restrita com a controladora `lan9118`. O USB real permaneceu fora da máquina virtual.

| Hora UTC | Tentativa | Observação e decisão |
|---|---|---|
| 19:05:43 | `zImage`, DTB VExpress, arquivo CPIO externo e `-audiodev none,id=snd0` | O QEMU encerrou com erro por falta de um driver de áudio padrão. O argumento passou para `-audio none`. |
| 19:05:48 | Mesmo kernel com áudio desativado, `-serial stdio` e console `ttyAMA0` | O processo consumia CPU e o console ficou vazio. A execução terminou pelo limite de 40 s, código 124. Ver [registro de encerramento](../registros/qemu-preliminar.log). |
| 19:06:01–19:06:08 | Troca temporária para `Image` sem compressão, console antecipado PL011 e monitor do QEMU com três leituras de registradores | O [arquivo de console](../registros/console-preliminar.log) ficou vazio. Nas [três leituras da VM](../registros/monitor.log), o contador de programa `R15` permaneceu em `0x6001021c`. Foram consultados `nm`, `objdump` e `head.S` para comparar a posição da imagem com o ponto de entrada esperado. A execução seguinte voltou à `zImage`. |
| 19:06:19–19:06:26 | `zImage`, monitor de registradores e `earlycon=pl011,mmio32,0x10009000` | O [console antecipado](../registros/console-z.log) mostrou o kernel e a placa V2P-CA9. O [monitor da VM](../registros/monitor-z.log) leu `R15=0xc010b4ac` três vezes. Houve alerta de CPUs excedentes. O SP804 informou erros de relógio `-517` e `-2`, seguidos de falha `-22` em dois temporizadores. |
| 19:06:28–19:06:33 | Consulta de símbolos com `arm-linux-gnueabihf-addr2line` e inspeção dos DTS, da configuração final e de `drivers/clk/versatile/Kconfig` | A CPU virtual tinha parado em `calibrate_delay_converge`. O fragmento de redução do Velliangiri desativava `CONFIG_CLK_SP810`, que provê relógios usados pelo SP804 da plataforma virtual. |
| 19:06:43 | Inclusão de `CONFIG_CLK_SP810=y` em [ram.config](../config/ram.config) e recompilação com o CPIO embutido | O objeto `drivers/clk/versatile/clk-sp810.o` passou a integrar o kernel. A exigência tornou-se uma verificação do [script de compilação](../scripts/compilar.sh). |

### Primeiro pacote completo

**19:06:43–19:07:02.** A compilação incremental substituiu a configuração vazia por `CONFIG_INITRAMFS_SOURCE="a1469.cpio"`. O script usou `cmp` para conferir o CPIO incorporado ao kernel. Gerou a imagem com compressão XZ, copiou os dois DTBs e a configuração efetiva e usou a rotina de empacotamento da revisão escolhida do Velliangiri numa pasta separada. A primeira `zImage` com sistema integrado tinha 4.914.592 bytes. O primeiro pacote para a placa tinha 4.959.072 bytes. Os cinco arquivos passaram na verificação SHA-256. Ver [compilação](../registros/compilar.log) e [hashes dessa rodada](../registros/sha256-02.txt).

O pacote reúne a preparação de hardware do projeto, o kernel e a árvore J33iAP. O passo anterior, necessário para que a unidade física inicie esse pacote, continua separado. Os ensaios em QEMU carregam diretamente a `zImage` e a árvore virtual. O QEMU não executou o pacote específico da Apple TV.

<a id="documentacao"></a>

**19:06:48.** O usuário pediu um agente paralelo para documentar o projeto inteiro, incluindo as falhas. A documentação foi iniciada com o histórico compartilhado da sessão e os arquivos do projeto. O usuário reforçou a necessidade de voltar ao primeiro pedido. Por isso o registro começa às 18:57:34, antes da criação dos primeiros arquivos no diretório.

<a id="primeira-vm"></a>

### Primeira sessão interativa e novos problemas

**19:07:06.** O teste com `timeout` e `-serial stdio` por pipe ficou suspenso pelo controle do terminal. O [primeiro arquivo de saída](../registros/qemu-01.log) ficou com zero bytes. Aquele processo do QEMU foi encerrado.

**19:07:19–19:07:44.** A mudança para `timeout --foreground` permitiu iniciar a VM. O redirecionamento de teste usou `127.0.0.1:32170` no servidor. A chave pública de host veio do console da própria VM e foi usada com `StrictHostKeyChecking=yes`. O comando remoto confirmou Linux `7.3.11-a1469-ram`, arquitetura `armv7l`, usuário administrativo da VM, 499 MiB informados por `free -m`, raiz em `rootfs` e as montagens virtuais. O [console do QEMU](../registros/qemu-02.log) e a [primeira sessão SSH](../registros/ssh-qemu-02.log) registram a tentativa.

A execução expôs problemas que um teste limitado a `uname` não detectaria.

- O DTB original da VExpress descrevia mais núcleos que o kernel de um núcleo comportava. Isso gerou um aviso no mapeamento das CPUs.
- O relógio do barramento virtual produziu mensagens de falha na criação de vínculos com o controlador DCC.
- A combinação `respawn` do BusyBox e um segundo `setsid` iniciou múltiplos shells interativos. A mensagem inicial reapareceu repetidamente no mesmo console.

Às 19:07:44, `poweroff -f` foi enviado somente à VM. Em seguida foram retirados dos registros de teste os dados de chaves e endereços físicos desnecessários à comprovação.

<a id="teste-vm"></a>

## 9. 19:08–19:09 · Correções da máquina virtual e teste integrado

Os arquivos da construção anterior foram preservados em [compilar-02.log](../registros/compilar-02.log), [configurar-02.log](../registros/configurar-02.log), [kconfig-02.log](../registros/kconfig-02.log) e [sha256-02.txt](../registros/sha256-02.txt). A numeração corresponde às rodadas de trabalho. O registro `compilar-02.log` é uma cópia do resultado anterior.

**19:08:19.** No [console local](../sistema/console-local), o comando de abertura passou a executar diretamente `/bin/sh -i` na sessão criada pelo BusyBox. O [ajuste da placa virtual](../scripts/placa-virtual.sh) verifica primeiro se o DTB tem o modelo `V2P-CA9`. Ele conserva apenas a CPU 0, ajusta a afinidade de interrupção da PMU, descreve 512 MiB e liga o relógio APB do SP810 ao relógio fixo de 24 MHz da placa virtual. Os dois relógios usados pelos temporizadores são preservados.

**19:08:18–19:08:36.** A [nova compilação](../registros/compilar-03.log) terminou com as cinco verificações de integridade aprovadas. A comparação dos manifestos mostrou que o DTB da Apple TV e a configuração do kernel mantiveram seus hashes. A imagem de kernel, que incorpora o script do console, o pacote e o DTB de teste mudaram.

**19:09:03–19:09:13.** O [teste integrado](../testes/qemu.py) usou uma porta temporária em `127.0.0.1`, uma lista temporária de hosts conhecidos e autenticação com a chave exclusiva do projeto. O console e o SSH ficaram disponíveis em **7,31 s** medidos no servidor. A [saída do teste](../registros/teste-20261230-190903.txt) e o [console completo](../registros/qemu-20261230-190903.log) identificam a placa virtual e o kernel.

| Verificação | Resultado dessa rodada |
|---|---|
| Identidade e arquitetura | `V2P-CA9`, `armv7l`, `7.3.11-a1469-ram`, uma CPU. |
| Console | Respondeu a um comando cujo resultado continha `SERIAL_OK`. O teste separa a saída do simples eco da linha digitada. |
| SSH | Uma sessão por chave confirmou `id -u` igual a zero, um shell interativo e o serviço Dropbear ativo dentro da VM. |
| Memória e armazenamento | Raiz `rootfs`, sem `/dev/mtd0` ou `/dev/nand0`. Um arquivo em `/tmp` foi escrito, lido, comparado e removido. |
| Estabilidade inicial | O contador de estado do kernel `tainted` ficou em zero, sem repetição do prompt inicial ou dos avisos graves verificados pelo teste. |
| Desligamento | O console registrou o desligamento e o QEMU saiu com sucesso. |

```bash
./scripts/compilar.sh
(cd saida && sha256sum -c SHA256SUMS)
./testes/qemu.py
```

Essa sequência pressupõe as fontes e as ferramentas já preparadas. Ela compila o kernel e executa o teste no servidor. Não envia imagem pela porta de serviço da Apple TV.

<a id="afc"></a>

## 10. 19:09–19:10 · Serviço de arquivos e comparação automatizada da unidade real

**19:09:22.** A unidade informou `SupportsApplicationInstall=true`. Trata-se de uma propriedade relativa a aplicativos. Esse valor não demonstra que a plataforma permita trocar o kernel de inicialização.

**19:09:27.** O cliente `afcclient` conseguiu abrir uma sessão Apple File Conduit (AFC) por USB. Os comandos de consulta `help` e `pwd` retornaram a [lista de comandos e o diretório atual](../registros/afc-consulta.log). O caminho `/` nessa sessão é a raiz da área de arquivos que o serviço disponibiliza. Ele não demonstra acesso à raiz do sistema operacional.

**19:09:41.** Antes de qualquer cópia, `devinfo` identificou `AppleTV3,2`, capacidade da área de 6.523.650.048 bytes, 4.733.444.096 bytes livres e blocos de 4.096 bytes. A consulta a `/Linux-A1469` retornou `Not found (8)`. A [leitura inicial do AFC](../registros/afc-antes.log) mostra que essa pasta ainda não existia. A ausência do caminho era útil para evitar sobrescrever dados.

```bash
(
  source scripts/usb.sh
  printf '%s\n' help pwd devinfo 'info /Linux-A1469' | afcclient
)
```

**19:09:51.** Nova consulta da árvore de hardware confirmou `clock-frequency` da CPU em 850.000.000 Hz.

**19:10:26.** A primeira execução do [comparador de hardware](../scripts/aparelho.py) parou com código 1 do `fdtget`. O nó AIC não tinha a propriedade opcional `status`. A consulta passou a aceitar o estado implícito por meio de `-d`, mantendo obrigatórias as verificações da identidade, das faixas e das interrupções informadas.

**19:10:32.** A execução corrigida gerou o [relatório do aparelho real](../registros/aparelho-20261230T191032Z.json). Para impedir a seleção acidental de outro dispositivo, a rotina exige uma única Apple TV `05ac:12a7`, um único identificador de dispositivo no USB, combinação exata de produto, placa e chip, sessão confiável e arquitetura compatível. O identificador individual é usado durante a consulta e fica fora do relatório.

| Verificação automatizada | Resultado |
|---|---|
| Modelo, CPU, barramento principal e base de tempo | Combinação compatível com o DTB J33iAP e referência de 24 MHz. |
| Primeiro intervalo de registradores, com base e tamanho | Coincidiu em 15 blocos. Foram AIC, GPIO, PMGR, WDT, DMA central, I²C 0 e 2, PHY USB, porta USB, Ethernet e cinco UARTs. |
| Interrupções fornecidas pela árvore Apple | Coincidiram nos 12 blocos que forneciam o campo, incluindo 42 interrupções de DMA. Os três blocos sem lista foram registrados sem resultado de IRQ. |
| Estado no DTB | AIC sem valor explícito. PMGR e UART2 com estado `disabled` na descrição consultada. A comparação de endereços verifica também blocos desativados. |

```bash
./scripts/aparelho.py
```

O comparador usa a primeira faixa de cada bloco. Os blocos de vídeo observados manualmente na seção 5 não estão entre esses 15. Esse teste confere a descrição estática do hardware. O acionamento real dos drivers depende de inicializar o Linux no próprio aparelho.

**19:10:43–19:10:48.** A inspeção do [código do `afcclient` 1.4.0](https://github.com/libimobiledevice/libimobiledevice/blob/1.4.0/tools/afcclient.c) mostrou que o envio padrão protege contra sobrescrita. A consulta a um caminho ausente pôde devolver código de saída zero, apesar do erro indicado no texto. O script passou a verificar a resposta do serviço além do código do processo. Na verificação prévia, trata `Not found (8)` como ausência do destino. Depois da gravação, exige tipo, tamanho e conteúdo corretos.

<a id="imagem"></a>

## 11. 19:11:15 · Validação do pacote antes da transferência

O [verificador estático](../testes/imagem.py) conferiu o [manifesto SHA-256](../saida/SHA256SUMS) e registrou [14 verificações aprovadas](../registros/validacao-imagem-01.log). Essa etapa usou apenas os arquivos locais. Ela verificou o empacotamento da versão que o teste das 19:09 iniciou em QEMU.

| Arquivo observado às 19:11 | Tamanho em bytes | Função |
|---|---:|---|
| [zImage](../saida/zImage) | 4.913.968 | Kernel ARMv7 com o sistema mínimo incorporado. |
| [s5l8947x-j33iap.dtb](../saida/s5l8947x-j33iap.dtb) | 11.210 | Descrição do hardware da Apple TV A1469. |
| [boot-bundle-s5l8947x-j33iap.bin](../saida/boot-bundle-s5l8947x-j33iap.bin) | 4.958.432 | Pacote ARM preparado pelo Velliangiri com a imagem e o DTB da J33iAP. |
| [kernel.config](../saida/kernel.config) | 100.699 | Opções efetivas dessa compilação. |
| [vexpress-v2p-ca9.dtb](../saida/vexpress-v2p-ca9.dtb) | 13.957 | Descrição ajustada da placa emulada. |

O verificador examinou os cabeçalhos ARM e FDT, o tamanho dos arquivos, a presença de uma única cópia da `zImage` seguida do DTB, o alinhamento do pacote, a placa, o chip e a região de memória. A descrição Linux reserva para sua faixa principal `0x1f000000` bytes, equivalentes a 496 MiB. Essa é uma escolha da descrição da plataforma, sem substituir uma medição de RAM física.

Também foram conferidos o USB em modo periférico, `rdinit=/init`, os controladores NAND desativados, os símbolos essenciais e as exclusões da configuração. O verificador encontrou o arquivo CPIO na `Image`, descompactou o fluxo XZ da `zImage` e obteve o mesmo conteúdo byte a byte. Confirmou que o CPIO continha a chave pública esperada e que a imagem e o pacote não traziam o cabeçalho de chave privada procurado.

```bash
./testes/imagem.py
```

O SHA-256 da `zImage` dessa rodada foi `b5445b34de60eb964d201dc2efaa238bd883a6e902ac29efd3a000b54387018c`. Ele coincide com o [relatório QEMU das 19:09](../registros/teste-20261230-190903.txt). O SHA-256 do pacote da Apple TV foi `0153b161d4b3a18da45cef09b16319631a33f5701bcb624287a8fe31f6f0bf8a`. A diferença é esperada porque o pacote acrescenta a preparação da placa e o DTB.

<a id="copia"></a>

## 12. 19:11:40–19:11:49 · Cópia e releitura dos arquivos na Apple TV física

O [script de transferência](../scripts/arquivos.py) voltou a identificar a unidade, comparar a placa com o DTB e validar a imagem local. O serviço de arquivos da Apple, AFC, informou 4.733.415.424 bytes livres. A rotina exige uma pasta nova, verifica se restarão pelo menos 64 MiB, recusa sobrescrever cada destino e só grava os arquivos na área compartilhada pelo serviço.

O comando de gravação usado uma vez foi `./scripts/arquivos.py --copiar`. O script criou `/Linux-A1469` no espaço exposto por AFC. Esse caminho é relativo à raiz disponibilizada pelo serviço. Não indica acesso à raiz do sistema operacional. Os três artefatos da seção 11 foram acompanhados por um [texto explicativo](../config/LEIA-ME-AFC.txt) e por um manifesto próprio do conjunto transferido.

| Arquivo no aparelho | Bytes recebidos de volta | Comparação com a origem |
|---|---:|---|
| `zImage` | 4.913.968 | Idêntico |
| `s5l8947x-j33iap.dtb` | 11.210 | Idêntico |
| `boot-bundle-s5l8947x-j33iap.bin` | 4.958.432 | Idêntico |
| `LEIA-ME.txt` | 885 | Idêntico |
| `SHA256SUMS` | 335 | Idêntico |
| **Total** | **9.884.830** | **5 de 5** |

Depois de cada envio, o script consultou o tipo e o tamanho do arquivo remoto, baixou-o para outra pasta temporária e comparou o SHA-256 e os bytes com os originais. Por fim executou `sha256sum --quiet -c SHA256SUMS` sobre as cópias recuperadas. O [relatório AFC das 19:11:40](../registros/afc-20261230T191140Z.json) contém os pares de hashes de cada arquivo. O manifesto enviado cobre os outros quatro arquivos da pasta. O manifesto da pasta local `saida/` cobre o conjunto da compilação.

Para repetir apenas a leitura, com os mesmos arquivos locais e a Apple TV em modo normal com pareamento válido, o comando é o seguinte.

```bash
./scripts/arquivos.py
```

Essas gravações demonstram acesso aos dados da unidade. A transferência não configurou o carregamento do pacote, não substituiu o sistema da Apple e não copiou o DTB da placa virtual.

<a id="reinicio"></a>

## 13. 19:12–19:14 · Reinício físico e mudança de modo USB

**19:12:06–19:12:10.** O [teste de persistência](../testes/reinicio.py) foi iniciado com a opção explícita `--reiniciar-a1469`. Antes do reinício, a unidade respondeu em modo normal na porta `3-1`. A sessão de confiança estava válida e os valores eram `AppleTV3,2`, `J33iAP`, versão `8.4.4`, compilação `12H1006`. A [segunda leitura de conferência](../registros/afc-20261230T191206Z.json), sem nova gravação, confirmou os cinco arquivos e os mesmos 9.884.830 bytes. A área AFC informou 4.724.543.488 bytes livres. Esse valor é uma leitura do espaço disponível naquele instante. O total copiado vem dos tamanhos dos arquivos.

**19:12:11.** O cliente de diagnósticos concluiu a solicitação de um único reinício normal da Apple TV por `idevicediagnostics restart`. O [registro do reinício](../registros/reinicio-20261230T191206Z.log) separa a aceitação desse comando da mudança observada pelo servidor. O comando não indicou uma nova imagem para iniciar.

**19:12:15.** Em paralelo, a pesquisa voltou a verificar evidências de reprodução independente. O [README do R8s6](https://github.com/R8s6/Linux-on-Apple-TV-3/blob/main/README.md) e o [README do Velliangiri](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/README.md) tinham o mesmo identificador de objeto Git, `9b3e1429d705be857c99e938378ed4ae11833bab`. O conteúdo desses READMEs conta como um relato. O [README de muhammadfikri-dev](https://github.com/muhammadfikri-dev/project-cascadia-apple-linux/blob/main/README.md) classificava a Apple TV como experimental e, no trecho consultado, não demonstrava execução nessa unidade.

**19:12:21–19:12:29.** O [monitor de eventos USB](../registros/eventos-apple-usb.log) registrou a saída do dispositivo normal `05ac:12a7` às 19:12:21. Oito segundos depois, na mesma porta, apareceu `05ac:1281`, com duas interfaces. O produto USB correspondia ao modo de recuperação da Apple. O retorno ao modo normal esperado ainda não tinha ocorrido nesse instante.

**19:12:42.** A [consulta do modo de recuperação](../registros/recuperacao.log) confirmou o produto `05ac:1281` com `lsusb` e registrou, pelos descritores USB, os códigos de chip `8947` e placa `00`. A consulta `irecovery -q` expirou em aproximadamente cinco segundos sem fornecer dados. O arquivo do dispositivo pertencia a `root:root`, modo `0664`, sem permissão de escrita para a sessão. O tempo esgotado, isoladamente, não determina a causa. Não houve envio de imagem à recuperação nem restauração. Esse estado é diferente de DFU e da execução de um kernel Linux.

**19:12:58.** Para separar a inicialização normal da enumeração com o cabo conectado, foi solicitado ao usuário desconectar o micro-USB, desligar a tomada por dez segundos, religar somente a alimentação, aguardar um minuto ou a estabilização do LED e só então reconectar o USB com a Apple TV ligada. O servidor continuou observando os eventos USB.

**19:13:45.** A pesquisa examinou a [medição de H.264 por software](https://github.com/evnchn-agentic/Project-Cascadia/commit/8259bb9b9bcfd94ffdc24afd160032028f02895d) e o [teste de raiz em NFS](https://github.com/evnchn-agentic/Project-Cascadia/commit/2f28776ca47d6b9e856138e59e88497b06db4838) da adaptação J33i de evnchn. Esses dados de outra bancada ajudam a avaliar um futuro uso como reprodutor de vídeo ou servidor. Nenhuma medição de vídeo ou NFS foi executada no aparelho deste projeto.

**19:14:00.** O monitor registrou a remoção das duas interfaces e do dispositivo `05ac:1281` na porta `3-1`. O desaparecimento do USB permite datar a desconexão. Só a próxima enumeração permitiria identificar o modo em que o aparelho voltou.

<a id="conferencia"></a>

## 14. 19:14:01–19:14:25 · Conferência das fontes e dos pacotes

Durante a espera pela unidade, o [script de fontes](../scripts/fontes.sh) formalizou os critérios de seleção adotados na seção 3. Ele verifica a revisão Git, os diretórios usados na adaptação, o SHA-256 do arquivo do Linux e os três campos de versão no `Makefile`. Em uma pasta nova, obtém as fontes antes de proceder às verificações. A [execução registrada](../registros/fontes.log) conferiu a cópia local da revisão `51f7780` e o arquivo `linux-7.3.11.tar.xz`.

O [verificador do Velliangiri](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/scripts/check-no-proprietary.sh) passou por 271 arquivos em modo `--all` sem detectar violações das regras examinadas, como arquivos binários, formatos inesperados e determinados padrões de conteúdo. O alcance desse resultado se restringe às regras e aos arquivos da árvore consultada.

O projeto também preservou as listas de SHA-256 das [46 ferramentas do servidor](../referencias/ferramentas.sha256), dos [nove pacotes do ambiente ARM](../referencias/ubuntu-armhf.sha256) e dos [seis pacotes do cliente USB](../referencias/cliente-usb.sha256). Os três manifestos conferiram com os arquivos baixados. Em uma nova consulta, as distribuições podem oferecer revisões mais recentes. Os nomes completos desses 61 pacotes permitem identificar exatamente as versões desta execução.

Na mesma sessão, depois da verificação dos arquivos, a consulta `lsusb -d 05ac:` não encontrou dispositivos Apple conectados. O comando retornou 1 e o shell, com `set -e`, terminou com esse mesmo código. A saída era compatível com a desconexão registrada às 19:14:00. Os testes de integridade anteriores já tinham passado.

```bash
./scripts/fontes.sh
(cd .trabalho/fontes/velliangiri && bash scripts/check-no-proprietary.sh --all)
(
  cd .trabalho/pacotes
  sha256sum -c ../../referencias/ferramentas.sha256
  sha256sum -c ../../referencias/ubuntu-armhf.sha256
  sha256sum -c ../../referencias/cliente-usb.sha256
)
```

**19:14:25.** A consulta ao repositório do blog de codetiger recuperou o [texto-fonte do artigo de 25/10/2026](https://github.com/codetiger/blog/blob/abd7fe5cd9a27fcbdaa8dc1f074dd7cddd53c415/src/content/posts/booting-mainline-linux-on-a-13-year-old-apple-tv-3.mdx) que a ferramenta de busca não conseguira abrir no primeiro levantamento. O artigo descreve 3 min 38 s da partida a frio ao acesso SSH no equipamento do autor, com Linux 6.12 em RAM e participação da instalação Apple anterior. O tempo do relato não se aplica à VM nem ao aparelho desta bancada.

<a id="retorno"></a>

## 15. 19:14:41 · Encerramento do teste automático de reinício

O [teste de persistência](../registros/reinicio-20261230T191206Z.log) chegou ao limite de 150 segundos após o pedido de reinício. O script observou a saída do produto USB normal e não o reencontrou nessa janela. Encerrou com código 1 sem repetir a solicitação. A entrada em recuperação e a desconexão constam no registro de eventos da seção 13.

Faltou nesse teste automático a leitura de retorno dos arquivos com o sistema da Apple novamente em execução. As duas leituras já feitas ocorreram **antes** do reinício. Esse resultado isolado não informa se houve perda de arquivos.

**19:14:45.** Começou uma [segunda janela de observação do USB](../registros/retorno-usb.log), limitada a consultas de leitura para identificar a volta ao modo normal. O servidor não enviou novo comando de reinício.

<a id="persistencia"></a>

## 16. 19:15–19:16 · Volta do sistema Apple e novas tentativas de leitura

**19:15:36.** O [monitor de eventos USB](../registros/eventos-apple-usb.log) registrou o dispositivo normal `05ac:12a7` na porta `3-1`, 96 segundos depois da remoção do modo de recuperação e 55 segundos depois de se encerrar a primeira janela de teste. Esse intervalo inclui o tempo de intervenção física. Não é uma medição do tempo de inicialização do aparelho. Na resposta recebida até 19:16:39, o usuário confirmou a sequência usada, “Iniciei sem USB, esperei e reconectei”.

**19:15:46.** A [primeira consulta após a reconexão](../registros/aparelho-20261230T191546Z.json) confirmou o USB a 480 Mb/s, o pareamento válido e o sistema Apple `8.4.4`, compilação `12H1006`, firmware `iBoot-2261.30.37`. A identificação e a comparação do hardware voltaram a passar nos 15 blocos e nas 12 listas de interrupções.

**19:15:48–19:16:19.** A [primeira tentativa de releitura](../registros/afc-20261230T191548Z.json) falhou na operação `devinfo` do AFC. O [registro de retorno](../registros/retorno-usb.log) mostra a exceção `RuntimeError` em `scripts/arquivos.py`. A lista de arquivos conferidos ficou vazia porque a falha ocorreu antes da leitura da pasta. Nada havia sido determinado sobre o conteúdo do diretório.

**19:16:26.** A [nova identificação](../registros/aparelho-20261230T191626Z.json) voltou a passar. Comparados com o [relatório de antes do reinício](../registros/aparelho-20261230T191032Z.json), os dois relatórios posteriores diferiram apenas no campo `utc`. O estado relatado pelo diagnóstico continuava o do software da Apple.

**19:16:28–19:16:43.** A [segunda tentativa de releitura após a reconexão](../registros/afc-20261230T191628Z.json) conseguiu abrir o AFC, com 4.728.307.712 bytes livres. A operação usou apenas a consulta `./scripts/arquivos.py`, sem reenviar os arquivos. O conteúdo lido confirmou que todos os cinco arquivos haviam persistido após o ciclo de alimentação. Os nomes, tamanhos, hashes de origem, hashes de retorno e comparações byte a byte foram idênticos nas três leituras concluídas.

| Início da operação | Estado da unidade | Arquivos conferidos | Resultado |
|---|---|---:|---|
| [19:11:40](../registros/afc-20261230T191140Z.json) | Modo normal, durante o envio | 5 | 9.884.830 bytes iguais aos originais |
| [19:12:06](../registros/afc-20261230T191206Z.json) | Modo normal, imediatamente antes do reinício | 5 | 9.884.830 bytes iguais aos originais |
| [19:15:48](../registros/afc-20261230T191548Z.json) | Modo normal após a reconexão | 0 | Falha em `devinfo`, sem conclusão sobre os arquivos |
| [19:16:28](../registros/afc-20261230T191628Z.json) | Modo normal, repetição apenas de leitura | 5 | 9.884.830 bytes iguais aos originais |

**O que persistiu foi a cópia de dados.** Quando voltou a responder, a Apple TV executava o software Apple da mesma versão. O procedimento não configurou a partida do Linux, nem demonstrou a execução do kernel no hardware real.

**19:16:55.** A equipe encerrou o monitor `udevadm` do projeto depois de confirmar o retorno da unidade. O [histórico USB preservado](../registros/eventos-apple-usb.log) cobre o reconhecimento com o cabo de dados, a saída do modo normal, a passagem pela recuperação, a desconexão e o retorno ao produto USB inicial.

<a id="reconstrucao"></a>

## 17. A partir de 19:17 · Reconstrução do zero no servidor

**19:17:18.** O [gerador do sistema em RAM](../scripts/ramfs.sh) passou a definir `umask 0002` para estabilizar as permissões dos arquivos que entram no CPIO. Também passou a aceitar uma única chave pública de diagnóstico validada pela opção de ambiente `CHAVE_PUBLICA`. A execução normal continua podendo criar a chave exclusiva do projeto quando ela ainda não existe.

O objetivo da [rotina de reprodução](../scripts/reproduzir.sh) é determinar se os scripts geram os mesmos arquivos sem aproveitar o kernel já compilado ou os pacotes já extraídos. A rotina usa um diretório temporário novo, os scripts e a configuração do projeto. Reutiliza o arquivo-fonte do Linux e a revisão do Velliangiri, verifica os manifestos, extrai os 46 pacotes de ferramentas e nove de ARM e cria nova árvore do Linux e nova pasta de objetos. A imagem de referência fornece a parte pública da credencial necessária para reproduzir o mesmo conteúdo do CPIO. Não se usou a chave privada na reconstrução.

**19:17:24–19:17:28.** A procura apenas pelo primeiro marcador XZ da `zImage` achou uma ocorrência no próprio descompactador, na posição 28.016 do arquivo. A tentativa de descompactá-la produziu `LZMAError: Corrupt input data`. A conferência do cabeçalho mais completo selecionou o fluxo válido na posição 28.500. A saída descompactada media 16.269.780 bytes. O erro inicial veio da seleção do trecho, sem indício de corrupção da imagem.

**19:17:43.** Na [primeira tentativa](../registros/reconstrucao-20261230T191743Z.log), o manifesto de referência foi aprovado e os dois grupos de pacotes passaram nas verificações. O descompactador XZ do Python parou com `_lzma.LZMAError: Memory usage limit exceeded` ao ler a imagem de referência, antes de iniciar a nova compilação. O limite de memória do descompactador do servidor era de 64 MiB. A memória usada pelo decodificador e o tamanho máximo permitido para os dados de saída são parâmetros independentes.

**19:17:52.** A [segunda tentativa](../registros/reconstrucao-20261230T191752Z.log) usou limite de memória de 256 MiB para o descompactador, com tamanho máximo de saída de 64 MiB. A leitura XZ passou. A rotina voltou a confirmar a revisão do Velliangiri e o arquivo `linux-7.3.11.tar.xz` antes de iniciar a construção.

```bash
./scripts/reproduzir.sh
```

O critério de aprovação é `cmp` byte a byte dos cinco arquivos de `saida/` e do manifesto `SHA256SUMS`. O procedimento preserva a saída de referência, não usa o cliente USB e não se comunica com a Apple TV.

**Por volta de 19:18.** Em paralelo à compilação, a consulta à [documentação da Apple sobre aplicativos](https://support.apple.com/pt-br/102348) confirmou que o A1469 não possui App Store. Isso limita a interpretação de `SupportsApplicationInstall=true`, obtido às 19:09:22. A primeira tentativa de filtrar o retorno do buscador com `.content.map` falhou porque os resultados tinham outro formato. A consulta foi repetida tratando o retorno como texto.

Outra rodada de pesquisas no GitHub não confirmou novo caso independente de Linux nativo na Apple TV deste modelo. Uma referência ao A1469 na versão `12H1006` descrevia acesso SSH após duas partidas, com Linux no computador hospedeiro. A descrição não documentava a troca do kernel em execução na Apple TV. Esse relato foi separado dos relatos de Linux nativo da seção 2.

<a id="memoria"></a>

## 18. 19:19:11–19:19:25 · Nova conferência da memória na Apple TV

A [consulta de memória](../registros/memoria-consulta.log) registrou a unidade em modo normal `05ac:12a7`, com produto `AppleTV3,2` e versão `12H1006`. A árvore Apple continha os nós `memory`, `cpus`, `pram` e `vram`, entre outros. O nó `chosen` tinha `memory-map` e `iBoot`. O nó `cpus` continuava com um único filho, `cpu0`, e a propriedade de frequência da CPU permanecia em 850.000.000 Hz.

| Fonte da informação | Resultado | Interpretação |
|---|---|---|
| [Referência do modelo A1469](https://everymac.com/systems/apple/apple-tv/specs/apple-tv-3rd-generation-early-2013-specs.html) | 512 MB | Especificação publicada da família. |
| Diagnóstico do sistema Apple em execução | `memory@0 reg = 0x0 0x0` | O serviço não forneceu uma faixa de memória útil nessa propriedade. Isso não significa memória de tamanho zero. |
| DTB da J33iAP preparado para o Linux | Base `0x80000000`, tamanho `0x1f000000` | A configuração da placa descreve 496 MiB na faixa principal. |
| QEMU VExpress | 512 MiB configurados, 499 MiB reportados por `free -m` na primeira sessão | A memória da máquina virtual é definida pelo ensaio no servidor. |

**19:19:24–19:19:25.** O [segundo diagnóstico](../registros/memoria-diagnostico.log) consultou campos relativos à memória nos domínios `com.apple.mobile.iTunes` e `com.apple.mobile.device_class`, seguidos do serviço MobileGestalt. O serviço respondeu com `Status Success` e confirmou `CPUArchitecture armv7f`. Nenhuma capacidade de RAM foi retornada entre os campos registrados. As informações obtidas não permitem substituir a especificação pública por uma medição de toda a RAM instalada nesta unidade.

<a id="divergencia"></a>

## 19. 19:20:14 · Divergência na primeira reconstrução concluída

A [execução iniciada às 19:17:52](../registros/reconstrucao-20261230T191752Z.log) concluiu a compilação e o empacotamento aproximadamente 142 segundos depois. O [registro da configuração](../registros/reconstrucao-20261230T191752Z-configurar.log) e o [registro do Kconfig](../registros/reconstrucao-20261230T191752Z-kconfig.log) são os da árvore nova. Os cinco hashes conferiram com o manifesto que a reconstrução acabara de gerar. A verificação seguinte, contra a entrega original, falhou no primeiro `cmp`. A primeira diferença na `zImage` ocorreu no byte 45.

O script preservou a pasta temporária para diagnóstico. Os arquivos da seção 11 continuaram em `saida/`. A `zImage` dessa pasta é a que foi iniciada em QEMU e relida do armazenamento da Apple TV.

<a id="evidencias"></a>

## 20. 19:20:19 · Conferência da entrega original sem o diretório de trabalho

O [verificador de evidências](../testes/evidencias.py) comparou os artefatos com os registros preservados e os scripts do sistema em RAM. Ele usa a biblioteca padrão do Python, dispensa `.trabalho/`, não acessa o USB e não precisa recompilar ou iniciar a imagem.

```bash
./testes/evidencias.py
```

O [primeiro registro dessa execução](../registros/evidencias-01.log) contém 20 verificações aprovadas.

| Grupo | O que foi comparado |
|---|---|
| Arquivos | Cinco SHA-256, cabeçalho ARM, árvores de placas distintas e composição e alinhamento do pacote da Apple TV. |
| Imagem | Código Linux descompactado, versão, configuração `IKCONFIG` embutida idêntica a `kernel.config`, drivers exigidos e opções incompatíveis com o perfil em RAM. |
| CPIO | Arquivo lido em memória, quatro scripts executáveis iguais às versões em `sistema/`, uma única chave pública autorizada, permissões do arquivo e ausência do cabeçalho de chave privada procurado. |
| Placa | Três relatórios de hardware coincidentes, sessão confiável, hash do DTB, 15 primeiras faixas de registradores e 12 listas de interrupções. |
| Dados persistidos | Três leituras válidas dos cinco arquivos da pasta AFC, com tamanhos e hashes esperados. O registro da tentativa malsucedida também foi exigido. |
| Sequência de eventos | Os produtos USB apareceram na ordem normal, recuperação e normal. O relatório da VM contém o SHA-256 da imagem de referência, a identificação V2P-CA9, a versão do kernel, o teste por SSH e o desligamento. |

Esse verificador confere a coerência entre os arquivos e os registros de 30/12/2026. Ele não repete as leituras físicas nem executa a VM. O resultado permanece válido para a entrega original mesmo que uma nova construção em outro diretório gere uma imagem com hash diferente.

<a id="origem-diferencas"></a>

## 21. A partir de 19:20:24 · Origem das diferenças entre construções

**19:20:24.** A [comparação dos manifestos e arquivos intermediários](../registros/diferencas-01.log) separou as diferenças. O CPIO, o mapa de símbolos `System.map`, `kernel.config` e as duas árvores de dispositivo coincidiram. Mudaram a imagem ARM descompactada `Image`, a `zImage` e o pacote que contém essa `zImage`.

| SHA-256 de arquivo | Imagem de referência | Primeira reconstrução concluída |
|---|---|---|
| `zImage` | `b5445b34…` | `693a1377…` |
| Pacote para a Apple TV | `0153b161…` | `04e21d43…` |
| CPIO do sistema em RAM | `de9e7739…` | `de9e7739…` |
| `System.map` | `705e6f92…` | `705e6f92…` |

**19:20:31.** A [contagem das diferenças](../registros/diferencas-02.log) encontrou 40 bytes diferentes entre dois arquivos `Image` de 16.269.780 bytes cada. Os intervalos correspondiam aos dois identificadores de compilação GNU de 20 bytes do kernel e da biblioteca virtual vDSO. Havia 1.444 objetos com diferenças. A configuração incluía `CONFIG_DEBUG_INFO=y` e informações de depuração DWARF no formato padrão da cadeia de compilação. O passo seguinte investigou os caminhos absolutos registrados na compilação em outra pasta.

**19:20:45–19:20:49.** No [primeiro teste de ajuste dos caminhos](../registros/prefixo-01.log), o arquivo `arch/arm/kernel/head.o` coincidiu. O objeto `net/devres.o` e a biblioteca `arch/arm/vdso/vdso.so` continuaram divergentes. O primeiro ajuste, portanto, não resolveu o problema de reprodução byte a byte.

**19:21:00.** A [análise das seções ELF e das tabelas de depuração DWARF](../registros/prefixo-analise.log) mostrou uma entrada extra para `devres.c` na tabela de arquivos gerada pelo GCC 13 e alteração de índices `DW_AT_decl_file`. O primeiro teste havia usado `-fdebug-prefix-map` para substituir o caminho geral da pasta temporária pelo caminho do projeto de referência, afetando os diretórios de fontes e objetos. A inspeção incluiu as opções de compilação aplicadas à vDSO. A [documentação do Kbuild sobre caminhos absolutos](https://docs.kernel.org/kbuild/reproducible-builds.html#absolute-filenames) descreve como o diretório pode afetar o resultado de uma compilação.

**19:21:18–19:21:27.** No [segundo ensaio de caminhos](../registros/prefixo-02.log), a comparação `diff -qr` das fontes recém-extraídas e adaptadas com as originais não encontrou diferenças. Usou-se então o caminho original das fontes e o mapeamento apenas do diretório de objetos. Os objetos `net/devres.o`, `arch/arm/kernel/head.o`, `arch/arm/vdso/vgettimeofday.o`, `arch/arm/vdso/note.o` e a biblioteca `arch/arm/vdso/vdso.so` ficaram idênticos aos originais, inclusive o identificador de compilação da vDSO. Esse teste cobriu uma amostra dos arquivos. Ainda faltava confirmar o resultado em uma reconstrução completa.

<a id="segunda-compilacao"></a>

## 22. 19:21:41 · Terceira execução da rotina de reprodução

O [script de reprodução](../scripts/reproduzir.sh) passou a definir `FONTE_DE_REFERENCIA`, `KCFLAGS` e `KAFLAGS`. Os dois últimos fornecem aos compiladores de C e de código de montagem o mesmo ajuste de caminho dos objetos. O [script de compilação](../scripts/compilar.sh) passou a exigir `diff -qr` sem diferenças antes de usar o caminho original das fontes. Uma diferença nessa comparação interrompe a rotina.

**19:21:41.** Começou a [terceira execução em outra pasta](../registros/reconstrucao-20261230T192141Z.log). Os objetos, o CPIO e a saída foram gerados em locais novos, sem copiar os objetos prontos ou a chave privada. Esse método testa a reprodução no servidor usando o mesmo caminho absoluto das fontes verificadas. Uma construção em outra máquina, com outro caminho, outra cadeia de compilação ou outra chave de acesso, pode gerar hashes diferentes.

<a id="substituicao"></a>

## 23. 19:22:22 · Prioridade de substituir o sistema antigo

O usuário explicou que o software original estava muito lento, já não funcionava bem e não recebia mais atualizações. Reiterou que aceita perder o sistema e os dados da Apple TV. Nas palavras dele, “A ideia é instalar outro sistema (linux leve) sem salvar nada do antigo.”

O objetivo passou a ser avaliado pela possibilidade de uma **substituição integral, com partida a frio apenas pela tomada**. Não foi feito backup de conteúdo pessoal ou cópia do sistema antigo. Os arquivos baixados por AFC para conferência pertenciam ao conjunto recém-enviado pelo próprio projeto. Os relatórios de modelo, versão, hardware e comunicação servem ao diagnóstico.

| Resultado possível | Evidência necessária | Situação nesta etapa |
|---|---|---|
| Arquivos Linux persistentes | Desligar, religar e reler os mesmos arquivos, conferindo o conteúdo. | Comprovado por AFC, inclusive após o ciclo de alimentação. A Apple TV voltou a executar o software da Apple. |
| Linux em RAM no aparelho | O kernel assume a CPU da própria J33iAP. Uma sessão no aparelho identifica Linux, o modelo da placa e o sistema em RAM. | A imagem rodou em ARM emulado. Falta o ensaio físico. Uma execução temporária ainda pode depender de um computador a cada partida. |
| Partida pela tomada com uma etapa intermediária da Apple | Após a alimentação ser restabelecida sem computador, uma etapa do sistema Apple encaminha a inicialização ao Linux. | Há relatos externos em equipamento preparado. A unidade deste projeto ainda retorna ao sistema da Apple. Essa estratégia depende de componentes da instalação anterior. |
| Substituição integral por Linux leve | O equipamento desligado inicia o Linux sem assistência USB, sem depender da instalação antiga do sistema Apple, e volta a fazê-lo depois de um novo ciclo de alimentação. | Objetivo final do usuário. Falta demonstrar a partida independente no A1469 e a disponibilidade de armazenamento utilizável pelo Linux. O perfil de diagnóstico atual nem habilita os controladores NAND. |

Até esse momento, a manutenção do sistema Apple havia sido uma decisão técnica. Ele ainda oferecia os serviços de identificação, diagnóstico e transferência de arquivos. Apagá-lo antes de dispor de uma sequência de partida alternativa funcional poderia eliminar esse acesso sem produzir uma unidade que inicialize Linux. A mensagem seguinte tornou essa ordem de execução uma condição expressa do usuário.

<a id="preservacao"></a>

## 24. 19:23:11 · Condição para remoção do sistema Apple

O usuário confirmou a ordem das operações com a instrução “sim, use o sistema da apple enquanto precisar usar. Só remova ele quando tiver sucesso em instalar outro sistema.”

**A decisão em vigor é manter o sistema Apple até o substituto estar instalado e funcionar na própria unidade.** Para o objetivo de partida independente, é preciso demonstrar que a Apple TV inicia o sistema novo ao voltar a receber energia, sem depender do computador. Também é preciso saber quais componentes de inicialização continuam indispensáveis. Remover uma etapa ainda usada para iniciar o novo sistema impediria a própria partida.

A cópia por AFC, a validação do pacote, a execução em QEMU ou um ensaio temporário em RAM não atendem sozinhos a essa condição. Como o aparelho ainda dependia do sistema Apple, não se iniciou sua remoção. A instrução não alterou a dispensa de backup dos arquivos pessoais antigos.

<a id="sucesso-reconstrucao"></a>

## 25. 19:24:05 · Reconstrução idêntica aos artefatos originais

A [terceira execução](../registros/reconstrucao-20261230T192141Z.log) concluiu em 144 segundos. Primeiro, a comparação das duas árvores do Linux passou. O processo compilou novamente a partir da árvore de referência verificada, com diretório de objetos novo e os ajustes da seção 22. O [registro do configurador](../registros/reconstrucao-20261230T192141Z-configurar.log) e o [registro do Kconfig](../registros/reconstrucao-20261230T192141Z-kconfig.log) preservam os passos anteriores à compilação.

Os cinco arquivos da nova construção passaram no teste de SHA-256. A comparação direta `cmp` comprovou igualdade byte a byte da `zImage`, do DTB da J33iAP, de `kernel.config`, do pacote ARM, do DTB virtual e de `SHA256SUMS`. A rotina não utilizou o USB. O ajuste dos caminhos de depuração resolveu a divergência observada na construção das 19:17:52, nas condições desta bancada.

<a id="mapa-pesquisa"></a>

## 26. Cerca de 19:24:14 · Consolidação dos resultados da pesquisa

O [relatório de pesquisa](PESQUISA.md) reuniu as fontes, a diferença entre as duas revisões da Apple TV 3, o grau de evidência de cada projeto e os possíveis usos depois de uma partida física. A hora corresponde ao registro do documento. As buscas ocorreram em várias etapas durante o trabalho.

- O [A5Linux](https://github.com/redneck7194/a5linux) citava o chip 8942 de outro equipamento. As referências do [OSMC para a Apple TV original](https://osmc.tv/2015/11/osmc-arrives-for-original-apple-tv/) e o [aviso de fim de suporte](https://osmc.tv/2017/09/saying-goodbye-to-apple-tv/) diziam respeito à primeira geração. O [Asahi Linux](https://asahilinux.org/about/) tem outro conjunto de Macs e chips como alvo.
- A [documentação da Apple sobre restauração](https://support.apple.com/pt-br/108897) confirma que o procedimento reinstala o software da Apple. A consulta à documentação sobre aplicativos também descartou a App Store nessa geração. Nenhuma dessas etapas ofereceu instalação de Linux.
- O [DTS da J33iAP](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/arch/arm/boot/dts/apple/s5l8947x-j33iap.dts) reserva 8 MiB para vídeo dentro da faixa principal de 496 MiB. A [placa VExpress do QEMU](https://www.qemu.org/docs/master/system/arm/vexpress.html) utiliza outro mapa de memória e controladores diferentes.
- As medições de H.264 da seção 13 indicam margem pequena para 720p a 30 quadros/s e desempenho insuficiente para 1080p a 30 quadros/s por CPU naquela bancada. A pesquisa favoreceu testar primeiro um serviço leve por Ethernet depois de viabilizar o boot físico. A decisão final de uso fica para essa etapa.

<a id="reteste"></a>

## 27. 19:24:22–19:24:32 · Repetição das validações no servidor

O [segundo teste da imagem](../registros/validacao-imagem-02.log) passou nas mesmas 14 verificações da seção 11, com os mesmos resumos SHA-256 da imagem de referência e do pacote. O [segundo teste integrado](../registros/teste-20261230-192422.txt) iniciou novamente a `zImage` com o DTB VExpress. O [console preservado](../registros/qemu-20261230-192422.log) registra a sequência de inicialização e desligamento da VM.

| Execução | Tempo até SSH e prompt | Resultado |
|---|---:|---|
| [19:09:03](../registros/teste-20261230-190903.txt) | 7,31 s | Console, SSH, escrita em RAM e desligamento aprovados. |
| [19:24:22](../registros/teste-20261230-192422.txt) | 7,21 s | Os mesmos testes passaram com a mesma imagem. |

Nas duas rodadas a máquina virtual identificou a placa `V2P-CA9` e o kernel `7.3.11-a1469-ram`, um núcleo, um único shell, estado `tainted` zero e ausência dos dispositivos NAND verificados. Os tempos foram medidos pelo servidor e se aplicam somente à emulação.

<a id="arquivamento"></a>

## 28. Cerca de 19:25 · Preservação das evidências das tentativas anteriores

**19:25:00.** O ambiente bloqueou uma operação que agrupava a cópia dos logs com uma remoção forçada de diretórios temporários. As duas tarefas foram separadas. A revisão passou a tratar explicitamente cada diretório da recompilação.

**19:25:06.** Foram preservadas em `registros/` as saídas do monitor do QEMU da execução com [`Image`](../registros/monitor.log) e da execução com [`zImage`](../registros/monitor-z.log). Os arquivos conservaram os horários originais das leituras de 19:06. As linhas de registradores pertencem ao processador emulado.

**19:25:11.** O [manifesto da reconstrução divergente](../registros/sha256-reconstrucao-divergente.txt) foi guardado separadamente do [manifesto de referência](../saida/SHA256SUMS). O primeiro permite comparar os resultados intermediários da seção 21. A conferência da entrega usa o segundo.

**19:25:12–19:25:14.** Após confirmar que os dois caminhos pertenciam às tentativas de recompilação, a equipe retirou somente essas duas pastas temporárias do servidor, sem remoção forçada. O uso de espaço em `.trabalho/` caiu de aproximadamente 5,6 GiB para 2,8 GiB. Os cinco artefatos originais permaneceram íntegros. A operação não incluiu nenhum arquivo na Apple TV.

<a id="somente-console"></a>

## 29. 19:25:27–19:25:44 · Revisão dos testes e ensaio sem rede

**19:25:27.** O [teste de reinício](../testes/reinicio.py) passou a reconhecer a enumeração `05ac:1281`, informar ao operador como reconectar depois de uma partida sem USB e alertar para não restaurar o aparelho. A janela de espera pelo retorno ao modo normal passou de 150 para 360 segundos. Ao voltar, o script exige a identificação da mesma unidade antes de prosseguir e pode repetir a leitura do AFC se o serviço ainda estiver indisponível. A alteração foi verificada com a ajuda e em simulações. O reinício físico das 19:12 não foi repetido.

**19:25:41.** Foi ensaiado o novo modo `--somente-console` do [teste de QEMU](../testes/qemu.py). A finalidade é permitir que o teste de execução seja repetido sem depender da chave privada do projeto, de SSH ou de um redirecionamento de porta. O script pode usar o executável do QEMU extraído no projeto ou o `qemu-system-arm` instalado no servidor.

```bash
./testes/qemu.py --somente-console
```

O [relatório do ensaio](../registros/teste-20261230-192541.txt) registrou 2,50 s até o prompt. O [console da máquina virtual](../registros/qemu-20261230-192541.log) confirmou o diagnóstico da V2P-CA9, ARMv7, kernel esperado, contador `tainted` zero e apenas a interface de loopback. O teste obteve `SERIAL_SOZINHA_OK` e a VM desligou normalmente. Esse tempo mede a disponibilidade do console. As execuções de 7,31 e 7,21 segundos aguardavam também o SSH.

<a id="origens"></a>

## 30. 19:25:59–19:26:21 · Origem dos pacotes e confirmação da rede após a partida

**19:25:59–19:26:01.** O projeto reuniu os 61 endereços de download em uma [tabela de pacotes](../referencias/pacotes.tsv). Cada linha identifica o diretório de destino, o SHA-256 e o endereço HTTPS do arquivo Ubuntu. O [registro da conferência](../registros/versoes-fixas.log) contabiliza 46 ferramentas, seis pacotes do cliente USB e nove do ambiente ARM, conferidos com os índices e os arquivos locais.

**19:26:21.** A [rotina de confirmação da rede](../scripts/confirmar-rede.py) repetiu a associação da unidade USB ao anúncio AirPlay. Ela verifica a identidade USB antes e depois da consulta local `avahi-browse -rptk _airplay._tcp`, exige coincidência do modelo e da identidade Ethernet e elimina endereços repetidos. O [registro de rede](../registros/rede-20261230T192621Z.json) indica uma correspondência IPv4 para o aparelho `AppleTV3,2`, placa `J33iAP`, software `12H1006`. O arquivo preserva a contagem e o resultado da comparação, sem registrar a identidade individual ou endereços.

```bash
./scripts/confirmar-rede.py
```

A consulta confirma o anúncio do serviço da Apple depois do retorno ao modo normal. Não testa o driver Ethernet do Linux e não exige abrir uma sessão SSH na Apple TV.

<a id="simulacoes"></a>

## 31. 19:26:45–19:26:59 · Simulações de falhas de operação e nova execução da VM

O [teste de operações](../testes/operacoes.py) substitui as interações USB por respostas de teste, usa diretórios temporários e trata qualquer chamada inesperada de cliente externo como erro. A intenção é examinar as recusas e as tentativas de recuperação sem provocar essas situações na Apple TV física.

| Área | Cenários simulados |
|---|---|
| Identidade | Outra revisão de Apple TV, duas unidades detectadas e sessão sem confiança. Os três casos devem interromper a operação. |
| Arquivos | Consulta a uma pasta ausente, tentativa de cópia para uma pasta existente e falta de espaço. A consulta não cria a pasta, o envio não sobrescreve e a capacidade insuficiente impede a gravação. |
| Reinício | Falta da opção explícita, troca de unidade antes do comando e um ciclo com passagem pela recuperação e demora do AFC. Nos dois primeiros casos o reinício deve ser impedido. No terceiro, espera-se um único reinício simulado, um único aviso de recuperação e nova consulta de leitura. |

**19:26:45.** A [primeira rodada](../registros/teste-operacoes-01.log) teve seis aprovações e três erros. Os cenários de arquivos geraram as três recusas esperadas, mas um segundo erro ocultou o resultado. Os logs simulados estavam em `/tmp`, fora do diretório raiz do projeto. Ao exibir o caminho do relatório, `log.relative_to(ROOT)` lançou `ValueError`.

**19:26:49.** O teste passou a criar seu diretório temporário sob a raiz do projeto. A [segunda execução](../registros/teste-operacoes-02.log) terminou em 0,064 s, com nove aprovações. A correção foi no ambiente de simulação. Não houve nova cópia nem novo reinício no equipamento físico.

```bash
./testes/operacoes.py
```

**19:26:49–19:26:59.** Após acrescentar a opção `--somente-console`, repetiu-se o teste padrão `./testes/qemu.py` para verificar se o modo com SSH continuava funcionando. O [relatório iniciado às 19:26:50](../registros/teste-20261230-192650.txt) registrou 6,41 s até SSH e prompt. A mesma `zImage` passou nos testes de console, chave de acesso, CPU, shell, raiz em RAM, ausência de NAND e desligamento. O [console registrado](../registros/qemu-20261230-192650.log) pertence à VM.

<a id="offline"></a>

## 32. 19:27:19–19:27:24 · Preparação em outra pasta sem downloads

O [preparador de versões fixas](../scripts/pacotes-fixos.py) confere a lista `pacotes.tsv` com os três manifestos de SHA-256 da seção 14. Para cada arquivo, procura uma cópia válida no cache. A opção `--cache` permite indicar outra pasta de pacotes para leitura. Em modo `--offline`, o script falha se faltar um pacote válido. Ele não substitui um arquivo divergente ou uma pasta de ferramentas já existente.

**19:27:19.** O [registro de preparação sem rede](../registros/pacotes-offline.log) confirma a verificação dos 61 pacotes, a extração em outra pasta de trabalho dos grupos `host`, `usb` e `armhf` e a nova verificação dos arquivos. Foram confirmados o cliente `ideviceinfo` 1.4.0, o GCC ARM 13.3.0, o modelo `S5L8947X j33iap` do DTB e o QEMU 8.2.2. A leitura da versão do cliente USB não precisou de comunicação com o aparelho.

**19:27:21–19:27:24.** A nova pasta forneceu as ferramentas para outro ensaio em QEMU pelo console, sem SSH, sem rede e sem usar a chave privada do projeto. A VM iniciou a imagem de referência, abriu o prompt em 2,50 s, passou na verificação de arquitetura, placa e diagnóstico e desligou. O [relatório do ensaio isolado](../registros/teste-20261230-192721.txt) e o [console correspondente](../registros/qemu-20261230-192721.log) foram preservados ao retirar a pasta temporária.

Com o cache completo no projeto, a verificação dos pacotes locais e o teste pelo console podem ser chamados separadamente.

```bash
./scripts/pacotes-fixos.py --conferir
./testes/qemu.py --somente-console
```

<a id="guias"></a>

## 33. 19:28:34 · Entrega das instruções de conferência

O [resumo do projeto](../README.md) registrou o estado do aparelho, os cinco arquivos de dados na Apple TV, a diferença entre o acesso USB e a partida efetiva do Linux e a decisão do usuário sobre a preservação do sistema. O [guia de reprodução](REPRODUCAO.md) reuniu as verificações do pacote, as simulações de operação, o ensaio em QEMU, as consultas de leitura na unidade física, a preparação de pacotes e a reconstrução do kernel.

As operações históricas de cópia e reinício ficaram separadas das verificações de rotina. O guia explica que uma compilação nova deve ser feita em pasta separada para preservar os arquivos de referência, os registros e o teste de integridade da entrega original. Não é necessário conectar a Apple TV para conferir as evidências já preservadas.

Na revisão cruzada dos documentos, a descrição da tentativa AFC malsucedida foi ajustada para identificar `devinfo`, e a versão do `afcclient` foi explicitada. Isso distingue a tentativa de leitura após o reinício da falha SSL com a biblioteca 1.3.0 no começo do projeto.

<a id="entrega"></a>

## 34. 19:29:21–19:29:35 · Montagem da entrega e ensaio de extração

**19:29:21–19:29:22.** A [rotina de arquivamento](../scripts/arquivar.py) montou a primeira edição de `entrega/AppleTV-A1469-2026-12-30.zip`. A seleção inclui o resumo, a documentação, os scripts, as configurações, as referências, os registros, os testes e os artefatos compilados. A pasta `.trabalho/`, com o cache, os objetos de compilação e a chave privada, fica fora da entrega.

O programa conferiu o formato dos JSONs, a sintaxe dos scripts e 240 links internos e âncoras na primeira montagem. O número de links corresponde àquela revisão, anterior ao encerramento do diário. A rotina gerou `MANIFESTO.sha256` para o conteúdo interno, testou o CRC das entradas, releu cada arquivo do ZIP para compará-lo com a origem e gravou o SHA-256 do próprio ZIP em `entrega/SHA256SUMS`. O manifesto externo fica ao lado do arquivo compactado.

**19:29:30–19:29:35.** O [ensaio da edição preliminar](../registros/ensaio-entrega.log) conferiu o SHA-256 externo, extraiu a entrega em uma pasta vazia, verificou o manifesto interno e repetiu as 20 verificações de evidências e as nove simulações de operações. Os 61 pacotes vieram do cache local do servidor, sem downloads. A extração dos grupos `host`, `usb` e `armhf` preparou o QEMU para executar a cópia da imagem contida no ZIP.

**19:29:32.** O [teste da VM a partir da entrega extraída](../registros/teste-20261230-192932.txt) obteve o prompt em 2,50 s. O [console preservado](../registros/qemu-20261230-192932.log) registra o diagnóstico e o desligamento da VM. O ensaio dispensou a Apple TV, rede virtual e chave privada do projeto.

Para conferir o ZIP na pasta original do servidor, usa-se o manifesto externo.

```bash
(cd entrega && sha256sum -c SHA256SUMS)
```

Dentro da pasta extraída do ZIP, a conferência dos arquivos usa outro manifesto.

```bash
sha256sum -c MANIFESTO.sha256
python3 testes/evidencias.py
python3 testes/operacoes.py
```

Os registros desse ensaio e o encerramento do diário foram acrescentados depois da primeira montagem. O SHA-256 da edição entregue deve ser consultado em `entrega/SHA256SUMS`.

<a id="encerramento"></a>

## 35. 19:29:49–19:29:53 · Última verificação do equipamento e do servidor

**19:29:49–19:29:50.** O [último registro da unidade](../registros/estado-final.log) confirma o modo normal `05ac:12a7`, placa `J33iAP`, produto `AppleTV3,2`, sistema Apple `8.4.4 / 12H1006`, firmware `iBoot-2261.30.37`, confiança validada e serviço AFC disponível. A consulta final leu apenas os metadados dos cinco arquivos da pasta `/Linux-A1469`. Os tamanhos permaneciam os da seção 12 e somavam 9.884.830 bytes. A última comparação integral de conteúdo no aparelho foi a das 19:16:28. A consulta de encerramento não constituiu uma quarta releitura.

No servidor, a conferência dos cinco arquivos de `saida/` passou. A revisão do Velliangiri coincidiu com a selecionada e o verificador de código voltou a aprovar os 271 arquivos. Às 19:29:53, não havia processo do QEMU ou do monitor `udevadm` em execução na sessão do usuário.

**Estado ao encerrar esta rodada.** O acesso USB e a persistência dos cinco arquivos foram demonstrados na unidade física. O kernel ARMv7 foi reconstruído e executado em QEMU. Falta demonstrar a inicialização de Linux na J33iAP e sua partida autônoma. O aparelho continua com o software Apple funcional para os serviços de diagnóstico e de arquivos. A condição do usuário para remoção do sistema original permanece em vigor.
