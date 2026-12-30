# Como verificar e reproduzir o projeto

[Resumo](../README.md) · [Pesquisa](PESQUISA.md) · [Diário completo](DIARIO.md)

As instruções partem da raiz do projeto. Os comandos de conferência abaixo não reiniciam a Apple TV e não alteram seus arquivos. Os utilitários criam registros locais. As duas operações que modificam o estado do equipamento são descritas separadamente no fim.

## 1. Conferir a entrega com Python 3

```bash
(cd saida && sha256sum -c SHA256SUMS)
python3 testes/evidencias.py
python3 testes/operacoes.py
```

O [verificador da entrega](../testes/evidencias.py) usa apenas a biblioteca padrão. Ele compara a imagem ARM de 30/12/2026 com os manifestos, lê em memória o kernel XZ, a configuração do kernel e o CPIO incorporado, e compara os quatro scripts instalados com os arquivos em [sistema](../sistema/). Também cruza a imagem com os três relatórios completos de transferência, os diagnósticos físicos, a tentativa de leitura que falhou, a sequência USB e a sessão QEMU. O [resultado de referência](../registros/evidencias-01.log) tem 20 verificações. A finalidade é conferir a consistência da entrega histórica. Se gerar outra imagem, esse teste continuará exigindo a original.

Os [testes das operações](../testes/operacoes.py) substituem os comandos de hardware por respostas simuladas. Cobrem seleção de modelo, conflito de unidades, falta de confiança, espaço insuficiente, recusa de sobrescrita, consulta sem criação de pasta, opção explícita de reinício, troca de unidade e recuperação com AFC ainda indisponível. Veja [as nove verificações](../registros/teste-operacoes-02.log).

## 2. Repetir o teste de execução

No servidor original, o QEMU extraído localmente já está disponível. Em outro computador, o modo de console procura também `qemu-system-arm` no PATH. É preciso suporte à máquina `vexpress-a9`. O teste foi feito com QEMU 8.2.2 no Ubuntu 24.04.5 x86-64.

```bash
python3 testes/qemu.py --somente-console
```

O [teste somente pelo console](../registros/teste-20261230-192721.txt) funciona sem chave privada e sem rede virtual. Confirma arquitetura, versão e modelo, pede o diagnóstico e desliga a VM. Para o teste integrado na pasta original, use o modo padrão.

```bash
python3 testes/imagem.py
python3 testes/qemu.py
```

[imagem.py](../testes/imagem.py) também compara a descompactação com o objeto `Image` da compilação e confere a chave pública autorizada. O teste com SSH depende da chave de cliente local em `.trabalho/chaves/cliente`, gerada para este projeto. A chave privada não faz parte da imagem nem da entrega compactada. Não a publique. O QEMU aceita a conexão somente em porta temporária de `127.0.0.1`, com rede virtual restrita. O teste obtém a chave pública de host da própria sessão pelo console, valida a identidade do servidor SSH, executa comandos em RAM e encerra a VM. O teste deve terminar com `SSH_E_RAM_OK` e confirmação de desligamento.

