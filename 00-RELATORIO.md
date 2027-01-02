# Apple TV A1469 e Linux ARMv7

**Resultado até 31/12/2026 · O Linux iniciou no emulador. `etasonATV` foi enviado com sucesso, mas o acesso root e a partida física do Linux continuam pendentes.**

## Revisão do objetivo em 01/01/2027

O objetivo vigente é **Linux nativo como único sistema operacional, com boot automático e persistência na NAND, sem execução do XNU na partida final**. A [estratégia de substituição](docs/ESTRATEGIA-SUBSTITUICAO.md) substitui o rumo de retomada, não os registros históricos abaixo.

A cadeia `etasonATV → kloader → wake` depende do XNU em todo cold boot e ficou restrita à contingência de diagnóstico. A linha principal passa a ser `checkm8 → iBSS/iBEC autogo → bundle Linux`, seguida de um novo perfil `j33i-nand`. O mesmo commit do Velliangiri já usado pelo projeto contém suporte de NAND/FTL, UBI e `nandboot` que a revisão anterior não incorporou; ele ainda não foi validado nesta unidade.

O syslog confirma que o `postinstall` executou e terminou com código `100` (`fase5/registros/idevicesyslog-20261231T183323252272Z.log:725`). Na sessão posterior, `--tether-boot` produziu shell root e a sonda comprovou `tfp0` por leitura. Nenhum wake produziu evidência de Linux físico. A contingência `pin`/`stage1` passou nos testes offline com o bundle real, e `PIN_PRONTO` foi observado. A variante HDMI não produziu sinal; os logs em `/tmp` desapareceram na recuperação. `auto-boot=true` foi confirmado posteriormente. Na variante LED, o readback bloqueou o primeiro handoff; as páginas continham o código correto, mas a descoberta da base do XNU passou a falhar depois da escrita. **Em pausa desde 02/01/2027:** o stage1 de 8 KiB está suspenso e a próxima implementação deve caber em 4 KiB e revalidar o mapa do XNU antes do hook. O [diário da sexta fase](docs/DIARIO-6.md) separa essas provas e contém o procedimento de retomada. As [regras do projeto](AGENTS.md) tornam obrigatória a atualização contínua do histórico.

## Registro histórico

Consegui acessar a unidade real, compilar um kernel com suporte experimental à placa, corrigir drivers e executar o Linux ARM até um terminal. Não encontrei uma maneira documentada e reproduzível de a A1469 com o software original entregar o controle a esse kernel mantendo as verificações de assinatura. A instalação física permanece bloqueada antes da primeira instrução do Linux. Não houve restauração, alteração do mecanismo de inicialização nem remoção do sistema da Apple.

## Atualização da fase 3 · Carregador inicial e migração para MacBook

**Executor desta etapa: Kimi K3.1 Pro.** O proprietário autorizou jailbreak e exploração da SecureROM para obter o carregador inicial. Foram 24 tentativas registradas de checkm8 no Linux, com Python 3, C/libusb, gaster e o `pwnedDFU` específico de AppleTV3,2. **Nenhuma produziu `PWND:[checkm8]`; a sonda não executou e o Linux não iniciou fisicamente.** Não houve restore, demote, instalação untethered ou escrita NAND intencional.

**A continuação aconteceu em um MacBook.** A decisão usou IOKit para evitar os problemas observados com libusb. O [diário completo](docs/DIARIO-3.md), o [resumo da fase 3](fase3/README.md) e o [guia macOS](fase3/macos/README.md) registram as tentativas anteriores e a preparação original.

## Atualização da fase 5 · etasonATV enviado; acesso root e wake Linux pendentes

**Executor: Kimi K3.1 Pro.** O proprietário autorizou explicitamente a instalação persistente. O `blackb0x` compilado do commit `444f20dda5287d2f41cc53c0a24d43e8c4f95e8a` enviou iBSS, iBEC, RestoreLogo, ramdisk, DeviceTree e KernelCache da suíte `12H1006`, todos reconhecidos pela unidade. O `bootx` saiu de Recovery e o instalador concluiu sem restore ou demote. O tvOS iniciou em modo normal, mas AFC2/SSH não forneceram acesso root; o `postinstall` não foi lido e o Linux físico não foi tentado. A retomada usará `--tether-boot` diagnóstico antes do `kloader-9f600000`. O [guia da fase 5](fase5/README.md) e o [diário](docs/DIARIO-5.md) registram a cadeia, os hashes e os comandos de retomada.

## Atualização da fase 4 · PWND e execução em SRAM; handoff pendente

