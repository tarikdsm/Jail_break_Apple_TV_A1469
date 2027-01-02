# Apple TV A1469 · Diário da sexta fase

**01/01/2027 · Horários em UTC · Boot direto, diagnóstico XNU, wakes e contingência pin/stage1**

[Resumo](../README.md) · [Regras do projeto](../AGENTS.md) · [Estratégia de substituição](ESTRATEGIA-SUBSTITUICAO.md) · [Fase 5](DIARIO-5.md)

## Estado ao encerrar esta sessão

- A cadeia `--tether-boot` funcionou no aparelho físico e produziu shell `uid=0(root)`.
- `tfp0` foi comprovado por `task_for_pid(0)` e por leitura do cabeçalho XNU.
- O Linux físico **não iniciou e não há evidência de que o bundle tenha sido carregado ou executado**.
- O primeiro wake terminou em timeout de 90 s. A execução posterior, já instrumentada, confirmou suspensão/wake por RTC e parou no início de `vm_write`, sem identidade USB Linux.
- A contingência atual é implementar e validar `pin`/`stage1` offline antes de outro wake. O trabalho e as incertezas são atualizados durante a sessão, conforme as [regras do projeto](../AGENTS.md).
- Não houve restore, demote, formatação, alteração de partições ou mudança de NVRAM nesta sessão. O `postinstall` anteriormente instalado executou sua rotina de pacotes; o código `100` foi associado à ausência de candidato para `diskdev-cmds`.

## 1. Primeira cadeia direta

A unidade começou em Recovery `05ac:1281`. Depois da entrada física em SecureROM DFU, `usb-estado.py` confirmou `05ac:1227`, CPID `8947` e `SRTG iBoot-1458.2`.

O comando `fase4/saida/blackb0x-pwn checkm8` obteve `PWND:[checkm8]` em [14:35:35](../fase4/registros/pwn-boot-direto-20270101T143535.658210Z.log). A entrega da iBSS pelo primeiro `blackb0x-ibss` retornou zero, mas a unidade voltou a soft-DFU sem SRTG/PWND. O registro é [ibss-boot-direto](../fase4/registros/ibss-boot-direto-20270101T143547.832485Z.log). Retorno zero não foi tratado como prova de execução.

### Revisão do utilitário

O utilitário havia sido compilado antes da versão atual de `bootkit.c`. O projeto ganhou:

- `fase4/scripts/blackb0x-ibss.c` com preflight de CPID/SRTG/PWND e reabertura USB antes do `dfu_boot()`;
- `fase4/scripts/compilar-blackb0x-ibss.sh`, usando o `bootkit.c` e as bibliotecas estáticas atuais do Blackb0x;
- `fase4/scripts/linux-direto.c`, que envia iBEC `autogo`, executa `go` com `bRequest=1`, aguarda nova Recovery e envia o bundle sem comandos de NAND.

A primeira compilação falhou por símbolos da `libimobiledevice-glue`; a dependência foi adicionada ao link. A compilação seguinte produziu somente binários arm64 com IOKit, CoreFoundation e libSystem. O preflight [recusou corretamente a ausência de PWND](../fase4/registros/preflight-ibss-sem-pwnd-20270101T143847.984946Z.log).

Depois de novo ciclo, o checkm8 obteve PWND em [14:58:15](../fase4/registros/pwn-boot-direto-v3-20270101T145815.764540Z.log). O utilitário recompilado confirmou o preflight e reabriu USB, mas a iBSS voltou a terminar em soft-DFU ([log](../fase4/registros/ibss-boot-direto-v2-20270101T145824.315898Z.log)). Nenhum bundle foi enviado.

## 2. Controle com o Blackb0x completo

O fork oferece `--send-only ibss`, que executa exploit e iBSS no mesmo processo e para antes da iBEC. Em 15:01:33 esse caminho obteve PWND e terminou com `iBSS sent`, mas a leitura posterior também ficou em soft-DFU sem SRTG/PWND. O [log](../fase4/registros/blackb0x-somente-ibss-20270101T150133.684070Z.log) preserva o resultado.

O executável usado tem SHA-256 `4571dc6ef5687af2dfe56b6e85a1959b9297bdc5927c959f59228f919ed22037`, o mesmo da instalação anterior. Assim, a falha da iBSS não foi atribuída a uma troca de binário. A instalação anterior e as falhas atuais mostram que a transição é intermitente ou depende do estado da bancada.

## 3. Tether boot e shell root

Na tentativa seguinte, `--tether-boot` avançou por iBSS, iBEC, RestoreLogo, DeviceTree e KernelCache. O aparelho saiu de Recovery e entrou em modo normal `05ac:12a7`. O [log](../fase4/registros/tether-boot-linux-preflight-20270101T150353.449408Z.log) registra o handoff do XNU.

O SSH inicial não aceitou chave pública. A autenticação com a senha padrão do bootstrap produziu:

