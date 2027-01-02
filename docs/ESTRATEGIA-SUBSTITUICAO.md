# Estratégia para substituir o sistema Apple por Linux

**Revisão de 01/01/2027.** Esta é a estratégia vigente para os próximos trabalhos. Ela reorienta a retomada descrita na fase 5 e não relata um boot Linux novo no aparelho.

**Execução posterior e pausa em 02/01/2027:** a contingência `--tether-boot` produziu root e `tfp0`. Nenhum wake produziu evidência de Linux. `pin`/`stage1` foram aprovados nos testes offline e `PIN_PRONTO` foi observado. A variante HDMI não gerou sinal; a variante LED de 8 KiB teve o handoff bloqueado pelo readback e coincidiu com falha posterior na enumeração do mapa do XNU. Ela está suspensa até existir uma variante de no máximo 4 KiB com revalidação do mapa. O estado comprovado e a retomada estão no [diário da sexta fase](DIARIO-6.md), atualizado continuamente conforme as [regras do projeto](../AGENTS.md).

## 1. Objetivo e aceite

O objetivo é executar **Linux nativo como o único sistema operacional da Apple TV A1469**, com partida automática e armazenamento persistente na NAND.

O resultado final deve satisfazer todos estes pontos:

1. após remover e recolocar somente a alimentação, o aparelho chega a uma sessão Linux sem comando manual e sem um Mac;
2. `uname`, o modelo da árvore de dispositivos e os logs comprovam Linux executando na unidade física, não em QEMU;
3. XNU e o userland do sistema Apple não executam em nenhuma etapa da partida final;
4. kernel, raiz e configuração permanecem após pelo menos dois ciclos de energia;
5. uma atualização interrompida não destrói simultaneamente os dois caminhos de boot;
6. há recuperação ensaiada para uma imagem inválida e para o retorno do sistema Apple;
7. se um assistente externo for escolhido, sua presença e sua função são declaradas e ele repete a partida sem um computador de desenvolvimento.

“Linux-only” neste documento descreve o sistema operacional. A SecureROM imutável, chaves de fábrica, identidade da placa e firmware de periféricos extraído antes da remoção do sistema Apple continuam sendo insumos de hardware. Um microcontrolador auxiliar, quando usado, executa firmware bare-metal e não hospeda uma segunda distribuição Linux.

## 2. Veredito sobre a estratégia anterior

A estratégia anterior **não leva, por si só, ao objetivo redefinido**. Ela produziu bons insumos de kernel, drivers, exploit e diagnóstico, mas a cadeia planejada na fase 5 termina em uma dependência permanente do sistema Apple:

```text
SecureROM → LLB → iBoot → XNU → etasonATV/tfp0 → kloader → wake → Linux
```

O `kloader` precisa do XNU vivo e de `task_for_pid(0)`. Apagar o sistema Apple elimina essa forma de entrega. Mesmo automatizada, essa arquitetura continuaria executando o sistema Apple em todo cold boot.

A prioridade `--tether-boot → root → kloader` agora fica rebaixada a **contingência para obter a primeira evidência Linux física**. A linha principal passa a ser o boot direto, sem XNU:

```text
checkm8 → iBSS → iBEC autogo → bundle Linux em RAM
```

O instalador Blackb0x já avançou por iBSS/iBEC e chegou ao `bootx` do XNU nesta unidade. As falhas dos handoffs manuais das fases 3/4 não devem ser generalizadas para essa cadeia funcional. Há localmente o `blackb0x-ibss`, que usa o `dfu_boot()` específico do CPID `0x8947`, e uma iBEC `autogo` preparada para saltar ao payload ao fim da transferência.

## 3. Correções à pesquisa e ao estado registrado

### 3.1. A NAND já tem uma base publicada específica para esta placa

