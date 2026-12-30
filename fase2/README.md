# Como conferir e reproduzir a segunda etapa

Comece pelo [relatório da A1469](../00-RELATORIO.md). As imagens de Linux são experimentais e não há procedimento de instalação na Apple TV de fábrica nesta entrega. Todos os caminhos abaixo partem da raiz do projeto. Os testes de VM não usam o dispositivo físico.

A pesquisa do carregador inicial continua na [fase 3](../fase3/README.md), executada por **Kimi K3.1 Pro**, com o [diário completo](../docs/DIARIO-3.md) e a [continuação preparada para MacBook](../fase3/macos/README.md).

## Verificar a entrega sem instalar nada

Em uma cópia descompactada, com Python 3.12 e os utilitários GNU de um Linux recente, execute os comandos abaixo. O primeiro pressupõe que se esteja na raiz interna do ZIP. O manifesto existe apenas na cópia distribuída.

```sh
sha256sum -c --quiet MANIFESTO.sha256
python3 testes/evidencias.py
python3 fase2/testes/verificar.py
```

A [verificação da fase 2](testes/verificar.py) lê o cabeçalho ARM, descomprime a imagem, compara a configuração incorporada, inspeciona o initramfs CPIO e verifica os DTBs em memória. No perfil J33i também confere o pacote autorrelocável, a posição da zImage e do DTB, o alinhamento e o manifesto. Ela cruza a zImage usada nos testes com os registros e valida os resultados da simulação de rede, do watchdog e da cadeia anterior ao kernel. Funciona sem usar a chave privada do dono, sem conectividade e sem executar o kernel. Os SHA-256 detectam divergências de arquivos, mas não equivalem a assinaturas de inicialização da Apple.

O [resultado da verificação do pacote de evidências](registros/verificacao-04.log) cobre também os 14 arquivos da reconstrução histórica e um QTest executado com um emulador recompilado. A [reconstrução das 21:35](registros/reproducao-20261230T213518Z.log) ampliou a comparação para 15 arquivos, incluindo o pacote de partida. Para conferir se a auditoria rejeita um arquivo incompleto ou um registro ausente, execute `python3 fase2/testes/controles.py`. O programa trabalha só em uma árvore temporária. O [registro de controle atual](registros/controles-02.log) mostra oito rejeições esperadas, com verificações positivas antes e depois.

Para validar uma nova cópia compactada sem substituir uma entrega existente, use `python3 fase2/scripts/entrega.py --ensaio`. O [empacotador](scripts/entrega.py) omite o diretório de desenvolvimento, confere os links, os arquivos de texto e os hashes, extrai o ZIP em diretório temporário e executa ambos os verificadores nessa cópia. O [script de fechamento](scripts/fechar.sh) produz o ZIP completo, um arquivo SHA-256 externo e o comprovante datado em `entrega/`.

| Diretório | Função |
|---|---|
| [saida/j33i](saida/j33i) | Kernel em RAM com a seleção de drivers para a unidade. Inclui o pacote autorrelocável com entrada, carregador, zImage e DTB. Mantém suporte a VExpress para testes. O DTB com `j33iap` no nome é o único desta pasta que descreve a placa física. |
| [saida/bancada](saida/bancada) | Perfil de laboratório com KUnit, instrumentos de teste e USB emulado. O controlador simulado pode disputar a associação USB em equipamento real. Não usar em hardware físico. |
| [saida/virtual](saida/virtual) | Três DTBs de QEMU derivados de uma cópia, explicitamente identificados como laboratório. A UART é PL011 e vários periféricos físicos estão desativados. |
| [config](config) | Fragmentos de configuração, alteração da árvore, cinco diffs de kernel e manifesto dos pacotes de construção do emulador. |
| [emulador](emulador) | Fonte do modelo final, com as versões anteriores em v1 e v2 para consulta. |
| [registros](registros) | Erros, controles, compilações e resultados. Cada console de boot tem um JSON que informa a imagem, o DTB, o resultado e o hash do console. |

## Executar os testes virtuais

No servidor original já existem os binários de trabalho em `.trabalho`. Esse diretório é privado e ficou fora da distribuição. Em outra máquina, prepare primeiro as ferramentas como descrito na próxima seção.

```sh
python3 fase2/testes/maquinas.py vexpress-a9 j33i
python3 fase2/testes/maquinas.py vexpress-a9 bancada --usb
python3 fase2/testes/maquinas.py j33i-lab j33i --ethernet --frequencias
python3 fase2/testes/maquinas.py j33i-lab j33i --partida
python3 fase2/testes/maquinas.py j33i-lab bancada --ethernet --frequencias --usb
python3 fase2/testes/maquinas.py j33i-lab bancada --ethernet --perder-irq
python3 fase2/testes/maquinas.py j33i-lab j33i --wdt --duracao 185
python3 fase2/testes/maquinas.py j33i-lab bancada --wdt --falha-wdt --duracao 185
```

