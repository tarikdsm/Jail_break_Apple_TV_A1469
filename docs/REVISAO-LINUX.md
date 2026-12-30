# Revisão do suporte Linux para a Apple TV A1469

**30 de dezembro de 2026, UTC** · [Histórico da primeira rodada](DIARIO.md) · [Histórico da segunda rodada](DIARIO-2.md) · [Pesquisa anterior](PESQUISA.md)

**Há suporte experimental de placa publicado. Não localizei um carregador aceito pela Apple TV de fábrica que inicie esse Linux mantendo a verificação de assinatura.** São questões técnicas distintas. O kernel ARM precisa receber o controle com memória de trabalho e uma descrição de placa compatíveis, conforme a [documentação de partida do Linux ARM](https://docs.kernel.org/arch/arm/booting.html). Um sistema inicial em RAM só pode prestar serviços depois dessa transferência.

A revisão usa como referência a [primeira configuração compilada](../saida/kernel.config), o [DTB Linux preparado para a placa](../saida/s5l8947x-j33iap.dtb), o [diagnóstico físico](../registros/aparelho-20261230T191626Z.json), o código do Velliangiri fixado em `51f7780` e o ramo J33i do Cascadia em `d48217c`. O código das duas adaptações fornece evidências de engenharia. A comprovação de funcionamento no exemplar do dono exige teste físico.

## 1. O que as fontes permitem concluir

| Fonte primária | Evidência e limite |
|---|---|
| [Apple, especificações da 3ª geração](https://support.apple.com/en-us/112429) e [modelos](https://support.apple.com/pt-br/101605) | A1469 é a revisão A da Apple TV de terceira geração, com A5 de um núcleo e porta de serviço. A identificação USB do projeto corresponde a `AppleTV3,2`, placa `J33iAP`. |
| [Linux 7.3.11](https://cdn.kernel.org/pub/linux/kernel/v7.x/linux-7.3.11.tar.xz) e [árvore ARM32 do projeto Linux](https://github.com/torvalds/linux/blob/master/arch/arm/boot/dts/Makefile) | No tarball original examinado, não há descrição correspondente à J33iAP ou os drivers específicos do projeto. O código-fonte genérico de ARMv7 pode servir de base. |
| [Velliangiri, código da J33iAP](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/arch/arm/boot/dts/apple/s5l8947x-j33iap.dts), [ensaios de bancada](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/docs/benchmarks.md) e [esclarecimento do autor](https://github.com/codetiger/velliangiri/issues/1#issuecomment-7075212975) | O projeto publica a descrição de placa e os drivers. O autor descreve testes de Linux na J33iAP e informa que o carregador anterior ao pacote não foi publicado. |
| [Project Cascadia, revisão do ramo J33i](https://github.com/evnchn-agentic/Project-Cascadia/tree/d48217cf9e77fd46feee04465b2a45e7964a61a6) e [ensaio de raiz NFS por Ethernet](https://github.com/evnchn-agentic/Project-Cascadia/commit/2f28776ca47d6b9e856138e59e88497b06db4838) | Há relato de Linux 6.12 com partida da memória interna em unidade preparada, vídeo, controle infravermelho e rede. Usar uma etapa de inicialização Apple e um arquivo interno não demonstra substituição completa. O ensaio de NFS demonstra o uso da rede pelo Linux já iniciado. |
| [Orchard, ficha do A1469](https://orchardlinux.org/devices/apple-tv-3rd-generation-rev-a/) e [matriz fixada em bf6fc7d](https://github.com/OrchardLinux/orchard/blob/bf6fc7db433e9f05973a9455425b5f0a9308d5ba/docs/compatibility.md) | A combinação exata `j33i`, `AppleTV3,2`, `12H1006` aparece como `known`. A legenda define o estado como dados de identificação. Na linha S5L8947X constam uma placa conhecida, zero em compilação e zero árvores de hardware. |
| [U-Boot para Apple](https://docs.u-boot.org/en/latest/board/apple/m1.html), [placas barebox](https://www.barebox.org/doc/latest/boards.html) e [Asahi](https://asahilinux.org/about/) | O suporte Apple documentado pelo U-Boot abrange Macs com chips da família M1 e M2 e descrições ARM64. Asahi tem como alvo Macs com Apple Silicon. O índice de placas barebox consultado também não identificou a J33iAP. Nenhum desses documentos demonstrou um caminho assinado para o A5. |
| [Instalador Debian armhf](https://www.debian.org/releases/stable/armhf/ch02s01.en.html) e [plataformas do OSMC](https://osmc.tv/wiki/general/supported-devices/) | A existência de programas Linux para a arquitetura ARMv7 é útil ao sistema em RAM. Uma distribuição depende de suporte do kernel e de inicialização para cada placa. O modelo Apple TV documentado pelo OSMC é o da primeira geração. |

**Limite da busca.** A consulta de código indexado no GitHub devolveu zero ocorrências até para um repositório onde o arquivo existia. A conclusão acima usa arquivos inspecionados diretamente, registros de autores e matrizes publicadas. Uma busca sem resultados ou a ausência de um item no índice de placas de um projeto não prova impossibilidade universal.

## 2. Controle com o Linux oficial sem adaptações

Às 19:49:17–19:49:30 UTC, a leitura do arquivo de distribuição original conferiu o SHA-256 `8113b22d40f3b971283e134e5c666b3ad7f3874d9c1e9bbc0356ca3ff6cfc65e` com o [valor do kernel.org](https://cdn.kernel.org/pub/linux/kernel/v7.x/sha256sums.asc). A pesquisa percorreu o tarball em memória antes de aplicar qualquer camada da placa. No diretório do projeto já havia uma cópia extraída e alterada para compilação, que não serviria de referência oficial.

| Conjunto verificado | Arquivos |
|---|---:|
| `arch/arm/boot/dts/` | 2.882 |
| Demais fontes de `arch/arm/` | 1.350 |
| `Documentation/devicetree/bindings/` | 5.716 |
| Drivers de E/S selecionados | 14.188 |
| **Total** | **24.136** |

Foi examinado o conteúdo de arquivos regulares com final `.dts`, `.dtsi`, `.c`, `.h`, `.yaml`, `Kconfig` ou `Makefile`. Os subdiretórios selecionados em `drivers/` foram `clk`, `irqchip`, `net/ethernet`, `phy`, `usb/dwc2`, `gpu/drm`, `tty/serial`, `i2c`, `mfd` e `regulator`. O resultado foi zero para cada expressão literal, ignorando maiúsculas e minúsculas.

```text
j33iap    s5l8947    apple,s5l8940x    apple,aic1
CONFIG_ARCH_APPLE_S5L    CONFIG_S5L_FE    CONFIG_DRM_S5L8947X
```

O resultado delimita a versão e os caminhos verificados. Drivers genéricos como DWC2, PL310, a camada de PHY Ethernet e o controlador serial Samsung continuam úteis ao adaptar o kernel.

## 3. Revisão das conexões entre drivers e árvore da placa

### USB e console

O [DTSI do Velliangiri](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/arch/arm/boot/dts/apple/s5l8947x.dtsi#L214-L256) e o [DTS da J33i do Cascadia](https://github.com/evnchn-agentic/Project-Cascadia/blob/d48217cf9e77fd46feee04465b2a45e7964a61a6/dts/j33iap.dts#L364-L375) concordam quanto ao USB DWC2 em modo periférico, IRQ 11, PHY de índice 0, nome `usb2-phy` e alocação das filas da controladora. O diagnóstico Apple da unidade corrobora a faixa e a IRQ. Algumas tabelas em [notas do Velliangiri](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/docs/pmu-mcu-and-usb.md#L89-L94) trazem números diferentes. Para esta unidade, priorizar o diagnóstico e os dois DTs.

O driver do [PHY USB](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/drivers/phy/phy-apple-s5l-usb.c#L285-L323) exige as quatro referências de relógio, incluindo `host` mesmo quando o controlador EHCI não é utilizado. Os três primeiros relógios são habilitados no registro do driver. O quarto é obtido na mesma etapa e ligado quando o lado host entra em uso. A ordem esperada é `uperf`, `otg`, `reg`, `host`, com índices 30, 31, 36 e 32.

**O seletor de frequência exige atenção.** A árvore Apple contém `ref-clock-sel = 3`. O [driver J33i do Cascadia](https://github.com/evnchn-agentic/Project-Cascadia/blob/d48217cf9e77fd46feee04465b2a45e7964a61a6/patches/files/drivers/phy/phy-apple-s5l-usb.c#L219) registra no PHY em funcionamento o valor de relógio `1` e os ajustes `0x349` e `0x6ff3`, estes últimos iguais aos da unidade. [O driver da família A5](https://github.com/rzxvx/Project-Cascadia/blob/b2f8658411c838b1bffae8cd6cda1a2609add269/devices/a5/patches/files/drivers/phy/phy-apple-s5l-usb.c#L81-L84) também distingue o valor 3 descrito na árvore do valor 1 atribuído à seleção de 24 MHz. O [código de inicialização Velliangiri](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/drivers/phy/phy-apple-s5l-usb.c#L98-L102) preserva os bits de seleção quando a propriedade `apple,ref-clock-sel` está ausente. Manter o original para comparação. Se necessário em uma nova variante, justificar a seleção 1 pelos dados do driver específico. Não há medição local de OPHYCLK em Linux.

O perfil original inclui `USB_CDC_COMPOSITE`, `USB_F_ACM`, `USB_U_SERIAL`, `USB_F_ECM` e `USB_U_ETHER`. O [init do projeto](../sistema/init) prevê `ttyGS0` para o shell e [usb0 para o SSH](../sistema/iniciar-rede). Esses dois meios dependem do mesmo controlador. A saída inicial por `tty0` é de vídeo. Uma boa regressão distingue os três eventos de diagnóstico do início, abertura do terminal e disponibilidade de rede.

### Ethernet

O equipamento informa `ethphy,smsc8742`. A [ficha original do SMSC LAN8742/LAN8742i, página 3](https://media.digikey.com/pdf/Data%20Sheets/SMSC/LAN87%2CLAN8742i_Br.pdf#page=3) especifica a interface **RMII** entre MAC e PHY. O [driver da J33i do Cascadia](https://github.com/evnchn-agentic/Project-Cascadia/blob/d48217cf9e77fd46feee04465b2a45e7964a61a6/patches/files/drivers/net/ethernet/apple/s5l-fe.c#L326) também seleciona RMII. O [DTS original do Velliangiri](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/arch/arm/boot/dts/apple/s5l8947x-j33iap.dts#L148-L164) contém `phy-mode = "mii"`. Seu [driver Ethernet](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/drivers/net/ethernet/apple/s5l_fe.c#L681-L711) usa `of_phy_get_and_connect`, que lê o modo do DT e o repassa ao PHY no [Linux](https://github.com/torvalds/linux/blob/v7.3/drivers/net/mdio/of_mdio.c#L346-L375).

Recomendo `phy-mode = "rmii"` em uma compilação separada. A correção melhora a fidelidade da descrição. Não houve teste que comprove uma falha elétrica causada pelo valor anterior. Preservar o PHY no endereço 0 do barramento MDIO, o relógio 79, a IRQ 27 do MAC e o regulador ligado ao PMU pelo I²C0. Uma contagem de IRQs do MAC não valida o PHY, que tem uma linha separada na árvore Apple. O kernel também pode monitorar o PHY por consultas periódicas.

A configuração da primeira rodada habilita o controlador, mas não sobe a Ethernet da placa real. O endereço MAC local no DTS é de exemplo. Para um futuro teste de rede em múltiplas unidades, evitar um endereço igual em todas. O driver pode gerar identificador local aleatório na ausência de endereço válido. Esse mecanismo não dá identidade de rede estável entre partidas.

### HDMI, relógios e DMA

O nó de vídeo depende do I²C2 para DDC e dos relógios do caminho de vídeo. O [DTS fixado](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/arch/arm/boot/dts/apple/s5l8947x-j33iap.dts#L214-L225) prefere 1280 × 720 a 60 Hz e o [driver DRM](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/drivers/gpu/drm/s5l8947x/s5l8947x_drm.c#L2004-L2080) consulta o adaptador e as fontes de relógio. A preferência não assegura que o monitor negocie o modo nem que o vídeo seja decodificado por hardware. As notas de 1080p da outra bancada não mudam o que foi compilado.

O [provedor de clocks](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/drivers/clk/clk-s5l8940x-pmgr.c#L96-L146) usa passos de quatro bytes a partir da base relativa `0x0f101008`. Para o controlador de DMA central, o [DTS J33i do Cascadia](https://github.com/evnchn-agentic/Project-Cascadia/blob/d48217cf9e77fd46feee04465b2a45e7964a61a6/dts/j33iap.dts#L232-L238) aponta `0x0f101078`, correspondente ao índice 28. O [DTSI do Velliangiri](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/arch/arm/boot/dts/apple/s5l8947x.dtsi#L330-L340) atribui o índice 85. A tabela PMGR lida pela equipe na unidade também sugere 28, mas a conversão da tabela é uma hipótese. Desabilitar o controlador central no perfil mínimo evita essa divergência antes de um ensaio físico. Nos drivers de Ethernet, DWC2, PHY e vídeo examinados, não identifiquei solicitação de canais desse controlador. A alocação de buffers de DMA pelo próprio periférico é outra função.

## 4. O que é possível validar antes do teste físico

1. Conferir a saída final de Kconfig, a árvore efetivamente compilada e os vínculos entre os nós. Confirmar os símbolos ligados em `System.map`. A primeira compilação contém `s5l8947x_init_time`, `apple_s5l_wdt_clocksource_init`, `s5l_usbphy_probe`, `dwc2_driver_probe`, `acm_alloc_instance`, `ecm_alloc_inst`, `cdc_bind`, `s5l_fe_probe`, `apple_pmu_i2c_probe`, `apple_pmu_pwrsw_probe`, `s5l8940x_i2c_probe` e `s5l_probe`.
2. A [VExpress do QEMU](https://www.qemu.org/docs/master/system/arm/vexpress.html) valida a execução ARMv7 e o ambiente de usuário. A bancada virtual da seção 5 exercita a inicialização da máquina S5L, o temporizador e o controlador de interrupções.
3. A prova de inicialização na Apple TV requer uma sessão que possa ser atribuída ao equipamento físico. Para declarar substituição autônoma, repetir uma partida só pela tomada, provar persistência e demonstrar independência de cada componente a remover. Até lá, manter o sistema Apple instalado.

## 5. Bancada virtual de regressão Linux

**O laboratório inicia Linux com o carregador ARM do QEMU. Ele não fornece um método de inicialização para o aparelho.** A máquina foi criada para colocar os drivers publicados sob teste antes de dispor de uma forma de iniciar Linux na placa. As especificações dos dispositivos virtuais derivam dos mesmos drivers que os utilizam. Um teste bem-sucedido comprova a coerência da interação implementada e pode revelar problemas no código Linux. Falta uma referência independente para validar o comportamento elétrico do chip.

O [script de compilação](../fase2/scripts/compilar-emulador.sh) integra a máquina a uma cópia local do QEMU 8.2.2. O [script dos DTBs virtuais](../fase2/scripts/arvore-lab.sh) parte de uma cópia da descrição de placa e limita os periféricos ativos. Cada arquivo tem uma finalidade própria.

| Artefato | Finalidade |
|---|---|
| [s5l8947x-j33iap.dtb](../fase2/saida/j33i/s5l8947x-j33iap.dtb) | Descrição de placa para um eventual ensaio físico. |
| [j33i-lab.dtb](../fase2/saida/virtual/j33i-lab.dtb) | Máquina virtual com console PL011, interrupções, relógios e cache. |
| [j33i-lab-fe.dtb](../fase2/saida/virtual/j33i-lab-fe.dtb) | Máquina virtual com Ethernet interna habilitada, endereço MAC de teste e sem vínculo com o regulador físico. |
| [j33i-lab-wdt.dtb](../fase2/saida/virtual/j33i-lab-wdt.dtb) | Teste de falha de registro do watchdog, restrito ao kernel de bancada com a [instrumentação específica](../fase2/testes/registro-wdt.patch). |

O [modelo inicial](../fase2/emulador/v1/j33i-lab.c) foi preservado antes de incluir Ethernet. A [versão atual](../fase2/emulador/j33i-lab.c) mantém o modo básico como padrão. O QEMU recebe diretamente `-kernel` e `-dtb`. Não há execução de binários da Apple, manipulação do armazenamento da Apple TV ou encaminhamento de dispositivos USB. As fontes de referência são o [carregador ARM do QEMU 8.2.2](https://gitlab.com/qemu-project/qemu/-/blob/v8.2.2/hw/arm/boot.c), o [modelo VExpress](https://gitlab.com/qemu-project/qemu/-/blob/v8.2.2/hw/arm/vexpress.c) e os drivers a seguir.

### 5.1. Versão inicial e suas hipóteses

| Dispositivo virtual | Comportamento relevante | Limite |
|---|---|---|
| Cortex-A9, um núcleo e RAM a partir de `0x80000000` | O kernel reconhece a máquina [S5L8947X](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/arch/arm/mach-apple/s5l8947x.c) pelos identificadores no DT. Foram testadas janelas de 512 e 496 MiB no QTest. A segunda corresponde aos `0x1f000000` bytes do DT Linux. | Sem SMP, migração de estado ou simulação das latências da memória física. |
| [AIC1](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/drivers/irqchip/irq-apple-aic1.c) em `0x3f200000` | 192 linhas, destino CPU0, máscaras, eventos por software, janelas em `+0x2000` e `+0x5000`, evento local de tipo 7 e número 1. Tempo de 64 bits e contagem regressiva de 32 bits a 24 MHz. | O timer recebe prioridade, depois a menor linha externa pendente. A leitura do evento mascara a fonte até o reconhecimento pelo driver. A arbitragem e a entrega de interrupções entre CPUs não foram caracterizadas fisicamente. |
| [WDT](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/arch/arm/mach-apple/wdt-clocksource.c) em `0x3f103020` | Contador gravável de 32 bits, ajuste da origem e reinício por comparação. O contador e o AIC usam o mesmo relógio virtual de 24 MHz. | O segundo comparador não produz ação. O ensaio não detecta deriva entre osciladores reais. |
| [PMGR](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/drivers/clk/clk-s5l8940x-pmgr.c) em `0x3f100000` | O estado solicitado nos quatro bits inferiores de cada uma das 128 portas de relógio aparece imediatamente nos quatro bits seguintes. A PLL informa travamento e o software pode mudar o estado de desempenho. | A CPU virtual não muda de frequência física. Não há regulação de tensão, medição de temperatura, potência ou representação dos osciladores de áudio. |
| [PL310](https://gitlab.com/qemu-project/qemu/-/blob/v8.2.2/hw/misc/arm_l2x0.c) em `0x3e000000` e [PL011](https://gitlab.com/qemu-project/qemu/-/blob/v8.2.2/hw/char/pl011.c) em `0x32500000` | Dispositivos existentes do QEMU. A serial usa a linha externa 21 do AIC e console `ttyAMA0`. | O PL310 é um modelo de registradores. Não verifica coerência de cache sob DMA. A UART Samsung da placa e o cabo de serviço ficam fora deste ensaio. |

No monitor HMP da máquina virtual, `xp /6wx 0x10000010` lê, em ordem, eventos locais do timer, eventos externos, contador WDT, mudanças de portas de relógio, eventos da linha 21 e o evento pendente. Essas leituras não retiram eventos da fila. Os contadores de linha incluem estímulos por software. A escrita de 1 em `0x10000000` pede desligamento ao QEMU para encerrar o QTest. Esses endereços de diagnóstico só existem na bancada.

### 5.2. Ethernet opcional da segunda versão

O [modelo do MAC](../fase2/emulador/s5l-fe-lab.c) e sua [definição de estado](../fase2/emulador/s5l-fe-lab.h) são ativados somente por `-machine j33i-lab,fe-loopback=on`. O contrato segue o [driver s5l_fe](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/drivers/net/ethernet/apple/s5l_fe.c) e o [driver Linux do LAN8742](https://github.com/torvalds/linux/blob/v7.3/drivers/net/phy/smsc.c). Não há interface de rede do host, servidor externo ou dispositivo de rede físico.

* O MAC ocupa `0x3b000000`, usa a porta de relógio 79 e a linha externa 27. O número da IRQ virtual atribuído pelo Linux pode ser diferente de 27.
* O PHY simulado responde a MDIO Clause 22 no endereço 0 com a identificação de teste `0x0007c130`. O parceiro fictício anuncia 10 e 100 Mb/s. O driver seleciona 100 Mb/s com duplex integral. O modelo não mede vazão, sinalização RMII ou negociação elétrica.
* O modelo devolve ao RX o conteúdo escrito pelo TX e acrescenta quatro bytes de FCS Ethernet. O teste trabalha com um quadro de 60 a 1.518 bytes por descritor, sem contar o FCS. Cada consulta de transmissão processa até 128 descritores, em ordem fixa, sem seguir ponteiros fornecidos pelo convidado.
* A validação exige anéis separados, endereços permitidos, capacidade de recepção de 1.536 bytes e intervalos inteiros dentro da RAM virtual. O destino traduzido precisa ser a própria memória da máquina. Os acessos usam o atributo `memory` do QEMU, que restringe a operação a memória comum. Os casos de erro exercitam essas condições no emulador.
* A conclusão da transmissão é síncrona. Não há seleção de tráfego por filtro de endereços, atraso de cabo, perda aleatória, concorrência de múltiplos processadores, controlador externo de DMA, negociação real do PHY ou suporte a ativação remota. O retorno direto permite testar a lógica do driver, mas não prova que o Ethernet funcionará em uma rede real.

O monitor HMP aceita `xp /14wx 0x10000028`. As posições de 32 bits são consecutivas.

| Endereço na bancada | Informação |
|---|---|
| `0x10000028` | Bits 0 a 3 indicam presença, relógio liberado, PHY ativo e MAC com RX e TX habilitados. |
| `0x1000002c` e `0x10000030` | Leituras e escritas MDIO. |
| `0x10000034` e `0x10000038` | Quadros transmitidos e entregues ao RX. |
| `0x1000003c` e `0x10000040` | Falta de descritor RX e transferências recusadas. |
| `0x10000044` e `0x10000048` | Bytes TX e RX, sem FCS. |
| `0x1000004c` e `0x10000050` | Estado global do MAC, depois índices de TX nos 16 bits superiores e RX nos 16 inferiores. |
| `0x10000054`, `0x10000058` e `0x1000005c` | Acessos com relógio fechado, último motivo de recusa e eventos da linha 27. |

### 5.3. Terceira versão, com contabilidade do WDT e perda de notificações

Antes da alteração foram preservados o [modelo de placa v2](../fase2/emulador/v2/j33i-lab.c), o [MAC v2](../fase2/emulador/v2/s5l-fe-lab.c) e seu [cabeçalho](../fase2/emulador/v2/s5l-fe-lab.h). Os três arquivos correspondem aos hashes do QTest de 20:03:21. A propriedade de teste `-machine j33i-lab,fe-loopback=on,fe-lost-irq=on` faz a versão 3 devolver os 127 primeiros descritores e entregar os quadros em RAM sem publicar os bits de conclusão de TX e RX. São as 127 posições utilizáveis pelo driver de um anel de 128. Uma nova consulta sem mais descritores disponíveis não gera outro evento. A partir do quadro 128, as notificações são normais, inclusive após fechar e reabrir o MAC. A opção fica desligada por padrão. É uma falha provocada em bancada. Não há evidência de que o equipamento perca interrupções nesse padrão.

O comando `xp /8wx 0x10000060` do monitor lê os dados seguintes.

| Endereço na bancada | Informação |
|---|---|
| `0x10000060` | Número de gravações em `WDT_CURRENT` desde o último reset da máquina. |
| `0x10000064` e `0x10000068` | Soma de 64 bits dos valores imediatamente anteriores a cada gravação, metade baixa primeiro. |
| `0x1000006c` | Valor corrente de 32 bits do WDT. |
| `0x10000070` | Quantidade de quadros cujas notificações foram intencionalmente suprimidas. |
| `0x10000074` e `0x10000078` | Soma de 64 bits dos valores escritos pelo convidado, metade baixa primeiro. |
| `0x1000007c` | Transbordos naturais de 32 bits do WDT, excluídos os rearmes por software. |

A contagem lógica do modelo em ciclos é `atual + soma_anterior - soma_escrita + transbordos_naturais × 2³²`. A diferença entre duas amostras dividida por 24.000.000 dá a duração em segundos. O cálculo é exato no tempo controlado do QTest. No ensaio Linux, o convidado continua executando durante a leitura dos registradores. Convém comparar com o AIC, o tempo de atividade do Linux e o relógio monotônico do servidor. O AIC e o WDT virtuais compartilham a mesma fonte de tempo. A contagem do emulador e a compensação interna do Linux também não são a mesma medição. A primeira registra os ciclos até a escrita e a segunda usa a leitura anterior à escrita.

## 6. Ensaios da bancada

### 6.1. Protocolo QTest

O [QTest](https://www.qemu.org/docs/master/devel/testing/qtest.html) aciona registradores e controla o tempo virtual. O [script deste projeto](../fase2/testes/qtest.py) usa também QMP para confirmar os motivos de reinício e desligamento. **Nenhum kernel é executado no QTest.** O script confere se a cópia dos fontes na área de compilação corresponde ao código arquivado, registra os hashes do binário e dos fontes e cria um log e um JSON novos a cada execução.

Após [compilar o emulador local](../fase2/scripts/compilar-emulador.sh), executar a partir da raiz do projeto com Python 3.11 ou posterior.

```sh
python3 -B fase2/testes/qtest.py
python3 -B fase2/testes/qtest.py --fe-loopback
python3 -B fase2/testes/qtest.py --fe-loopback --fe-lost-irq
python3 -B fase2/testes/qtest.py --ram-mib 496
python3 -B fase2/testes/qtest.py --ram-mib 496 --fe-loopback
python3 -B fase2/testes/qtest.py --ram-mib 496 --fe-loopback --fe-lost-irq
```

| UTC em 30/12/2026 | Máquina e RAM | Comandos QTest | Verificações aprovadas | Evidência |
|---|---|---:|---:|---|
| 19:59:13 | v1, 512 MiB | 1.299 | 839 | [JSON](../fase2/registros/qtest-20261230T195913225539Z.json) · [log](../fase2/registros/qtest-20261230T195913225539Z.log) |
| 20:03:16 | v2 padrão, 512 MiB | 1.300 | 840 | [JSON](../fase2/registros/qtest-20261230T200316405447Z.json) · [log](../fase2/registros/qtest-20261230T200316405447Z.log) |
| 20:03:16 | v2 Ethernet, 512 MiB | 2.344 | 1.377 | [JSON](../fase2/registros/qtest-20261230T200316572056Z.json) · [log](../fase2/registros/qtest-20261230T200316572056Z.log) |
| 20:03:21 | v2 padrão, 496 MiB | 1.300 | 840 | [JSON](../fase2/registros/qtest-20261230T200321584968Z.json) · [log](../fase2/registros/qtest-20261230T200321584968Z.log) |
| 20:03:21 | v2 Ethernet, 496 MiB | 2.344 | 1.377 | [JSON](../fase2/registros/qtest-20261230T200321769407Z.json) · [log](../fase2/registros/qtest-20261230T200321769407Z.log) |
| 20:07:55 | v3 padrão, 512 MiB | 1.428 | 941 | [JSON](../fase2/registros/qtest-20261230T200755980544Z.json) · [log](../fase2/registros/qtest-20261230T200755980544Z.log) |
| 20:07:56 | v3 Ethernet, 512 MiB | 2.475 | 1.480 | [JSON](../fase2/registros/qtest-20261230T200756155920Z.json) · [log](../fase2/registros/qtest-20261230T200756155920Z.log) |
| 20:07:56 | v3 perda de notificações, 512 MiB | 2.491 | 1.492 | [JSON](../fase2/registros/qtest-20261230T200756390416Z.json) · [log](../fase2/registros/qtest-20261230T200756390416Z.log) |
| 20:07:56 | v3 padrão, 496 MiB | 1.428 | 941 | [JSON](../fase2/registros/qtest-20261230T200756630035Z.json) · [log](../fase2/registros/qtest-20261230T200756630035Z.log) |
| 20:07:56 | v3 Ethernet, 496 MiB | 2.475 | 1.480 | [JSON](../fase2/registros/qtest-20261230T200756803362Z.json) · [log](../fase2/registros/qtest-20261230T200756803362Z.log) |
| 20:07:57 | v3 perda de notificações, 496 MiB | 2.491 | 1.492 | [JSON](../fase2/registros/qtest-20261230T200757038129Z.json) · [log](../fase2/registros/qtest-20261230T200757038129Z.log) |

As contagens medem verificações executadas, incluindo repetições por linha, registrador e quadro. As três versões exercitaram 128 portas de relógio, 192 linhas de interrupção por software, uma interrupção da UART, máscaras e eventos, disparo em 1 ms virtual, passagem do contador por zero após aproximadamente 178,957 s, reinício via WDT e desligamento virtual. A partir da versão 2, o teste padrão também verificou que a extensão de rede estava ausente.

Com a extensão, cada execução comparou 129 quadros recebidos, inclusive FCS, em comprimentos de 60, 256, 257, 1.514 e 1.518 bytes antes do FCS. Houve uma falta de descritor RX deliberada, seguida de retomada. Em seguida, 13 cenários de rejeição de DMA preservaram os descritores e a sentinela observada na memória. Um quadro adicional foi comparado após restaurar os dados válidos. Esses cenários verificam invariantes escolhidas para o modelo e não esgotam todas as combinações de entradas.

Na v3, os testes da opção de perda mostram que nova solicitação TX após 5,1 s virtuais não produz outro aviso quando todos os 127 descritores já foram devolvidos. O quadro seguinte volta a produzir a interrupção esperada. Os seis ensaios v3 verificaram também dois transbordos naturais e seis rearmes de 30 s. Esses rearmes correspondem a 4.320.000.000 ciclos. A comparação das duas somas incluiu valores acima de 32 bits.

### 6.2. Linux ARM executado na máquina virtual

Os [ensaios com kernel](../fase2/testes/maquinas.py) exercitam uma camada adicional. A [partida inicial do perfil j33i](../fase2/registros/boot-j33i-lab-j33i-20261230T195859.307324Z.log) registrou o controlador de 192 linhas, o clocksource `apple-aic1-time`, o clockevent `apple-aic1-timer` e a seleção de três estados de desempenho. O [ensaio USB de bancada](../fase2/registros/boot-j33i-lab-bancada-20261230T200030.268748Z.log) usa o controlador de teste do Linux. A comunicação física com DWC2 e seu PHY segue sem comprovação.

**Correção da interpretação do primeiro ensaio longo.** Na [sessão das 19:58:59](../fase2/registros/boot-j33i-lab-j33i-20261230T195859.308786Z.json), a primeira análise estimou uma volta do contador do WDT em 185 s. Essa inferência a partir de duas pontas foi insuficiente. A [tentativa seguinte](../fase2/registros/boot-j33i-lab-j33i-20261230T200248.137842Z.json) observou seis quedas em 185 s. Interpretá-las como transbordos produziu o resultado incorreto de 1.078,8 s. O [driver da placa](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/arch/arm/mach-apple/wdt-dev.c) arma um prazo de 60 s e o [núcleo watchdog do Linux](https://github.com/torvalds/linux/blob/v7.3/drivers/watchdog/watchdog_dev.c) agenda a manutenção na metade do prazo. Por isso, a v3 distingue rearmes e transbordos.

O [ensaio com a v3 iniciado às 20:07:41](../fase2/registros/boot-j33i-lab-j33i-20261230T200741.518359Z.json) confirmou a causa. A contagem de escritas passou de 2 a 8, com seis rearmes e zero transbordos naturais no intervalo. As 39 amostras passaram por uma segunda conferência da fórmula. O WDT recomposto mediu 185,14746 s, o AIC mediu 185,14717 s e o servidor mediu 185,149 s. Os dois valores de `/proc/uptime` no Linux foram 1,38 e 186,42 s. O tempo consumido pelo controle do ensaio faz os intervalos do monitor e do shell diferirem ligeiramente.

As primeiras execuções da extensão Ethernet com Linux apresentaram uma falha útil. O [primeiro registro](../fase2/registros/boot-j33i-lab-j33i-20261230T200311.387383Z.log) identificou o LAN8742 e o enlace. A [segunda tentativa](../fase2/registros/boot-j33i-lab-j33i-20261230T200320.601735Z.log) confirmou `carrier = 1` e erro de argumento inválido ao consultar `speed` e `duplex`. O [código do sysfs no Linux](https://github.com/torvalds/linux/blob/v7.3/net/core/net-sysfs.c) devolve esse erro quando falta a operação `get_link_ksettings`. O [patch 0102](../fase2/config/0102-estado-phy.patch) liga as consultas às funções existentes da biblioteca de PHY e à leitura de estado da interface.

A [repetição com o perfil j33i](../fase2/registros/boot-j33i-lab-j33i-20261230T200355.704113Z.log) confirmou leitura de velocidade, duplex e reabertura do enlace. No [perfil de bancada](../fase2/registros/boot-j33i-lab-bancada-20261230T200434.536388Z.json), o MAC entregou 1.024 quadros em duas sessões, totalizando 618.560 bytes em cada sentido sem FCS, sem rejeições da DMA virtual. O [console](../fase2/registros/boot-j33i-lab-bancada-20261230T200434.536388Z.log) registrou ainda 17.996 bytes por sentido no ACM e 88 datagramas UDP por sentido no ECM. A Ethernet usa o MAC simulado pelo QEMU. O ACM e o ECM usam `dummy_hcd` do Linux.

### 6.3. Reprodução dos cenários com kernel

Com os dois perfis já compilados e o QEMU local disponível, o conjunto abaixo gera os DTBs de laboratório e executa cada cenário na máquina virtual. Os tempos são reais para o servidor nesta modalidade. O programa distingue perfis por modelo, configuração, versão e marcadores do sistema em RAM. As primeiras versões dos scripts evoluíram durante o diagnóstico. Os resultados históricos acima correspondem aos hashes registrados no JSON de cada execução.

```sh
bash fase2/scripts/arvore-lab.sh
python3 -B fase2/testes/maquinas.py j33i-lab j33i --frequencias --ethernet
python3 -B fase2/testes/maquinas.py j33i-lab bancada --frequencias --ethernet --usb
python3 -B fase2/testes/maquinas.py j33i-lab bancada --ethernet --perder-irq
python3 -B fase2/testes/maquinas.py j33i-lab j33i --wdt --duracao 185
python3 -B fase2/testes/maquinas.py j33i-lab bancada --wdt --falha-wdt --duracao 185
```

### 6.4. Separação entre kernel de placa e kernel de bancada

Às 20:11:46 UTC, a comparação byte a byte confirmou que a imagem, o DTB da J33iAP e a configuração exportados pelos dois perfis correspondiam às respectivas saídas da compilação. Os manifestos [j33i](../fase2/saida/j33i/SHA256SUMS) e [bancada](../fase2/saida/bancada/SHA256SUMS) identificam as imagens pelos prefixos `1182b489` e `87abd23e`. O DTB da placa é comum aos dois perfis. As [três variantes exclusivas do QEMU](../fase2/saida/virtual/SHA256SUMS) têm hashes próprios.

A conferência dos dois `System.map` identificou `s5l_fe_probe`, `s5l_fe_poll`, `s5l_fe_schedule_poll`, `s5l_fe_tx_timeout`, `s5l_fe_ethtool_ops`, `s5l_usbphy_probe`, `aic1_of_init`, `aic1_timer_init`, `s5l8940x_pmgr_gate_set`, `apple_wdt_dev_init`, `apple_wdt_ping`, `apple_s5l_wdt_rebase_and_arm` e `s5l_probe`. Os símbolos dos testes com prefixo `a1469_` e o marcador `WDT_LAB_EBUSY` no binário `vmlinux` só apareceram no perfil de bancada. A presença de um símbolo confirma a ligação da rotina ao kernel. Os registros de execução são a evidência de quais rotinas foram efetivamente exercitadas.

## 7. Revisão de estabilidade do código

* O [patch 0100](../fase2/config/0100-ethernet.patch) mantém o mapeamento RX anterior até conseguir substituí-lo. Em falta de memória, devolve o descritor ao controlador e registra o descarte. A atualização da fila TX e o acesso ao estado compartilhado pelo tratamento de interrupções estão protegidos. O [teste KUnit](../fase2/testes/ethernet-kunit.inc) verifica a troca de buffers e seus caminhos de erro. Ele não comprova a coerência da cache da máquina real.
* O [patch 0101](../fase2/config/0101-phy-usb.patch) informa falhas no mapeamento dos recursos USB presentes no DT. Os relógios e os mapeamentos de inicialização usam a gestão de recursos do dispositivo. O trecho de PCGCCTL dentro da janela DWC2 continua sem uma segunda reserva exclusiva. O [teste do PHY](../fase2/testes/usb-phy-kunit.inc) observa escritas em memória de teste. Ele não confirma a negociação USB nem o valor físico correto de OPHYCLK.
* O [patch 0102](../fase2/config/0102-estado-phy.patch) resolve a ausência das consultas de estado confirmada no ensaio. O modo anunciado pelo simulador permite verificar a leitura pelo Linux. O desempenho da porta real e sua alimentação continuam sem teste.
* A revisão do esgotamento do anel TX apontou que reescrever `DMA_TX_POLL` após um timeout poderia deixar o driver sem colher descritores que a DMA já devolvera. A [execução de controle em Linux](../fase2/registros/boot-j33i-lab-bancada-20261230T200741.066428Z.log) reproduziu essa hipótese com notificações suprimidas. Após 5.004 ms, o driver informava cabeça 127 e cauda 0. O [registro do modelo](../fase2/registros/boot-j33i-lab-bancada-20261230T200741.066428Z.json) mostra 127 quadros TX e RX, nenhuma interrupção da linha 27 e 127 notificações suprimidas. O [patch 0103](../fase2/config/0103-retomada-napi.patch) agenda a coleta pelo NAPI também no timeout, seguindo a [sequência de mascaramento documentada](https://docs.kernel.org/networking/napi.html). Esse diagnóstico trata a situação em que o hardware já concluiu a transferência. Se o controlador mantiver indefinidamente a propriedade dos descritores, esse mecanismo isolado não consegue liberá-los.

O [controle após o patch 0103](../fase2/registros/boot-j33i-lab-bancada-20261230T200825.853366Z.json) repetiu as mesmas 127 notificações suprimidas. O [console do teste](../fase2/registros/boot-j33i-lab-bancada-20261230T200825.853366Z.log) registrou um timeout em 5.004 ms na primeira passagem e nenhum na segunda, após reabertura. Os 1.024 quadros do ensaio voltaram ao programa. O QEMU contou 897 interrupções da linha 27, correspondentes a 1.024 menos as 127 suprimidas. O total de 552.660 bytes por sentido difere do teste anterior porque a rajada usou quadros menores. As três suítes KUnit desse kernel passaram nos 5 casos de Ethernet, 3 do PHY USB e 4 de [seleção de modos de vídeo](../fase2/testes/video-kunit.inc). Este último grupo testa os cálculos de programação, sem um monitor conectado.

### Limites para uso contínuo

Na placa real, verificar a parada completa da DMA antes de liberar os mapeamentos ao fechar a interface. O driver desabilita o mecanismo e lê registradores. O modelo conclui a cópia antes de retornar, de modo que não comprova o esvaziamento de operações assíncronas do chip. É preciso caracterizar o estado de repouso do controlador antes de acrescentar testes de bits de status. A [orientação do Linux sobre drivers de rede](https://docs.kernel.org/networking/driver.html) exige concluir a atividade pendente.

No caminho de erro do watchdog original, o controlador já está armado quando o registro no núcleo pode falhar. Isso pode causar reinício sem manutenção periódica. O [patch 0104](../fase2/config/0104-wdt-registro.patch) desarma o reset e limpa o estado de funcionamento nesse retorno de erro. O [script de compilação](../fase2/scripts/construir.sh) exige manutenção automática pelo núcleo, com `CONFIG_WATCHDOG_HANDLE_BOOT_ENABLED=y` e `CONFIG_WATCHDOG_OPEN_TIMEOUT=0`. O [controle com inicialização normal da placa virtual](../fase2/registros/boot-j33i-lab-j33i-20261230T200947.282056Z.json) passou com a nova imagem. Somente o perfil de bancada pode simular explicitamente um erro de registro.

### Interpretação do ensaio de falha do watchdog

A primeira variante de erro usa a propriedade `laboratorio,simula-falha-wdt` com uma célula de valor 1, no DTB de hash iniciado por `106c8437`. A [implementação de of_property_read_bool](https://github.com/torvalds/linux/blob/v7.3/drivers/of/property.c#L45-L57) emite um aviso quando uma propriedade booleana contém dados e retorna verdadeiro pela presença da propriedade. Esse aviso se limita à representação da opção de teste. O erro de registro `-EBUSY` é a situação provocada pela [instrumentação](../fase2/testes/registro-wdt.patch). A codificação sem a célula foi verificada com o `fdtput` local em uma cópia anônima na memória do servidor. O `fdtget` confirmou a propriedade presente com conteúdo vazio. O arquivo original do ensaio permaneceu intacto nessa verificação.

As duas sessões iniciadas às 20:09:46 UTC passaram. O [console da bancada](../fase2/registros/boot-j33i-lab-bancada-20261230T200946.859159Z.log) registrou o aviso de propriedade booleana, seguido de `WDT_LAB_EBUSY`, retorno `-16` e confirmação da ausência de `/dev/watchdog`. O kernel continuou ativo por mais de três vezes o prazo de 60 s. O [controle normal](../fase2/registros/boot-j33i-lab-j33i-20261230T200946.858502Z.log) confirmou o registro do dispositivo e seu funcionamento periódico.

| Perfil e evidência | Amostras | Rearmes | Transbordos naturais | WDT recomposto | AIC | Servidor |
|---|---:|---:|---:|---:|---:|---:|
| [j33i, registro normal](../fase2/registros/boot-j33i-lab-j33i-20261230T200946.858502Z.json) | 39 | 6 | 0 | 185,08456 s | 185,08393 s | 185,086 s |
| [Bancada, erro simulado](../fase2/registros/boot-j33i-lab-bancada-20261230T200946.859159Z.json) | 61 | 0 | 1 | 185,08548 s | 185,08527 s | 185,087 s |

Uma segunda leitura dos arquivos conferiu os hashes dos dois consoles e recalculou a compensação nas 100 amostras. A diferença entre os casos confirma que o erro de registro percorreu o caminho de desativação na máquina virtual e que a contagem livre permaneceu disponível ao Linux. Esse ensaio encerra a revisão das três versões do modelo. A confirmação no hardware depende de uma forma de inicialização compatível com o requisito de preservar a verificação de assinatura.