O commit do Velliangiri já fixado pelo projeto, [`51f7780`](https://github.com/codetiger/velliangiri/tree/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d), contém trabalho que a pesquisa anterior não incorporou:

- driver FMI e FTL com leitura e escrita;
- acesso ao keybag, volumes `System` e `Data` e HFS+;
- modo SLC da área de dados;
- loader `nandboot` de aproximadamente 7,7 KiB;
- manifesto A/B, partições UBI e ferramentas de migração/restauração.

O [mapa de drivers](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/docs/drivers-and-porting.md) e a [especificação NAND/FTL/criptografia](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/docs/nand-fmi-and-crypto.md) são a referência principal para a nova fase. O perfil local atual proíbe deliberadamente MTD, CDMA, HFS+ e armazenamento em `fase2/scripts/construir.sh:81-92`; portanto, o bundle atual não pode executar essa migração sem um perfil novo.

A existência desse código não comprova a migração completa nesta unidade. Os commits [`9baa04f`](https://github.com/codetiger/velliangiri/commit/9baa04f927e1844b5ab6c64e3b8170eec2c61901) e [`51713e1`](https://github.com/codetiger/velliangiri/commit/51713e1777e7e764ccf92b7cbb16f2dbc42f4d53) introduzem e corrigem a arquitetura, mas não publicam uma aceitação Linux-only completa.

### 3.2. “Sem cabo depois” não significa “sem sistema Apple no boot”

Duas demonstrações importantes continuam dependendo do XNU na transição:

- o [relato do Velliangiri](https://github.com/codetiger/blog/blob/abd7fe5cd9a27fcbdaa8dc1f074dd7cddd53c415/src/content/posts/booting-mainline-linux-on-a-13-year-old-apple-tv-3.mdx) usa etasonATV, `tfp0`, `pin`, `kloader`, `stage1` e wake, com SSH em 3 min 38 s;
- o [Cascadia J33i](https://github.com/evnchn-agentic/Project-Cascadia/blob/d48217cf9e77fd46feee04465b2a45e7964a61a6/tools/atv-fsboot.sh) usa `kloader → iBEC/iBoot em RAM → /linux.kc`, carregado da NAND, sem host USB depois da transição.

O Cascadia principal também evoluiu: no iPad mini 1 há volume ext4 persistente e partida por um [aplicativo no iOS](https://github.com/rzxvx/Project-Cascadia/tree/main/devices/a5). É uma referência útil de FTL e instalação, mas o aplicativo ainda executa `kloader` no sistema Apple e requer uma ação nele. Não atende à substituição estrita.

### 3.3. O postinstall executou, mas falhou

O syslog local registra o término de `xyz.regulad.blackb0x.postinstall` com código `100` em `fase5/registros/idevicesyslog-20261231T183323252272Z.log:725`. O `sshd` chegou a ser iniciado, mas não completou banner/autenticação (`:696-702`). Isso substitui a descrição anterior de “postinstall não foi lido”. Na sessão posterior, root e `tfp0` foram comprovados, e a leitura do log associou o código `100` à ausência de candidato para `diskdev-cmds`. O wake continua sem evidência de execução do Linux.

### 3.4. Não foi encontrada uma solução pública completa

Nas pesquisas em GitHub, blogs, documentação, comunidades e YouTube, não apareceu uma demonstração reproduzível de A1469 que una, ao mesmo tempo, cold boot, Linux-only e raiz persistente sem o sistema Apple. Os resultados de vídeo encontrados foram principalmente Apple TV de primeira geração, jailbreak e demonstrações que preservam o sistema Apple na transição. Isso delimita o que foi encontrado; não prova impossibilidade.

## 4. Rotas comparadas

| Rota | Cold boot sem XNU | Linux na NAND | Dependência final | Avaliação |
|---|---|---|---|---|
| etasonATV + `kloader` automático | Não | Pode | XNU/userland Apple em toda partida | Somente diagnóstico ou demonstração; não atende ao objetivo |
| Exploit persistente de LLB/iBoot | Sim | Sim | Novo loader próprio | Melhor forma independente, mas exige vulnerabilidade e porte ainda inexistentes |
| `De Rebus Antiquis` em iBoot antigo | Sim | Sim | iBoot iOS 6/7 vulnerável e HFS preparado | Não é aplicável prontamente: builds vulneráveis não estão assinados e não há SHSH desta unidade |
| DFU + assistente externo + `nandboot` | Sim | Sim | Arduino/Pico/Raspberry Pi ou outro injetor | Rota concreta de engenharia; requer porte para CPID `0x8947` e validação da cadeia |
| DFU sempre presente por invalidação do primeiro estágio | Sim | Sim | Injetor externo e boot blocks alterados | Só na etapa final, com backup e restauração física comprovados |
| QEMU, VM ou Linux em aplicativo | Não se aplica | Não se aplica | Hospedeiro | Fora do objetivo |

A consulta ao [catálogo IPSW](https://api.ipsw.me/v4/device/AppleTV3,2?type=ipsw) indicou `12H1006` e `12H606` assinados. `De Rebus Antiquis` foi corrigido no iOS 8, enquanto as versões vulneráveis de iOS 6/7 estão sem assinatura nesse catálogo. O exploit A5 anunciado pelo iH8sn0w em 2014 não teve código público localizado. Assim, a busca por um novo exploit persistente continua aberta, mas não deve bloquear os marcos verificáveis das demais rotas.

## 5. Estratégia recomendada

A estratégia tem duas frentes de **engenharia**, não dois sistemas:

- **linha principal verificável:** boot direto → NAND Linux-only → automação;
- **pesquisa de independência:** procurar uma forma persistente de executar o loader sem DFU nem assistente externo. Se for encontrada, ela substitui somente a etapa de entrega, preservando kernel, raiz, manifesto e recuperação já validados.

### Etapa 0 — Tornar a evidência e o build reproduzíveis

1. Preservar os artefatos atuais e os logs históricos.
2. Restabelecer os fontes e a toolchain ausentes em `.trabalho`, sem alterar o aparelho.
3. Fixar Velliangiri em `51f7780` e registrar as diferenças locais de drivers e configuração.
4. Executar os testes offline existentes e documentar que eles não validam hardware.

**Gate:** build reproduzível e hashes registrados antes de criar novos payloads.

### Etapa 1 — Primeiro Linux físico sem XNU e sem escrita na NAND

Montar um executor que reutilize a cadeia comprovada do Blackb0x, em vez de continuar primeiro pelo `postinstall`:

```text
blackb0x-pwn → blackb0x-ibss/dfu_boot → iBSS
             → iBEC.autogo.dfu → boot-bundle em RAM
```

1. Conferir identidade USB e SRTG após cada handoff.
2. Enviar o bundle somente após iBSS, iBEC e DRAM estarem ativas.
3. Capturar console e provar `uname`, modelo J33i, RAM, interrupções, temporizador e Ethernet física.
4. Reiniciar e comprovar que nada foi alterado na NAND.

**Gate:** uma sessão Linux física com hash do bundle, sem XNU e sem escrita persistente.

**Contingência:** se essa cadeia falhar, fazer uma única campanha curta de `--tether-boot`, coletar os logs do código `100`, comprovar root/`tfp0` e tentar o wake em RAM. Seu resultado será rotulado “Linux físico via bootstrap XNU” e não será usado como prova de substituição.

### Etapa 2 — Perfil `j33i-nand` e validação somente de leitura

Criar um perfil separado do `j33i` de diagnóstico, incorporando o suporte já publicado no mesmo commit do Velliangiri e rebaseando os patches locais:

- FMI, CDMA, AES/SHA, MTD e FTL;
- HFS+ e descriptografia necessária para extrair firmware e dados;
- Ethernet física e SSH com identidade persistente;
- watchdog, recuperação de erros e logging de cada acesso.

Primeiro montar `System` e `Data` apenas para leitura, comparar identidade, espaço e amostras com os dados obtidos via AFC e extrair cópias dos firmwares necessários. Não habilitar escrita antes de verificar a geometria e a ausência de outro consumidor da FMI.

**Gate:** leituras reproduzíveis, firmwares extraídos e nenhuma alteração detectada no sistema Apple.

### Etapa 3 — Provar restauração e atualização antes da migração

Usar somente blocos de teste recuperáveis, nunca o bloco `0` nem os blocos reservados `1048..1063` de cada CAU:

1. fazer backup lógico e raw com manifesto de hashes;
2. implementar e ensaiar a restauração pela Ethernet, incluindo dados e OOB;
3. apagar e restaurar uma pequena janela de teste e remontar `System`/`Data`;
4. validar SLC, UBI/fastmap, UBIFS, leitura após power cycle e blocos com falha;
5. testar `nandboot` lendo kernel e DTB dessa janela, com fallback de CRC;
6. interromper atualizações em pontos controlados e comprovar que o slot anterior continua iniciando.

O [plano de boot do Velliangiri](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/docs/boot-sequence-improvement.md) é a arquitetura de referência, mas os scripts precisam de revisão antes de uso. Em particular, `nandboot-install.sh` apaga as duas cópias do manifesto na mesma chamada (`flash_erase "$BOOT_MTD" 0 2`). Isso não satisfaz o requisito de atualização segura contra queda de energia. A implementação local deve gravar e verificar uma cópia por vez, verificar também DTBs e manifestos e orquestrar explicitamente a instalação dos slots raw, que `nand-migrate.sh` sozinho não conclui.

**Gate destrutivo:** restauração integral ensaiada, fallback A/B comprovado e nenhuma operação pendente que apague as duas cópias de segurança ao mesmo tempo.

### Etapa 4 — Instalar Linux como único sistema na área de dados

Somente após o gate anterior:

1. preservar firmwares, chaves de fábrica e identidade necessários;
2. migrar a área de dados para o layout SLC/UBI revisado;
3. instalar kernel e raiz A/B, firmware e estado persistente;
4. ler tudo de volta e comparar hashes;
5. iniciar via `nandboot` sem kernelcache, ramdisk, rootfs ou userland Apple;
6. validar SSH, configuração persistente, desligamento e recuperação após perda de energia.

A raiz final fica na própria Apple TV. NFS pode continuar como ferramenta de diagnóstico, mas não como dependência do resultado final.

**Gate:** Linux completo na NAND, sem qualquer arquivo de sistema Apple necessário em runtime e sem XNU na partida.

### Etapa 5A — Automação independente de assistente, se houver exploit persistente

Pesquisar em paralelo uma vulnerabilidade persistente em LLB/iBoot ou outra forma de executar `nandboot` diretamente após reset. Um candidato só passa quando:

- sobrevive a um cold boot sem USB;
- não chama XNU nem `kloader`;
- lê o slot Linux da NAND sem comandos manuais;
- tem recuperação para a falha do payload.

DRA e exploits privados não contam como candidatos disponíveis até que assinatura, compatibilidade e execução na J33iAP sejam demonstradas.

### Etapa 5B — Automação com Arduino/Pico/Raspberry Pi, como opção disponível

A arquitetura assistida proposta é:

```text
energia → DFU automático → checkm8 0x8947 → iBSS/autogo
        → nandboot → manifesto A/B → Linux na NAND
```

Há duas maneiras de obter DFU:

- **durante desenvolvimento:** sequência infravermelha controlada pelo assistente, preservando o bloco `0`;
- **para garantir Linux-only na instalação final, se necessário:** invalidar somente a página do primeiro estágio que força DFU, depois de backup e restauração física comprovados. Essa operação fica proibida antes dos gates das etapas 3 e 4.

O [relato do autor do port](https://github.com/codetiger/blog/blob/abd7fe5cd9a27fcbdaa8dc1f074dd7cddd53c415/src/content/posts/booting-mainline-linux-on-a-13-year-old-apple-tv-3.mdx) descreve microcontrolador com checkm8-a5 e emissor IR como opção funcional em sua bancada. Ainda é preciso implementar a variante desta unidade.

Os artefatos públicos [`checkm8-a5-pico`](https://github.com/prosch88/checkm8-a5-pico) contêm apenas UF2 para `8940`, `8942` e `8945`; o [Arduino checkm8-a5](https://github.com/LukeZGD/checkm8-a5) também não oferece uma seleção `8947`. Portanto, **não há firmware pronto para gravar e presumir funcionamento**. O porte pode aproveitar o `blackb0x-pwn` já comprovado, o [`checkm8_bootkit`](https://github.com/NyanSatan/checkm8_bootkit), que declara suporte ao S5L8947X, e o [`obscurantistic_checkm8`](https://github.com/NyanSatan/obscurantistic_checkm8), escrito especificamente para esse SoC.

Ordem de preferência para a implementação auxiliar:

1. RP2040/Pico ou Arduino com USB host adequado e firmware bare-metal;
2. outro Raspberry Pi como controlador de bancada e para prototipar o protocolo;
3. Raspberry Pi como injetor permanente somente se a sequência for estável e a dependência for aceita explicitamente no registro final.

**Gate:** 20 partidas seguidas sem Mac nem ação manual, com o assistente escolhido, seguidas de dois testes de persistência e um teste de recuperação de slot inválido.

## 6. Simulações de falha que a implementação deve cobrir

| Cenário | Comportamento exigido |
|---|---|
| Boot normal assistido | DFU e entrega ocorrem sem XNU; `nandboot` valida manifesto, kernel e DTB e entra no slot ativo |
| Assistente ausente na variante 5B | O aparelho permanece em DFU; a dependência é visível e documentada, sem boot parcial do sistema Apple |
| Kernel ou DTB do slot ativo corrompido | CRC falha e o loader tenta o outro slot com o DTB correspondente |
| Queda de energia durante atualização | Somente o slot inativo e uma cópia do manifesto podem estar incompletos; o caminho anterior permanece íntegro |
| As duas imagens inválidas | O loader entra em recuperação/DFU; nenhum loop apaga ou regrava a NAND |
| Perda de energia durante a migração | A restauração física já ensaiada recupera os dados; a migração só recomeça após nova verificação de hashes |
| Exploit independente descoberto depois | A etapa de entrega é substituída sem refazer rootfs, UBI, A/B ou o instalador |

## 7. Decisão imediata

**Não retomar pela instalação de mais pacotes no sistema Apple.** O próximo marco deve ser a execução direta do bundle em RAM por iBSS/iBEC, seguida do perfil de leitura da NAND. O `kloader` fica restrito à contingência de diagnóstico.

**Estado de pausa em 02/01/2027:** a contingência não alcançou o stage1 com a variante LED de 8 KiB. Como a enumeração do mapa do XNU falhou depois da escrita, esse artefato está suspenso. Se a contingência for retomada, primeiro implementar um flat de no máximo 4 KiB, remover a inicialização HDMI duplicada e exigir nova descoberta da mesma base do XNU depois do readback, antes do hook. Isso é diagnóstico para obter o primeiro Linux físico; não muda o gate de que a substituição final precisa independir do XNU.

A remoção do sistema Apple só será autorizada operacionalmente quando o Linux já estiver iniciando da NAND, a recuperação tiver sido ensaiada e a atualização A/B tiver demonstrado resistência a interrupções. A automação independente continua sendo pesquisada; Arduino/Pico/Raspberry Pi permanece como opção válida para fechar a mesma arquitetura sem depender de um novo exploit.

## Fontes principais

- [Velliangiri no commit fixado](https://github.com/codetiger/velliangiri/tree/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d)
- [Arquitetura NAND/UBI do Velliangiri](https://github.com/codetiger/velliangiri/blob/51f77800ea6fd95b73cbbbc7d991b56fb1d2bc4d/docs/boot-sequence-improvement.md)
- [Relato de cold boot com XNU como bootstrap](https://github.com/codetiger/blog/blob/abd7fe5cd9a27fcbdaa8dc1f074dd7cddd53c415/src/content/posts/booting-mainline-linux-on-a-13-year-old-apple-tv-3.mdx)
- [Cascadia J33i: cadeia `/linux.kc`](https://github.com/evnchn-agentic/Project-Cascadia/blob/d48217cf9e77fd46feee04465b2a45e7964a61a6/tools/atv-fsboot.sh)
- [Cascadia principal: armazenamento e partida pelo iOS](https://github.com/rzxvx/Project-Cascadia/tree/main/devices/a5)
- [De Rebus Antiquis](https://theapplewiki.com/wiki/De_Rebus_Antiquis)
- [checkm8_bootkit](https://github.com/NyanSatan/checkm8_bootkit)
- [Guia de checkm8-a5 para microcontroladores](https://github.com/LukeZGD/Legacy-iOS-Kit/wiki/checkm8-a5)
- [Matriz do Orchard](https://github.com/OrchardLinux/orchard/blob/main/docs/compatibility.md), que continua sem build para a J33i