O [executor](testes/maquinas.py) usa um núcleo Cortex-A9, 496 MiB para o modelo J33i e 512 MiB para VExpress. O processo recebe `-nic none`, sem discos externos ou encaminhamento USB. O monitor é um socket local temporário. O programa exige o console, comandos confirmados, o modelo esperado e encerramento da VM. Registra os resultados inclusive em falhas. Os 185 segundos permitem exceder o período de 178,96 segundos de um contador de 32 bits a 24 MHz.

A opção `--partida` executa a cadeia `entry-stub → carregador → zImage → Linux`, em vez de entregar a zImage diretamente ao carregador do QEMU. O pacote é colocado em `0x8fe00000`: usar `-kernel` o colocaria em `0x80010000`, dentro da área de destino da autocópia. O [empacotador](scripts/empacotar-j33i.sh) produz uma variante temporária com o DTB virtual e sem o HDMI anterior ao kernel, já que o modelo não implementa RGBOUT nem o transmissor. O artefato físico mantém o carregador original. O [ensaio aprovado](registros/boot-j33i-lab-j33i-20261230T213936.441434Z.json) comprova o handoff em emulação, não uma partida na unidade nem o funcionamento do HDMI.

No ensaio de interrupção suprimida deve aparecer exatamente um timeout de transmissão, seguido de recuperação, 512 quadros completos e mais 512 depois de reabrir a interface. A imagem de bancada reporta `262144`, o bit 18 de [teste dentro do kernel](https://docs.kernel.org/admin-guide/tainted-kernels.html). A imagem da placa deve reportar zero. No ensaio de falha de registro deve aparecer `WDT_LAB_EBUSY` e o erro simulado `-16`. A ausência de `/dev/watchdog` nessa VM é parte da verificação. Essa instrumentação existe exclusivamente na imagem de bancada.

Para exercitar o modelo sem um kernel, use o [QTest](https://www.qemu.org/docs/master/devel/testing/qtest.html) nas combinações abaixo.

```sh
for ram in 496 512; do
    python3 fase2/testes/qtest.py --ram-mib "$ram"
    python3 fase2/testes/qtest.py --ram-mib "$ram" --fe-loopback
    python3 fase2/testes/qtest.py --ram-mib "$ram" --fe-loopback --fe-lost-irq
done
```

O [teste adicional de SSH](testes/ssh-local.py) usa o emulador VExpress da distribuição, rede restrita e uma porta efêmera em `127.0.0.1`. Confere a chave pública do servidor temporário pelo console. A chave privada do cliente já existente no servidor é necessária para a versão autenticada. O comando de console abaixo dispensa essa chave.

```sh
python3 fase2/testes/ssh-local.py --somente-console
```

No servidor original, para a execução autenticada, use `python3 fase2/testes/ssh-local.py`. Nenhum dos dois comandos é uma conexão à Apple TV.

## Recriar as ferramentas em outro diretório

O ambiente de referência foi Ubuntu 24.04 amd64. Consulte também os [pré-requisitos da primeira etapa](../docs/REPRODUCAO.md). O procedimento usa Bash, utilitários de compilação nativos do Ubuntu, `python3`, `git`, `curl`, `gpgv`, o chaveiro de arquivo do Ubuntu, `tar`, `patch`, `dpkg-deb`, `file`, `flock`, `pkg-config`, `make`, GCC nativo e cliente OpenSSH. Reserve vários GiB para o conteúdo de trabalho. Não há necessidade de gravar no aparelho.

```sh
./scripts/pacotes-fixos.py
./scripts/fontes.sh
./fase2/scripts/fonte-qemu.py
JOBS=6 ./fase2/scripts/compilar-emulador.sh
```

O primeiro script extrai 61 pacotes locais com versões e hashes fixados. O segundo fixa o Linux 7.3.11 e o commit `51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d` de Velliangiri. O [script do emulador](scripts/fonte-qemu.py) verifica a assinatura do índice Ubuntu Noble, o índice de fontes, o arquivo de origem de QEMU 8.2.2 e [19 pacotes adicionais](config/qemu-pacotes.tsv). Os repositórios podem mudar de disponibilidade. Na máquina original, a reprodução já usou os caches locais. O QEMU é construído com TCG e suporte ao modelo em [C](emulador/j33i-lab.c), sem baixar blobs. O tarball Ubuntu +ds não inclui os arquivos EDK2, dispensáveis para estes testes Linux. O ajuste no [script de compilação](scripts/compilar-emulador.sh) evita pedir sua descompactação quando a instalação de blobs está desativada.

## Reconstruir sem sobrescrever os arquivos entregues

```sh
JOBS=6 ./fase2/scripts/reproduzir.sh
JOBS=4 ./fase2/scripts/reproduzir-emulador.sh
```

O [primeiro script](scripts/reproduzir.sh) usa uma pasta nova, os pacotes conferidos, o tarball Linux e o commit já obtidos. Extrai da zImage de referência somente a chave pública de diagnóstico. Compila os dois perfis em paralelo, com `JOBS` por perfil, e compara byte a byte os 15 arquivos, inclusive o pacote de partida e os três manifestos. O [segundo](scripts/reproduzir-emulador.sh) reconstrói o QEMU em outra árvore e repete o QTest de 496 MiB com supressão de avisos. O critério para QEMU é funcional. O executável inclui referências a caminhos de compilação e não está no ZIP.

Para modificar o kernel, use uma cópia de desenvolvimento. Os quatro comandos seguintes substituem os resultados da fase 2 **nessa cópia**. O primeiro prepara uma chave de cliente se ainda não existir. Uma chave pública diferente altera o conteúdo das imagens. Os registros arquivados continuam correspondendo aos binários de referência.

```sh
./scripts/ramfs.sh
./fase2/scripts/construir.sh j33i
./fase2/scripts/construir.sh bancada
./fase2/scripts/arvore-lab.sh
```

O [script de avisos](scripts/avisos.sh) usa as árvores compiladas no passo anterior e cria diretórios temporários de objetos para conferir oito unidades por perfil com `W=1`. Para observar o histórico sem refazer trabalhos, use o [diário](../docs/DIARIO-2.md).

## O que foi alterado

- [Pacote de partida J33i](scripts/empacotar-j33i.sh) reúne a entrada autorrelocável, o carregador anterior ao kernel, a zImage r2 e o DTB físico a partir do commit Velliangiri já fixado. A compilação não concede autorização para o firmware executar esse arquivo; ele depende de um carregador inicial ainda ausente.
- [Recepção e transmissão Ethernet](config/0100-ethernet.patch) mantêm um buffer DMA válido se faltar memória ao repor o descritor. O novo código protege a fila, usa o tamanho real após preenchimento e preserva a ordem de publicação do descritor. Consulte as [regras de DMA do Linux](https://docs.kernel.org/core-api/dma-api-howto.html) e as [orientações para drivers de rede](https://docs.kernel.org/networking/driver.html).
- [Mapeamento do PHY USB](config/0101-phy-usb.patch) diferencia um recurso opcional ausente de um intervalo declarado que não pôde ser mapeado. O [teste do PHY](testes/usb-phy-kunit.inc) executa a rotina do driver com registros em RAM. O [teste serial e de rede](testes/enlace.c) usa uma USB simulada, portas de ambos os lados e namespaces de rede separados. Veja a [documentação do Gadget Serial](https://docs.kernel.org/usb/gadget_serial.html).
- [Estado do enlace](config/0102-estado-phy.patch) expõe os parâmetros negociados pelo PHY ao ethtool e ao sysfs. [Retomada da fila](config/0103-retomada-napi.patch) agenda o processamento [NAPI](https://docs.kernel.org/networking/napi.html) quando uma conclusão não foi notificada. O [teste do MAC](testes/mac.c) exige a identificação e o endereço do dispositivo sintético antes de usar o circuito fechado.
- [Falha no registro do watchdog](config/0104-wdt-registro.patch) desarma o temporizador se o núcleo não puder assumir sua manutenção. A [simulação do erro](testes/registro-wdt.patch) é aplicada só ao perfil de bancada e exige a propriedade específica do DTB sintético. Veja a [API do watchdog](https://docs.kernel.org/watchdog/watchdog-kernel-api.html).
- [Testes de vídeo](testes/video-kunit.inc) e [testes Ethernet](testes/ethernet-kunit.inc) usam [KUnit](https://docs.kernel.org/dev-tools/kunit/index.html). A lógica de seleção de modo é exercitada sem uma tela. O componente responsável pela negociação real HDMI continua sem comprovação no aparelho.

## Conferências físicas opcionais e somente de leitura

Estes dois comandos são separados dos testes virtuais. Requerem exatamente uma unidade A1469 no modo normal e o pareamento existente com o serviço USB do servidor. O primeiro compara a descrição de hardware com a árvore do perfil j33i. O segundo relê os cinco arquivos da etapa anterior. Não os execute durante recuperação.

```sh
python3 fase2/scripts/conferir-placa.py
python3 fase2/scripts/reler-afc.py
```

Os antigos comandos de cópia e reinício não fazem parte desta conferência. Não é preciso restaurar firmware, remover arquivos ou alterar a inicialização para reproduzir os resultados. O pacote autorrelocável r2 permanece apenas no servidor; a releitura de 21:30 UTC confirmou que a unidade continua com os cinco arquivos da primeira etapa e com o sistema Apple `12H1006`.