**Executor desta etapa: Kimi K3.1 Pro, com registro paralelo e intervenções físicas do proprietário.** Em 31/12/2026, o `blackb0x-pwn` nativo obteve `PWND:[checkm8]` repetidamente no Mac Apple Silicon. A sonda Thumb de 14 bytes foi escrita, relida e executada na unidade, retornando `0xb372c67b` como esperado. Esses dois marcos estão no [diário da quarta rodada](docs/DIARIO-4.md) e nos registros de [PWND](fase4/registros/pwn-blackb0x-20261231T154705.322707Z.log) e [sonda](fase3/registros/probe-20261231T154756.log).

A escrita direta do bundle em `0x8fe00000` falhou porque a **DRAM externa não está inicializada pela SecureROM**. A cadeia passou a usar iBSS/iBEC somente em RAM. A iBSS preparada localmente ficou byte a byte idêntica à referência da CI do Blackb0x. Os **73.728 bytes da iBSS e os 140 bytes do trampoline** foram transportados e relidos corretamente, mas o salto original terminou em soft-DFU. Assim, transporte íntegro não é apresentado como execução da iBSS.

O modo `ibss-memcheck`, executado por **Kimi K3.1 Pro**, comprovou o `memmove` das iBSS `12H1006` e `10B329a`. O reset direto produziu Recovery `05ac:1281` com `SRTG: N/A`; `BLX R5` com os argumentos originais reproduziu soft-DFU. O autor do port Linux documentou uma rota distinta com `etasonATV`, `kloader` e retorno da suspensão, que exige instalação persistente na NAND. **iBSS e iBEC não têm execução confirmada; o Linux físico continua pendente.** Não houve restore, demote, instalação persistente ou escrita intencional na NAND.

O arquivo que interessa para um futuro ensaio é o [pacote de partida de diagnóstico da J33i](fase2/saida/j33i/boot-bundle-s5l8947x-j33iap.bin), que reúne a entrada autorrelocável, o carregador anterior ao Linux, a [zImage](fase2/saida/j33i/zImage) e a [descrição da placa](fase2/saida/j33i/s5l8947x-j33iap.dtb). **Não são um pacote IPSW e não devem ser usados na função Restaurar.** A [configuração do kernel](fase2/saida/j33i/kernel.config) inclui uma raiz temporária em RAM e mantém a NAND fora do teste.

| Pergunta | Resultado e evidência |
|---|---|
| Qual é a unidade? | [Leitura USB](fase2/registros/placa-20261230T213047Z.json) de `AppleTV3,2`, placa `J33iAP`, SoC `s5l8947x`, chip `0x8947`, placa 0. Cortex-A9 de um núcleo, software `8.4.4`, compilação `12H1006`. |
| O que ficou no aparelho? | O sistema Apple e os cinco arquivos comuns copiados na primeira etapa para `/Linux-A1469`. A [releitura completa](fase2/registros/afc-20261230T213048Z.json) conferiu 9.884.830 bytes e os hashes. A versão nova, inclusive o pacote autorrelocável r2, não foi transferida à unidade. |
| O que executou? | [Linux 7.3.11-a1469-r2](fase2/registros/boot-j33i-lab-j33i-20261230T200947.282056Z.log) em Cortex-A9 virtual, com drivers de IRQ, relógio, controle de frequência e Ethernet da família S5L. A mesma imagem abriu [console e SSH por chave](fase2/registros/ssh-local-20261230-201020.txt) em uma segunda placa virtual. |
| É possível usá-la agora como servidor Linux? | A unidade física ainda não executa Linux. A imagem foi feita para diagnosticar em RAM. Não há armazenamento Linux persistente ou partida autônoma comprovada. |
| É impossível sem quebrar a criptografia? | Não há base para afirmar isso. Um componente autorizado pela Apple ou uma política oficial de chaves do proprietário poderia satisfazer a verificação. Não encontrei essa opção para o A5 da A1469. |

## Por que o acesso USB não iniciou o kernel

O pareamento funcionou em modo normal. O Apple File Conduit (AFC) permitiu gravar e reler arquivos dentro da área a que o serviço dá acesso. A presença de um arquivo ali não faz dele o próximo programa que o processador executa. Na tentativa de reinício da primeira etapa, com o cabo ligado, a unidade entrou em recuperação da Apple. Ao religá-la sem o cabo e reconectá-lo após a partida, o sistema Apple voltou a responder. Essa sequência e os testes anteriores, inclusive as falhas de conexão, estão no [diário desde o início](docs/DIARIO.md).

**Para manter a partida normal que funcionou nesta unidade**, ligue a alimentação com o micro-USB fora, espere a luz estabilizar e conecte o cabo de dados depois, se precisar. O modo de recuperação não foi repetido nesta etapa.