```text
uid=0(root) gid=0(wheel) ...
Darwin ... xnu-2784.40.6~93/..._S5L8947X AppleTV3,2 arm J33iAP
hw.memsize: 528130048
kern.osversion: 12H1006
```

`auto-boot` foi lido como `1` e não foi alterado. O `postinstall.out.log` e o `postinstall.err.log` foram lidos. O erro relevante foi:

```text
E: Package diskdev-cmds has no installation candidate
```

O restante do bootstrap já estava instalado, incluindo OpenSSH. Não foi necessário corrigir Cydia, Kodi ou nitoTV para continuar o diagnóstico.

## 4. Prova de tfp0

A sonda `fase5/scripts/tfp0-probe.c` faz somente `task_for_pid(0)`, descoberta de região e `vm_read` do cabeçalho XNU. Não chama `vm_write`, suspensão ou wake.

O SDK atual não tem stub armv7 de libSystem. O projeto passou a incluir `fase5/config/libSystem-arm7.tbd` com somente os símbolos usados, além de entitlements próprios e o script `compilar-tfp0-probe.sh`. A sonda é ARM explícito (`-marm`), assinada ad hoc com `task_for_pid-allow`.

A primeira variante em Thumb recebeu `Illegal instruction`; a análise do `LC_MAIN` mostrou incompatibilidade de modo de entrada. A recompilação com `-marm` corrigiu o problema. A sonda executada na unidade retornou:

```text
TFP0_TASK_FOR_PID kr=0 task=2563
TFP0_READ_OK kernel_base=0x80000000 magic=0xfeedface bytes=512
```

A sonda usada na unidade tinha SHA-256 `f595e009a812027e69eb163f76c1903efca8cbd53f976a1b212a75f2e0dab949`. O script de build foi criado e testado depois; o artefato local reconstruído tem hash próprio registrado pelo manifesto de testes. O valor probatório é o log da execução, não uma correspondência posterior de hash.

## 5. Endereço de carga revisado

A sessão reportou `hw.memsize = 0x1f7aa000`. Com base física `0x80000000`, o topo correspondente é `0x9f7aa000`. O endereço anteriormente planejado `0x9f600000` ficava abaixo desse valor e foi descartado antes do wake.

`fase5/scripts/preparar-kloader.py` agora aceita `--endereco` e codifica o `MOVT R0` da variante ARMv7. Foi gerado `fase5/saida/kloader-9f800000`:

```text
SHA-256 9694998e07118416eb235bb92265a046a7d7873d9c2c45c92a177df9c64df9c2
0000ab8a  movt r0, #0x9f80
```

O bundle tem `0x46a6a0` bytes e ocuparia `0x9f800000..0x9fc6a6a0`, abaixo do limite físico `0xa0000000`. O bundle e o carregador foram copiados para `/tmp` e tiveram os hashes relidos no aparelho. Essa aritmética não comprova que a faixa seja segura nem que `vm_write` tenha ocorrido.

## 6. Wake inconclusivo

Foi executada uma única chamada:

```bash
/tmp/kloader-9f800000 /tmp/boot-bundle-s5l8947x-j33iap.bin
```

O [registro do host](../fase4/registros/wake-linux-ram-9f800000-20270101T151643.051344Z.log) contém somente `TIMEOUT_90S`. Um monitor USB de 150 s observou apenas `05ac:12a7`, sem nova identidade, gadget serial ou rede. Depois, o canal mestre SSH quebrou e novas sessões falharam antes do banner; `idevicesyslog` reportou que não conseguiu conectar ao lockdownd.

Não há evidência que permita escolher entre suspensão ignorada, wake não concluído, falha de escrita ou falha do bundle. A saída padrão do `kloader` estava em buffer pela sessão SSH, eliminando os marcadores que poderiam distinguir esses casos. O encaminhamento foi encerrado e foi solicitada recuperação por ciclo de alimentação.

**Consequência:** o próximo ensaio precisa de terminal alocado (`ssh -tt`) ou de uma variante com logging não bufferizado e marcadores antes/depois de dump, suspensão, carga e hook. Uma segunda solicitação de suspensão só será considerada depois de instrumentar a primeira, pois o autor do port documentou esse comportamento, mas o código público do `kloader` não a implementa.

## 7. Verificações e artefatos

A conferência offline da fase 4 passou com 184 verificações depois da inclusão dos novos executáveis. Foram acrescentados testes para o `kloader-9f800000`, para a aritmética da faixa e para os artefatos da sonda `tfp0`.

Os logs novos ficam em `fase4/registros/`. As capturas privadas de syslog e os sockets temporários ficam em `.trabalho/`, fora do Git. Nenhum log desta fase declara Linux físico, persistência Linux ou substituição concluída.

## 8. Wake instrumentado e fronteira em vm_write

Depois da recuperação do aparelho, o projeto ganhou `fase5/scripts/kloader-a1469.c`, compilado do fonte do `ios-kexec-utils` com as seguintes diferenças:

- endereço `0x9f800000` diretamente no caso ARMv7 do CPID `0x8947`;
- `stdout` sem buffer;
- marcadores antes e depois de `task_for_pid`, descoberta do XNU, dump, suspensão, run loop, carga e hook;
- progresso de `vm_write` a cada 256 blocos de 2 KiB.

Os stubs `fase5/config/{libSystem,IOKit,CoreFoundation}-arm7.tbd` permitem compilar sem um SDK armv7 antigo. `compilar-kloader-a1469.sh` confirma a presença de `0x9f80` na desmontagem e aplica os entitlements de `tfp0`. O binário usado tem SHA-256 `2cb30632fbfb441da82203aa11f13a3cfbaef74156ed233e94bf0434485fc2b8`.

O teste sem argumentos carregou o executável e apresentou o uso esperado, sem chamar o kernel ou o carregador. Depois de um novo `--tether-boot`, root e `tfp0` foram revalidados. Os hashes do carregador, da sonda e do bundle foram relidos no aparelho.

A execução instrumentada está em [wake-linux-instrumentado-9f800000](../fase4/registros/wake-linux-instrumentado-9f800000-20270101T190726.388609Z.log):

```text
KLOADER_ETAPA dump_pronto
KLOADER_SLEEP_SOLICITADO tentativa=1
KLOADER_SLEEP_RETORNO kr=0
KLOADER_ETAPA runloop
KLOADER_ETAPA schedule_wake
KLOADER_WAKE_AGENDADO kr=0
KLOADER_ETAPA runloop_retornou
KLOADER_ETAPA vm_write destino=0x9f800000
```

O SSH caiu nesse ponto e retornou 255. O monitor USB observou `05ac:12a7`, ausência temporária do dispositivo e retorno do mesmo modo, sem gadget Linux. O syslog posterior confirmou `SystemWillSleep`, `Entering Sleep`, wake por RTC e retorno do XNU. Isso localiza a fronteira no início da carga por `vm_write`, mas não prova quantos bytes foram escritos nem o motivo exato da queda.

### Captura posterior e panic

Uma repetição pediu saída e código de saída em `/tmp/kloader-wake.log` e `/tmp/kloader-wake.rc`. O acesso caiu antes da leitura. Depois de novo ciclo de alimentação, esses arquivos não estavam presentes; portanto, a captura não fornece evidência.

Foi lido `/Library/Logs/CrashReporter/Panics/2027-01-01-170622.panic.ips`. O relatório contém `kernel abort type 4`, `fault_addr=0x9d801000` e identifica a tarefa como `tfp0-probe`. Esse endereço não é o destino `0x9f800000`, e a atribuição da tarefa não permite associar o relatório ao `vm_write` do carregador sem outra prova. O panic fica preservado como evento relacionado à bancada, não como causa confirmada.