A [placa VExpress](https://www.qemu.org/docs/master/system/arm/vexpress.html) usa uma CPU Cortex-A9, 512 MiB, seus próprios temporizadores, controladores e uma árvore diferente. O teste usa [a mesma zImage](../saida/zImage) transferida ao aparelho. O DTB de teste é [vexpress-v2p-ca9.dtb](../saida/vexpress-v2p-ca9.dtb). Ele não foi enviado à Apple TV. O QEMU não iniciou o pacote específico da J33iAP nem testou seus periféricos.

## 3. Inspecionar a Apple TV por USB, sem gravar

Use o servidor pareado que já possui `usbmuxd` e o cabo de dados que funcionou. Para ligar esta unidade normalmente, conecte primeiro só a alimentação. Espere o LED estabilizar e então conecte o micro-USB. O resultado observado foi `05ac:12a7`. Se aparecer `05ac:1281`, o equipamento está em recuperação. Durante os testes foi possível voltar ao modo normal desconectando o USB, tirando a alimentação por dez segundos, religando só a alimentação, aguardando aproximadamente um minuto e só então conectando o micro-USB.

```bash
lsusb -d 05ac:
./scripts/aparelho.py
./scripts/arquivos.py
./scripts/confirmar-rede.py
```

| Verificação | O que esperar |
|---|---|
| [Identificação](../scripts/aparelho.py) | Uma única unidade compatível, confiança válida, leitura da árvore Apple e comparação com [o DTB físico](../saida/s5l8947x-j33iap.dtb). A conferência de 15 faixas e 12 listas de interrupções não substitui um teste elétrico dos periféricos. |
| [Releitura AFC](../scripts/arquivos.py) | Cinco linhas `OK` e JSON em `registros/`. O cliente baixa só os arquivos da pasta do projeto para uma área temporária do servidor e os compara byte a byte e por SHA-256. Se o serviço ainda não respondeu após a partida, aguarde e repita a leitura sem opções. |
| [Rede](../scripts/confirmar-rede.py) | Com Avahi e AirPlay disponíveis, o script compara o modelo e a identidade Ethernet lida por USB com o anúncio local. A ausência de anúncio não implica perda do USB. O relatório não grava o endereço físico do aparelho. |

O código de saída de algumas consultas do `afcclient 1.4.0` não distingue todos os erros de arquivo. O script também confere o texto da resposta, o tipo e o tamanho. O manifesto em `saida/` inclui configuração e DTB de teste. O manifesto transferido pelo AFC lista quatro arquivos, inclusive [LEIA-ME.txt](../config/LEIA-ME-AFC.txt). O quinto arquivo enviado é o próprio manifesto.

## 4. Recriar as ferramentas

Na pasta de trabalho atual, nada precisa ser instalado. Para validar o cache de 61 pacotes ou extrair as dependências em uma cópia separada, use o [preparador de versões fixas](../scripts/pacotes-fixos.py).

```bash
# Na pasta original, examinar o cache sem instalar.
./scripts/pacotes-fixos.py --conferir

# Numa cópia separada, usar o cache verificado deste servidor.
./scripts/pacotes-fixos.py --offline --cache /home/tarik/Projetos/Apple_TV_antigo/.trabalho/pacotes
```

Sem os pacotes em cache, executar o mesmo script sem argumentos usa os [endereços de origem e hashes fixados](../referencias/pacotes.tsv) por HTTPS. Os espelhos podem deixar de servir versões antigas. O script confere [46 pacotes do host](../referencias/ferramentas.sha256), [6 do cliente USB](../referencias/cliente-usb.sha256) e [9 para ARM](../referencias/ubuntu-armhf.sha256), extrai com `dpkg-deb` no projeto e mantém diretórios de ferramentas que já existirem. Não roda instaladores do sistema. No [ensaio sem rede](../registros/pacotes-offline.log), essa etapa preparou uma cópia sem chaves e a VM respondeu pelo console.

O conjunto foi escolhido para o ambiente do servidor e aproveita ferramentas básicas já disponíveis, como Bash, Git, Python 3, curl, Make, GCC nativo, binutils, patch, Perl, utilitários de compressão, OpenSSH e dpkg. A preparação inicial usou [consulta ao APT local](../scripts/ferramentas-locais.py) e [índices assinados do Ubuntu](../scripts/pacotes.py), com `gpgv` e o chaveiro do Ubuntu. Esses dois scripts originais resolvem versões de acordo com os índices presentes. Para preservar as versões da sessão, prefira o manifesto fixado.

## 5. Reproduzir a construção desta unidade

Na árvore **original deste servidor**, o comando abaixo compara os resultados sem substituir `saida/`. Requer o código-fonte que foi preparado em `.trabalho/fontes/`, os pacotes em cache e os artefatos de referência. A segunda árvore usa cerca de 3 GiB temporários. Não é necessário conectar o dispositivo.

```bash
JOBS=10 ./scripts/reproduzir.sh
```

O [script](../scripts/reproduzir.sh) extrai novamente os pacotes do compilador e as ferramentas ARM, extrai o Linux em nova pasta, reaplica as adaptações e compara a árvore completa com a fonte original. Só então compila no caminho original das fontes, com diretório de objetos vazio e separado. Reaproveita a chave **pública** incorporada à imagem de referência. Não precisa acessar a chave privada. A saída é comparada por `cmp` com os cinco arquivos originais e o manifesto. A [execução de 19:21:41](../registros/reconstrucao-20261230T192141Z.log) passou nos seis itens.

O caminho do código entra nos dados de depuração. A [documentação de compilações reproduzíveis do Linux](https://docs.kernel.org/kbuild/reproducible-builds.html#absolute-filenames) explica a função de `-fdebug-prefix-map`. Aqui, o GCC 13 também duplicou uma entrada na tabela de linhas ao mapear simultaneamente o caminho das fontes e dos objetos. A solução foi conferir as duas árvores, conservar o caminho original de fontes e remapear apenas o diretório de objetos em `KCFLAGS` e `KAFLAGS`. Uma compilação em outro caminho de fontes pode mudar os identificadores do vDSO e do kernel. A reprodução byte a byte foi demonstrada neste servidor com o caminho original.

## 6. Compilar um perfil novo sem mexer na referência

Use uma pasta de desenvolvimento separada e sem espaços no caminho. Copie apenas `scripts/`, `config/`, `sistema/`, `testes/` e `referencias/` para ela. Isso evita substituir a saída e os registros de 30/12/2026. Os comandos abaixo usam as versões fixadas e geram uma chave nova na primeira compilação.

```bash
./scripts/pacotes-fixos.py
./scripts/fontes.sh
JOBS=8 ./scripts/compilar.sh
./testes/imagem.py
./testes/qemu.py
```

O [preparador de fontes](../scripts/fontes.sh) seleciona o [commit 51f7780 do Velliangiri](https://github.com/codetiger/velliangiri/tree/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d) e verifica o [Linux 7.3.11](https://cdn.kernel.org/pub/linux/kernel/v7.x/linux-7.3.11.tar.xz) contra o [SHA-256 publicado por kernel.org](https://cdn.kernel.org/pub/linux/kernel/v7.x/sha256sums.asc). A verificação local do tarball foi de hash. Os índices Ubuntu foram verificados também por assinatura.

A [configuração](../scripts/configurar.sh) sobrepõe os arquivos públicos da placa e aplica os patches 0001 a 0006. O [ajuste do quarto patch](../config/adaptar-0004.diff) compatibiliza o contexto do código com 7.3.11. O [perfil RAM](../config/ram.config) e as [opções da placa](../config/placa-ram.dtsi) excluem os controladores NAND, a camada de tradução da memória flash, HFS+, módulos carregáveis e funções de mídia não usadas no diagnóstico. Há suporte compilado para Ethernet, HDMI e USB como periférico. Nenhum firmware da unidade foi copiado para a imagem.

O [sistema inicial](../scripts/ramfs.sh) usa executáveis armhf do Ubuntu, BusyBox 1.36.1 e Dropbear 2022.83. A raiz é volátil. O [init](../sistema/init) diferencia o equipamento e a VM pelo modelo do DTB. O [console físico previsto](../sistema/console-local) abre um shell administrativo local sem senha pelo USB serial. Trata-se de um perfil para bancada controlada. O [SSH de diagnóstico](../sistema/iniciar-rede) exige chave, não permite senha ou encaminhamentos e usa só o endereço USB `10.55.0.2` no perfil J33iAP. Esse endereço é uma configuração futura do Linux, não um serviço que esteja ativo no equipamento atual.

Uma chave nova altera o CPIO, a imagem comprimida e o pacote. A chave de host da VM também muda a cada inicialização, propositalmente. Os testes da nova compilação não devem sobrescrever os arquivos existentes no aparelho.

## 7. Operações históricas que não fazem parte da conferência

* O modo `--copiar` de [arquivos.py](../scripts/arquivos.py) foi usado uma vez. Ele exige confiança, hardware e imagem validados, espaço livre e pasta de destino ausente. Recusa sobrescrever a pasta criada.
* O [teste de reinício](../testes/reinicio.py) exige uma opção explícita. Ele solicita um reinício normal do sistema Apple. Com o cabo conectado o aparelho entrou em recuperação e exigiu intervenção física. O programa foi depois ajustado para reconhecer esse caso. As novas condições foram exercitadas por simulação, sem repetir a intervenção.
* Nenhum desses utilitários grava firmware, altera partições ou seleciona o Linux como sistema inicial. Não se deve usar o arquivo `.bin` como imagem de restauração da Apple.

Se vier a existir uma via de inicialização compatível e autorizada, o primeiro teste físico deve mostrar `S5L8947X j33iap` em `/run/placa`, `7.3.11-a1469-ram` em `uname -r` e uma resposta nova de [diagnostico](../sistema/diagnostico) pelo console do aparelho. O marcador `ATV_RAM_INIT_J33I` sai no console inicial, que pode ser a saída de vídeo. Ele pode anteceder a criação do terminal USB. Será preciso comprovar a partida autônoma e a persistência antes de retirar qualquer componente do sistema anterior.

## 8. Verificar a cópia compactada

Na pasta original, `./scripts/arquivar.py` empacota apenas o README, a lista de exclusões e os oito diretórios do projeto. Confere a sintaxe dos scripts, os links internos, o formato dos registros JSON e relê os arquivos do ZIP. O pacote inclui os binários produzidos, os guias, as tentativas e os manifestos de origem. Não inclui a pasta `.trabalho/`, os pacotes externos, a chave privada ou os registros de pareamento. Os horários técnicos estão no diário e nos próprios registros. As entradas do ZIP usam uma data fixa para que duas execuções com o mesmo conteúdo produzam o mesmo arquivo.

```bash
(cd entrega && sha256sum -c SHA256SUMS)
```

Depois de extrair o ZIP, entre na pasta `AppleTV-A1469-2026-12-30` e rode `sha256sum -c MANIFESTO.sha256`. Para repetir as verificações, siga as seções 1 e 2. O pacote conserva os caminhos do projeto no servidor. O endereço IPv4 real da unidade foi omitido do diário. Mantenha-o no ambiente do projeto.