O [protocolo de inicialização de Linux em ARM de 32 bits](https://docs.kernel.org/arch/arm/booting.html) pressupõe um programa anterior que prepare a memória, forneça a descrição da placa e inicie o kernel. Na bancada, essa função é do QEMU. Na unidade física, o firmware inicial precisa aceitar o componente que faz esse trabalho. A compilação, por si, não concede essa autorização.

## O que outras pessoas conseguiram

- Harishankar N. publicou [Velliangiri e a árvore da J33i](https://github.com/codetiger/velliangiri/tree/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d). Usei essa revisão como base dos drivers. Em [resposta de 22/11/2026](https://github.com/codetiger/velliangiri/issues/1#issuecomment-7075212975), o mantenedor confirmou a ausência do carregador inicial publicável. A consulta repetida encontrou a mesma resposta.
- A equipe do [ramo J33i do Project Cascadia](https://github.com/evnchn-agentic/Project-Cascadia/tree/d48217cf9e77fd46feee04465b2a45e7964a61a6) relata Linux nativo em uma unidade preparada. O [ensaio com raiz NFS](https://github.com/evnchn-agentic/Project-Cascadia/commit/2f28776ca47d6b9e856138e59e88497b06db4838) é relevante para o objetivo de servidor, pois permite manter os arquivos em outro computador depois que o kernel está ativo. O relato não fornece uma transição autorizada a partir do estado desta unidade.
- A [pesquisa original](docs/PESQUISA.md) separa relatos de demonstração, código de drivers, armazenamento, outras gerações e desempenho de vídeo. A [revisão de código](docs/REVISAO-LINUX.md) compara o Linux oficial, o port e as observações físicas.

## Alternativas que preservam a verificação

| Via pesquisada | Conclusão |
|---|---|
| Atualização, recuperação ou Configurator | Nos [quatro catálogos e guias verificados](docs/VIAS-OFICIAIS.md), as 12 entradas do catálogo geral MESU para esta revisão levam à compilação já instalada. A existência de um registro de catálogo não comprova a autorização vigente de uma restauração. O [Configurator](https://support.apple.com/pt-br/guide/apple-configurator-mac/cadbf9a73b/mac) limita a terceira geração a perfis. |
| Escolha de outro sistema pelo proprietário | A Apple documenta políticas de inicialização para determinados Macs. Não identifiquei equivalente aplicável à A1469, nem um kernel Linux autorizado para esta combinação de chip e placa. A propriedade do hardware e a autorização criptográfica de um programa são questões distintas. |
| Outro carregador, pendrive, Ethernet ou raiz remota | A [porta é de serviço](https://support.apple.com/pt-br/112429). Não encontrei seletor oficial de mídia externa ou rede nesta revisão. O [levantamento de código](fase2/registros/compatibilidade-github.json) em Linux, U-Boot, barebox, coreboot, EDK II Platforms e iPXE retornou zero correspondências para `s5l8947x`, `J33iAP` e `AppleTV3,2` nos ramos padrão indexados. Os três resultados de `A1469` eram dois arquivos de microcódigo x86 e dados de teste. Termos de controle deram respostas nos seis repositórios. É uma busca limitada pelos nomes e pela indexação. |
| Linux dentro de um aplicativo | A [Apple confirma a ausência da App Store](https://support.apple.com/pt-br/102348) nessa geração. A [verificação complementar](docs/ALTERNATIVAS.md) não identificou uma VM ou um interpretador compatível instalável por um canal autorizado. |
| Reutilização como receptor | Há [suporte histórico a AirPlay específico da A1469](https://cdsassets.apple.com/live/6GJYWVAV/user/ma1704_macbook_retina_12_inch_early2015_essentials.pdf#page=26). Um cliente compatível pode enviar conteúdo, mantendo os serviços Linux no servidor. A reprodução na TV e a compatibilidade atual do remetente não foram ensaiadas. |

## Kernel e verificações de hardware

| Perfil | Arquivo e tamanho | SHA-256 |
|---|---|---|
| Candidato em RAM para a placa | [7.3.11-a1469-r2](fase2/saida/j33i/zImage) · 4.585.832 bytes | `1182b489c80ccebeca81f2724ca655b35688dd7e76cbdedf623f3716e58ec9d8` |
| Pacote autorrelocável da mesma compilação | [boot-bundle-s5l8947x-j33iap.bin](fase2/saida/j33i/boot-bundle-s5l8947x-j33iap.bin) · 4.630.176 bytes | `027ef53e6c4f18bfd6b955b0b1579e5718eec70be5936fe949c962017f3d922a` |
| Bancada exclusiva de QEMU | [7.3.11-a1469-lab](fase2/saida/bancada/zImage) · 4.642.544 bytes | `87abd23ef634051e18981b168de1f0a4a90b44d428a2f9c83bd384802a9be5ca` |
| Árvore destinada à placa | [s5l8947x-j33iap.dtb](fase2/saida/j33i/s5l8947x-j33iap.dtb) | `f937b2bbed5bc5a6492187c080d43e00bbac84903109afdd6d6aec0169441fb1` |

O perfil da placa ficou 328.136 bytes menor que a primeira versão. Os [registros de compilação da placa](fase2/registros/build-j33i-20261230T200919Z.log) e [da bancada](fase2/registros/build-bancada-20261230T200919Z.log) identificam o commit, a base Linux e os componentes conferidos.

A [comparação automática com o aparelho](fase2/scripts/conferir-placa.py) conferiu o início e o tamanho da primeira faixa de 15 blocos e as listas de interrupções de 12 deles. Os 17 índices de relógios são consistentes com uma hipótese sobre a tabela PMGR dessa versão. A comparação não comprova que todos os sinais e clocks estejam ativos. O PHY Ethernet se identifica como SMSC8742 e a árvore adota RMII. O endereço MDIO e a polaridade do reset ainda precisam de confirmação elétrica. Os valores de ajuste USB lidos coincidem com os do port. O seletor de referência de entrada foi preservado.

As duas faixas RGBOUT e nove subfaixas HDMI observadas cabem nas janelas descritas pelo Linux. A Apple lista também a interrupção 45. O port lista 44, 46 e 47 e usa um temporizador associado ao contador de quadros para sincronização. Não atribuí uma função à linha 45 sem confirmação. O [driver consultado](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/drivers/gpu/drm/s5l8947x/s5l8947x_drm.c) aceita 1280×720 a 60 Hz com intervalos reduzidos e relógio de 64,109 MHz. A configuração conservadora de 65 MHz rejeita os modos de 74,25 MHz testados. Esse é um resultado da lógica do driver. Imagem HDMI, EDID e decodificação de vídeo na sua TV permanecem sem validação.

## O que os testes demonstraram

A máquina [j33i-lab](fase2/emulador/j33i-lab.c) representa parte do hardware para executar o código Linux. O modelo deriva dos mesmos drivers que verifica. Pode detectar falhas de lógica e divergências entre componentes, mas pode compartilhar hipóteses incorretas com o driver. A UART de console PL011 é um instrumento do emulador. Não há firmware Apple, NAND, conexão ao USB físico ou acesso à LAN no modelo.

| Ensaio | Resultado |
|---|---|
| Qualidade da compilação | [Oito unidades por perfil compiladas com W=1](fase2/registros/avisos-20261230T201126Z.log) e [seis diffs revisados por checkpatch](fase2/registros/estilo-kernel-02.log). |
| Linux e placa parcial | AIC1, relógio, temporizador, watchdog e três estados de frequência foram exercitados. Os valores de 212,5, 425 e 850 MHz são estados reportados pelo driver. O emulador não mede o desempenho físico. |
| Cadeia anterior ao kernel | O [ensaio pela entrada autorrelocável](fase2/registros/boot-j33i-lab-j33i-20261230T213936.441434Z.log) carregou o pacote em `0x8fe00000`, executou a cópia para `0x80000000`, passou pelo carregador e abriu o console da mesma zImage r2 em 2,304 s. O [relatório](fase2/registros/boot-j33i-lab-j33i-20261230T213936.441434Z.json) vincula os hashes do pacote físico, da variante de laboratório, da zImage e do DTB. A variante de laboratório omite apenas o HDMI anterior ao kernel, pois esse bloco não é modelado. |
| Lógica dos drivers | [12 casos KUnit](fase2/registros/boot-j33i-lab-bancada-20261230T200956.331534Z.log) aprovados, dos quais cinco de Ethernet, três de PHY USB e quatro de vídeo. O perfil de placa não inclui esses testes. |
| Ethernet interna | [Teste normal](fase2/registros/boot-j33i-lab-bancada-20261230T200956.331534Z.json) com 1.024 quadros enviados e recebidos, 618.560 bytes em cada sentido, reabertura da interface e 16 tamanhos. O MAC virtual não tem conexão à rede externa. |
| Perda simulada de notificações | [Antes da correção](fase2/registros/boot-j33i-lab-bancada-20261230T200741.066428Z.log), a fila travou. [Depois](fase2/registros/boot-j33i-lab-bancada-20261230T201006.185790Z.json), 127 notificações foram suprimidas, o driver recuperou os descritores após o timeout esperado e completou 1.024 quadros com 897 notificações. |
| USB serial e rede | [Teste no segundo modelo ARM](fase2/registros/boot-vexpress-a9-bancada-20261230T201027.342909Z.log) com controladora USB simulada. Por sentido, foram 44 transferências seriais com 17.996 bytes e 88 datagramas UDP com 35.992 bytes em duas redes isoladas dentro da VM. O cabo físico e o controlador DWC2 real exigem teste posterior. |
| Temporização sob Linux | A [medição de 185 s](fase2/registros/boot-j33i-lab-j33i-20261230T200946.858502Z.json) mostrou seis rearmes de 30 s, sem perda de continuidade. [Induzir falha de registro](fase2/registros/boot-j33i-lab-bancada-20261230T201405.261073Z.json) deixou o watchdog desarmado. O Linux atravessou uma volta natural do contador de 32 bits sem reiniciar. |
| Modelo sem Linux | O [QTest com supressão de notificações](fase2/registros/qtest-20261230T200757038129Z.json) verificou também os limites de memória, descritores, interrupções e o reset virtual. Os resultados das versões anteriores e dos controles estão na [revisão técnica](docs/REVISAO-LINUX.md). |

A [primeira tentativa da cadeia nova](fase2/registros/boot-j33i-lab-j33i-20261230T213231.754374Z.json) foi preservada. O atalho `-kernel` do QEMU colocou o pacote em `0x80010000`, dentro da área de destino da autocópia, e a entrada perdeu suas próprias instruções antes do salto. O teste corrigido usa o endereço alto previsto para a carga externa. Isso foi uma falha do método de emulação, não uma rejeição observada na Apple TV.

**Reprodutibilidade.** Na [reconstrução mais recente em diretórios vazios](fase2/registros/reproducao-20261230T213518Z.log), os 15 arquivos das duas compilações, do pacote de partida e das árvores virtuais coincidiram byte a byte. O [emulador recompilado do tarball](fase2/registros/emulador-limpo-20261230T201448Z.log) passou pelas [1.492 verificações com a falha de notificação](fase2/registros/emulador-limpo-20261230T201448Z-qtest-20261230T201851290548Z.json). Foram 28 partidas registradas pelo executor de Linux, das quais cinco falharam durante o desenvolvimento. O [verificador](fase2/testes/verificar.py) exige resultados positivos para os oito cenários que correspondem às imagens e aos DTBs finais, inclusive a cadeia autorrelocável. A autenticação SSH foi testada à parte.

O [diário da segunda etapa](docs/DIARIO-2.md) mantém os erros anteriores, a medição inicial incorreta do contador e os motivos de cada alteração. Os [procedimentos de reprodução](fase2/README.md) explicam a separação dos perfis, as chaves de diagnóstico e a validação independente.

## Condições para avançar no aparelho

1. **Confirmar a transição da SecureROM explorada para a iBSS.** A fase 4 obteve execução volátil própria em SRAM, mas a iBSS ainda não assumiu. É preciso validar o `memmove`, o reset vector e a identidade USB resultante, depois inicializar a DRAM por iBSS/iBEC sem gravar o armazenamento.
2. **Comprovar o primeiro boot real em RAM.** Registrar o console físico, a versão do Linux, o modelo reportado, a RAM utilizável e o funcionamento das interrupções e temporizadores. Verificar que os diagnósticos vêm da unidade real. Não apagar o software da Apple durante esse ensaio.
3. **Avaliar o uso como servidor.** Validar temperatura, rede de 100 Mb/s, estabilidade durante horas, reinício e recuperação após perda de energia. Testar armazenamento remoto ou local somente depois da partida. O perfil atual não monta a NAND, não habilita raiz NFS e não abre um serviço de administração na Ethernet física. A console local USB de diagnóstico é privilegiada e pressupõe acesso físico confiável.
4. **Avaliar um TV box.** Medir vídeo, áudio, controle remoto e decodificação no aparelho. O perfil atual não oferece uma central multimídia pronta. O primeiro alvo prático, se a partida for viabilizada, é um serviço leve por Ethernet.
5. **Substituir o sistema apenas com êxito comprovado.** Exigir partida autônoma a frio, sistema de arquivos persistente funcional, recuperação testada e estabilidade. Se o novo caminho depender de algum componente da Apple, removê-lo pode impedir a partida. Nenhuma dessas condições de remoção foi atingida.

A [entrega inicial](README.md) e os seus registros foram preservados. A conferência local da etapa nova pode ser feita com `python3 fase2/testes/verificar.py`, sem conexão com a Apple TV.