**Decisão:** a carga direta continua sem solução demonstrada. A próxima linha de trabalho é a contingência `pin`/`stage1`: manter registros de 4 KiB em páginas bloqueadas e escrever somente um pequeno trampoline antes da suspensão. O [relato do autor](https://github.com/codetiger/blog/blob/abd7fe5cd9a27fcbdaa8dc1f074dd7cddd53c415/src/content/posts/booting-mainline-linux-on-a-13-year-old-apple-tv-3.mdx) descreve o algoritmo, mas a [resposta sobre o loader](https://github.com/codetiger/velliangiri/issues/1#issuecomment-7075212975) confirma que esse estágio não foi publicado. A implementação local precisará ser construída e testada, em vez de tratada como código pronto.

## 9. Regra de histórico e consolidação

O proprietário tornou a atualização contínua do histórico uma regra do projeto. A raiz passou a conter `AGENTS.md`, com obrigação de registrar pesquisa, implementação, testes, ações físicas, falhas, recuperação, pausas e a próxima etapa durante o trabalho. A regra exige separação entre código, compilação, upload, execução física, boot automático e substituição concluída, além de sanitização e testes.

Na consolidação desta seção, o verificador da fase 5 falhou porque ainda exigia a frase histórica sobre não repetir antes de instrumentar. A asserção foi atualizada para o estado atual: falha em `vm_write`, contingência `pin`/`stage1` e validação offline antes de outro wake. A repetição passou com 40 verificações. A fase 4 passou com 194 verificações e os documentos alterados tiveram 116 links locais resolvidos. `git diff --check` não encontrou erros de whitespace.

## 10. Implementação de pin/stage1

A contingência foi implementada localmente, sem copiar um stage1 inédito de terceiros:

- `gerar-registros.py` dividiu o bundle r2 em 1.140 registros de 4.096 bytes, com magic, build ID derivado do SHA-256, índice, tamanho, CRC por payload e total de registros;
- `stage1-core.c` procura esses registros fora de ordem, rejeita duplicatas, tamanhos inválidos, builds divergentes, CRCs incorretos e registros ausentes, e ainda calcula o CRC do bundle completo;
- `stage1.c` e `stage1-start.S` preparam ARM/SVC, stack, MMU/cache e watchdog de 120 s, varrem a RAM do XNU e reconstróem em `0x9f800000`;
- `pin.c` lê os registros em memória anônima, chama `mlock`, informa `PIN_PRONTO` e permanece em `pause()`;
- `kloader-a1469.c` passou a aceitar `A1469_LOAD_ADDRESS` em compilação, gerando uma variante que carrega somente o stage1 em `0x9f000000`.

O [build completo](../fase4/registros/build-pin-stage1-completo-20270101T195918.771355Z.log) passou. O teste C usou o bundle real e aprovou ordem embaralhada, duplicata válida, rejeição de CRC corrompido, build divergente e registro ausente. Foram gerados:

| Artefato | Tamanho | SHA-256 |
|---|---:|---|
| `registros-r2.bin` | 4.669.440 | `0e3eb1b1e8c99a6adc7628b4496e03e840ee2ac87066d06c028562953b473896` |
| `stage1-r2.bin` | 4.156 | `7c0333da75ccc7bd61d76a34f91c8db8c3680cf3bf3d78142ce25c811acd298b` |
| `pin` | — | `c7eb6799222555a1b5e1859ef58868a542f5fdea014c59d911cb9b5ddf39c6a9` |
| `kloader-stage1` | — | `dea8d48cceff65420eb7c29425b24ef9399099772a630fa6409be22da9944f01` |

O stage1 começa com branch `0xea0003fe` para `_start` em `0x9f001000`, validado no flat. Esse trampoline foi necessário porque o linker Mach-O colocou `_start` em seção separada; o verificador inicial exigia incorretamente que o símbolo estivesse na base e foi corrigido para verificar o branch. O build também preservou as correções de `.arch`, nome `_stage1_main`, link estático e uma base inicial digitada com um zero a menos. Todas essas falhas ocorreram antes de qualquer uso físico.

O `kloader-stage1` carregou no aparelho e apresentou o uso esperado sem argumentos, sem chegar ao `tfp0` ou ao wake. Na transferência seguinte, a sonda precisava ser recopiada. Antes que o `pin` pudesse ser iniciado, a unidade voltou a Recovery; **não houve `PIN_PRONTO`, nem nova execução de wake**. A retomada exige nova entrada em DFU, tether boot, cópia da sonda, prova de `tfp0` e início efetivo do `pin`.

O verificador da fase 5 passou com 55 verificações após incluir o manifesto, hashes, tamanho e fontes da contingência. Na atualização do resumo, uma asserção que ainda exigia “antes de outro wake” foi corrigida para exigir `PIN_PRONTO` ausente e nenhum wake pela nova rota; a repetição passou. Isso valida implementação e testes offline, não execução do stage1 no hardware.

## 11. Revisão do stage1 e remoção de NEON

O primeiro wake por `pin`/`stage1` terminou o `vm_write`, instalou o hook em `larm_init_tramp = 0x800b0018` e retornou sem erro do carregador ([log](../fase4/registros/wake-pin-stage1-20270101T204124.620553Z.log)). O USB desapareceu e não voltou como gadget Linux durante o monitor. Não houve evidência de execução do Linux.

A revisão do Mach-O mostrou que o compilador havia vetorizado o CRC com instruções NEON (`vld1`, `vdup`, `vtst`, `vand`, `veor`, `vmov`). No wake bare-metal, esse recurso não estava explicitamente habilitado pelo nosso código. Isso é uma hipótese de falha compatível com a ausência de qualquer evidência posterior, não uma prova de que essas instruções tenham executado ou causado o problema.

O build passou a usar `-mfloat-abi=soft -mfpu=none -fno-vectorize -fno-slp-vectorize` e a rejeitar instruções vetoriais na desmontagem. O [build sem NEON](../fase4/registros/build-pin-stage1-sem-neon-20270101T204447.520858Z.log) passou todos os testes anteriores e confirmou `STAGE1_SEM_NEON`. O novo `stage1-r2.bin` mantém 4.156 bytes e o branch, com SHA-256 `f89862a2f417672bf7c719c9b55211f3715e7ac96fd053c2fd29e4a3b3883e45`. O verificador da fase 5 foi atualizado para esse artefato e para a presença da proibição de NEON no build.

O próximo ensaio precisa copiar explicitamente esse novo stage1. O arquivo antigo não deve ser reutilizado. A hipótese continua pendente de teste físico. Após o primeiro wake, a unidade foi encontrada em Recovery `05ac:1281`, sem cópia do novo artefato. O verificador atualizado passou com 56 verificações.

## 12. Marcadores HDMI para a próxima tentativa

O wake sem NEON repetiu o mesmo resultado externo: carregador concluído, USB ausente e nenhum gadget Linux. A remoção de NEON não resolveu a falha observada.

Para obter uma evidência independente do USB, o stage1 recebeu marcadores visuais usando o `hdmi-boot.h` publicado no Velliangiri (`BOOT_SPLASH=0`):

- azul depois da inicialização da entrada;
- vermelho se a reconstrução falhar;
- verde imediatamente antes do salto ao bundle.

O [build HDMI](../fase4/registros/build-stage1-hdmi-20270101T225127.811074Z.log) passou os testes anteriores, manteve a proibição de NEON e gerou 8.252 bytes. O branch agora é `0xea0007fe`, para `_start` em `0x9f002000`. O novo `stage1-r2.bin` tem SHA-256 `278a84d66b2042bc1efd015d0f18c6f088ab6b38cb188091bd219c748f56585c`.

Essas cores ainda não foram observadas no hardware. A próxima sessão deve copiar esse artefato explicitamente e usar uma televisão/monitor HDMI como instrumento. Se não houver HDMI, a falha continuará sem observabilidade suficiente para escolher entre entrada, varredura e salto.

## 13. Restrição física dos cabos e troca com atraso

O proprietário informou que HDMI e micro-USB não podem ficar conectados simultaneamente por falta de espaço. É possível alterná-los, mas não observar HDMI enquanto o USB permanece ligado.

A próxima tentativa usará um atraso de 30 s no aparelho antes de chamar o `kloader`. O comando será entregue pelo SSH/USB, depois o proprietário removerá o USB e conectará o HDMI durante esse intervalo. O processo não precisa do canal SSH depois de iniciado. Isso permite observar os marcadores azul/vermelho/verde sem exigir os dois cabos ao mesmo tempo.

A alternativa de instrumentar o LED foi pesquisada no protocolo do MCU, mas não é necessária para este ensaio. Nenhuma tentativa com atraso foi executada ainda.

## 14. Wake HDMI agendado, observação pendente

Na sessão iniciada pelo `--tether-boot` de 23:03:19 UTC, o stage1 HDMI foi copiado com o hash correto, a sonda reconfirmou `tfp0` e o `pin` ficou ativo com `PIN_PRONTO`.

Às **23:08:57 UTC**, o aparelho recebeu `nohup sh -c 'sleep 30; /tmp/kloader-stage1 /tmp/stage1-r2.bin'`, com saída destinada a `/tmp/kloader-hdmi.log`. O proprietário foi instruído a trocar USB por HDMI durante essa janela. A observação da tela ainda não foi informada; não há evidência de entrada no stage1, reconstrução ou Linux. O encaminhamento USB deixou de ser útil após a troca física e não será usado para presumir o resultado.

## 15. Ausência de sinal HDMI

O proprietário informou **ausência de sinal HDMI** após a troca de cabos e o wake agendado. Isso não comprova que o stage1 tenha ou não executado, nem que o Linux tenha iniciado. Nenhuma cor foi observada.

A próxima evidência necessária é `/tmp/kloader-hdmi.log`, para confirmar se o comando agendado concluiu `vm_write` e o hook. A ausência de sinal também pode decorrer da inicialização HDMI não ter sido alcançada ou não ter funcionado nesse estado; o código atual não permite separar essas hipóteses sem outra leitura.

## 16. Reconexão USB sem enumeração

Após a ausência de sinal HDMI, o USB foi reconectado para ler `/tmp/kloader-hdmi.log`, mas `usb-estado.py` não encontrou nenhum dispositivo Apple. O log continua inacessível nesse estado. Foi solicitada recuperação por ciclo de alimentação, sem outro wake ou alteração de código. A leitura do log após a recuperação poderá confirmar se o comando agendado terminou; se o arquivo não existir, a ausência será registrada como tal.

## 17. Correção de auto-boot para recuperação

A unidade apareceu em Recovery `05ac:1281`, sem `lockdownd`. O valor lido anteriormente era `auto-boot=1`; o relato do Velliangiri documenta que este iBoot espera a string `true` e que `1` pode provocar parada em Recovery após reboot.

Para sair desse ciclo sem restore, será executado `setenv auto-boot true`, seguido de `saveenv` e `reboot`. Valor anterior: `1`; valor novo: `true`; motivo: recuperar o boot normal e permitir a leitura dos logs, sem alterar partições. O resultado será anexado após a execução.

### Resultado da correção auto-boot

`setenv auto-boot true`, `saveenv` e `reboot` foram aceitos pelo aparelho. A unidade, porém, continuou em Recovery depois do reboot. Consultas posteriores não forneceram uma leitura útil do valor, portanto a persistência de `true` não foi comprovada. A correção não será apresentada como solução do Recovery. Foi solicitado um ciclo frio, sem USB durante a partida, para recuperar o estado normal antes de qualquer nova tentativa de wake.


## 18. Estado pós-recuperação e revisão do flat HDMI

A unidade voltou ao modo normal `05ac:12a7`, com `lockdownd`, SSH e `uid=0(root)`. A leitura posterior confirmou `auto-boot true`; portanto, o valor persistiu e o Recovery anterior não deve mais ser atribuído ao antigo valor `1`.

O registro [pos-recuperacao-hdmi-20270101T232918Z.log](../fase4/registros/pos-recuperacao-hdmi-20270101T232918Z.log) confirma que `/tmp/kloader-hdmi.log` e `/tmp/pin.log` não existem após a recuperação. Como `/tmp` é limpo no ciclo de boot, isso não permite concluir se o comando agendado executou. Só existem os panics antigos das 17:06 e 17:24; não apareceu panic novo associado ao wake HDMI. A execução do comando agendado, do stage1 e do Linux permanece indeterminada.

Foi tentada uma consulta de versão do MCU por `/sys`, mas o sistema em execução é XNU e não possui esse diretório Linux. A consulta `ioreg` também não avançou porque esse utilitário não está instalado no bootstrap. Nenhum comando foi enviado ao MCU e nenhum estado do hardware foi alterado por essas consultas.

A revisão offline do Mach-O/flat HDMI confirmou:

- `__text` em `0x9f000298`, `__const` em `0x9f001398` e `.text.start` em `0x9f002000`, todos presentes no flat;
- `stage1_generated_config` dentro da faixa extraída, entrada `_start=0x9f002000` e branch inicial `0xea0007fe`;
- stack em `0x9f020000`, acima do fim do flat e crescendo para baixo;
- destino do salto `0x9f800000` e chamadas absolutas coerentes com a base `0x9f000000`;
- ausência de NEON mantida.

Essa revisão não encontrou seção ausente nem endereço de ligação incorreto, mas não valida a sequência HDMI ou a execução no hardware. Antes de outro wake, será preparada uma prova mínima de entrada que não dependa de HDMI: gravar marcadores em RAM, restaurar os bytes originais do trampoline de wake e retomar o XNU para leitura posterior por `tfp0`. Nenhum novo wake foi executado nesta etapa.


## 19. Sonda de leitura, KASLR e tentativa de consultar o MCU

Foi criada a sonda somente de leitura `tfp0-read`, separada da sonda original. A primeira compilação falhou por `___udivsi3`; a remoção da divisão permitiu o build. A primeira variante executada tinha SHA-256 `518e28ec8526dfce3d3f7844d041b095da885ace999b04bafbca4eec7a4a9ec0`, mas interpretava todo argumento como hexadecimal. Uma tentativa de aceitar decimal produziu um executável morto com código 9 até sem argumentos. O teste A/B voltou ao parser hexadecimal, deixou os tamanhos explícitos como hex e funcionou. A variante atual tem SHA-256 `90b6e0455ee1cbcaf438220efc95c89875ea96de4418ab4fa101c2f909b71cb2`.

A sonda original localizou o XNU desta sessão em `0x8d000000`, não em `0x80000000`. O trampoline atual está em `0x8d0b0018` e começa com `0e e0 9f e7 ff ff ff ea c0 00 0c f1`, confirmando a assinatura procurada pelo carregador. O endereço antigo `0x800b0018` leu zeros e não deve ser reutilizado entre boots. Os endereços de carga do `kloader` são virtuais e incluem intencionalmente o slide do XNU; o alias atual da carga física `0x9f000000` é `0xac000000`.

O [preflight dos aliases](../fase4/registros/preflight-aliases-mcu-20270101T234804Z.log) leu 64 bytes zerados em `0xac000100` e `0xab400000`, correspondentes às regiões físicas `0x9f000100` e `0x9e400000` nesta sessão. Isso comprova a leitura nesses endereços naquele momento, não a persistência após o wake. Uma revisão independente também alertou que o trampoline depende de `LR`, que sua segunda instrução é um loop sobre si mesma e que restaurar código exigiria coerência de caches. A proposta de retomar o XNU por um salto cego foi descartada.

O protocolo do MCU foi relido na [documentação estática do Project Cascadia](https://github.com/evnchn-agentic/Project-Cascadia/blob/d48217cf9e77fd46feee04465b2a45e7964a61a6/docs/research/j33i-mcu-protocol.md): UART1, 250.000 baud, quadro `53 74`, comandos `0x02` para versão e `0x04` para LED. Existe `/dev/cu.mcu-comm0`. Foi compilado um cliente XNU para enviar somente `GetVersion`, sem comandos de LED, UART0 ou GPIO de reset. A primeira execução parou em `tcsetattr`, sem transmitir. A seguinte registrou `TIOCEXCL errno=16`, indicando que `backboardd` já controla a porta. Uma parada temporária de `com.apple.backboardd` não produziu saída útil da consulta; o aparelho permaneceu em modo normal e o serviço voltou com outro PID. O envio de `GetVersion` ficou inconclusivo e essa intervenção não será repetida. Não houve alteração persistente.

## 20. Stage1 com LED e readback do carregador

O [relato completo do autor](https://github.com/codetiger/blog/blob/abd7fe5cd9a27fcbdaa8dc1f074dd7cddd53c415/src/content/posts/booting-mainline-linux-on-a-13-year-old-apple-tv-3.mdx) descreve a reconstrução em RAM alta e a cópia posterior para `0x80000000`. O código-fonte público de `entry-stub.S` confirma que o bundle deste projeto já faz essa autorrelocação, inclusive limpeza de caches, antes de saltar. Assim, o salto do stage1 para `0x9f800000` não precisa ser substituído por outra cópia no stage1.

O stage1 ganhou marcadores pela luz frontal, sem usar HDMI ou remover o cabo USB:

- piscada rápida (`mode 3`) imediatamente após watchdog e inicialização da UART1;
- piscada lenta (`mode 2`) se a reconstrução falhar;
- luz fixa (`mode 1`) antes de saltar para o bundle.

A implementação usa somente UART1 em `0x32600000`, gate PMGR 89 em `0x3f10116c`, 250.000 baud 8N1, escritas com timeout e três frames fixos. Não configura UART0, GPIO 0/1 de reset/BSL ou outros comandos do MCU. O build calcula os CRC-16/CCITT-FALSE e exige exatamente uma cópia de cada frame no flat. Ausência de mudança da luz continuará inconclusiva, pois o pinmux preservado pelo wake ainda não foi validado.

O `kloader-stage1` agora relê e compara todo o stage1 depois de `vm_write`, verifica o resultado da escrita do hook e relê seus 8 bytes antes de permitir o handoff. Isso separa carga verificada de execução no wake. O [build final desta instrumentação](../fase4/registros/build-stage1-led-readback-20270101T235730.196506Z.json) passou nos testes do reconstrutor, `STAGE1_SEM_NEON`, `STAGE1_MCU_FRAMES_OK` e layout.

| Artefato | Tamanho | SHA-256 |
|---|---:|---|
| `stage1-r2.bin` | 8.252 | `850c19db4d508f3c727736338789de0680f040055939ec4ecebaf566b7561c75` |
| `kloader-stage1` | — | `5c75574586d3f669fe74f92a73f4788160616e36b3668db3e4ac2f602dc0b6b9` |
| `tfp0-read` | 51.280 | `90b6e0455ee1cbcaf438220efc95c89875ea96de4418ab4fa101c2f909b71cb2` |

**Próxima ação:** copiar explicitamente os dois novos artefatos, comprovar `PIN_PRONTO`, executar um único wake com o USB conectado e observar a sequência da luz. Não há troca de cabos neste ensaio. Nenhum wake foi feito desde a implementação dos marcadores e do readback.


## 21. Primeiro uso do readback: handoff bloqueado com segurança

O [preflight do wake LED](../fase4/registros/preflight-wake-led-20270102T000123Z.log) conferiu os quatro SHA-256 no aparelho, revalidou `tfp0` com XNU em `0x8d000000` e obteve `PIN_PRONTO bytes=4669440`. A execução seguinte gravou o stage1 pelo alias virtual `0xac000000`, mas a releitura única de 8.252 bytes falhou com `kr=2` (`KERN_INVALID_ADDRESS`). O carregador parou antes do hook; **não houve wake nem entrada no stage1**, e nenhuma mudança de LED era esperada. O [log](../fase4/registros/wake-stage1-led-20270102T000145Z.log) preserva o resultado.

A [leitura posterior por páginas](../fase4/registros/readback-stage1-paginas-20270102T000222Z.log) encontrou o branch correto em `0xac000000`, código em `0xac000298`, `0xac001000` e `_start` em `0xac002000`. Não surgiu panic novo. Isso comprova que os dados foram gravados e permaneceram legíveis, mas não prova como estavam no instante exato da primeira releitura. A hipótese de trabalho é uma limitação da leitura longa; o carregador passou a reler e comparar em blocos de 2 KiB, com offset e tamanho em qualquer erro. Um novo handoff só será considerado depois que esse readback fracionado for compilado e copiado.

O [build do readback fracionado](../fase4/registros/build-kloader-readback-chunks-20270102T000322.352824Z.json) passou. O novo `kloader-stage1` tem SHA-256 `2d7b209928e66577f578fdc3244e65dfc26fdacace1aaa665fbe54713594efc0`; o stage1 permanece `850c19db…1c75`.


## 22. Falha na descoberta do XNU e hipótese de uma página

A execução do carregador com readback fracionado está em [wake-stage1-led-readback-20270102T000426Z.log](../fase4/registros/wake-stage1-led-readback-20270102T000426Z.log). O hash `2d7b2099…efc0` e o `PIN_PRONTO` foram confirmados, mas `get_kernel_base()` falhou antes de `request_sleep`. **Não houve escrita, hook, wake ou entrada no stage1 nessa chamada.**

A sonda original, executada separadamente logo depois, também passou em `task_for_pid(0)` e terminou com `TFP0_KERNEL_BASE_NAO_ENCONTRADA`. O processo `/tmp/pin /tmp/registros-r2.bin` continuou ativo, o SSH continuou root e não surgiu panic novo. Como a sonda encontrava `0x8d000000` antes da primeira carga do stage1, a falha posterior é compatível com alteração de estruturas do mapa do kernel pela escrita em `0x9f000000`.

Hipótese de trabalho: o stage1 do autor tinha 1.168 bytes e permanecia na primeira página, enquanto o flat local tem 8.252 bytes e ocupa três páginas. O tamanho maior pode ter atingido page tables ou outra estrutura viva. Essa hipótese é compatível com a sequência, mas a localização exata das estruturas não foi lida e não será tratada como causa comprovada.

A variante de uma página **não foi implementada antes da pausa**. O código continua contendo a versão de 8 KiB para preservar o estado reproduzível. Na retomada, a implementação deve:

1. remover `hdmi_boot_init()` e as cores do stage1, deixando HDMI para o bundle autorrelocável;
2. colocar `_start` em `__TEXT,__text`, evitando o segmento separado em `0x9f002000`;
3. manter watchdog, reconstrutor e marcadores LED, com um gate de `size <= 0x1000`;
4. depois da carga e do readback por 2 KiB, executar novamente a descoberta da base e exigir o mesmo endereço antes de instalar o hook;
5. recuperar primeiro o mapa com um ciclo frio e provar que a sonda encontra a base antes de qualquer nova escrita.

## 23. Pausa solicitada pelo proprietário

O proprietário pediu pausa e preparação completa para retomada. Nenhum wake, escrita no aparelho ou alteração de código foi feita depois desse pedido. A redução para uma página ficou como próxima tarefa, não como trabalho concluído.

Estado conhecido no momento da pausa:

- unidade em modo normal `05ac:12a7`, SSH root disponível e `auto-boot=true` confirmado;
- `backboardd` ativo novamente após a consulta inconclusiva ao MCU;
- `pin` ativo com os 1.140 registros, mas a descoberta da base do XNU falha no estado pós-escrita;
- nenhum panic novo além dos dois relatórios antigos;
- nenhum Linux físico, console Linux, gadget Linux ou persistência Linux comprovado;
- nenhuma escrita de NAND, boot blocks, partições ou remoção do sistema Apple nesta etapa;
- stage1 de 8 KiB `850c19db…1c75` **suspenso**; carregador de readback fracionado `2d7b2099…efc0` preservado para adaptação;
- `iproxy 2222 22` foi encerrado durante a consolidação; na retomada, recriar o encaminhamento antes do SSH.

Na retomada, começar pela seção **Retomada** de `fase5/README.md`: ciclo frio sem USB, nova prova de base do XNU, implementação de uma página e testes. Não repetir o wake com os artefatos de 8 KiB. A linha principal Linux-only continua em `docs/ESTRATEGIA-SUBSTITUICAO.md`; a contingência XNU não satisfaz a substituição final.

Na consolidação anterior à pausa, a fase 5 passou com 70 verificações, a fase 4 com 227, 107 links locais foram resolvidos e `git diff --check` não encontrou erros. Esses resultados serão renovados após as atualizações finais. O syslog antigo foi sanitizado para remover número de série, BSSID, UUID Bluetooth e IPv6; as capturas brutas continuam fora do Git em `.trabalho`.


## 24. Verificação final da pausa

A suíte final passou no estado a ser publicado:

- `testes/evidencias.py`: todos os 20 grupos de evidências aprovados, mantendo explícito que o Linux executou somente em VM;
- `testes/operacoes.py`: 9 testes aprovados;
- `fase2/testes/verificar.py`: oito casos de boot final, SSH local, QTest e reprodução conferidos, sem declarar hardware físico;
- `fase4/testes/verificar.py`: 232 verificações;
- `fase5/testes/verificar.py`: 77 verificações, incluindo hashes atuais, ausência de NEON, CRCs dos frames LED, readback e sanitização;
- 121 links locais resolvidos nos documentos vigentes e `git diff --check` limpo.

Durante a ampliação da sanitização, o verificador falhou primeiro por uma expressão que permitia espaço antes do valor, depois pela pontuação do UUID e pelo texto antigo da asserção de README. As expressões foram corrigidas para capturar os valores e exigir `[REDACTADO]`; a asserção passou a exigir `KERN_INVALID_ADDRESS` e a suspensão do stage1. Dois espaços finais introduzidos nas linhas de IPv6 também foram removidos antes da aprovação. Nenhuma falha de teste foi omitida.

No staging, `git diff --cached --check` identificou CRLF e espaços finais nos logs novos do `expect`. Foram normalizados 55 logs para LF, com remoção apenas de whitespace terminal e atualização dos campos `sha256_log_sanitizado` dos manifests correspondentes. As fases 4 e 5 foram repetidas depois disso e mantiveram 232 e 77 aprovações. O comentário original do `kloader` também perdeu um espaço terminal, sem mudança de código executável.

O `iproxy` foi encerrado e não há intenção de deixar tarefas do host ativas durante a pausa. O repositório será commitado e enviado ao `origin/main` com este estado. O commit representa preservação e retomada, não conclusão do objetivo Linux-only.
