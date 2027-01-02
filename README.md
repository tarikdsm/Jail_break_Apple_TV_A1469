# Apple TV A1469 · Linux ARMv7

**Objetivo vigente: substituir o sistema Apple por Linux nativo, com boot automático e raiz persistente na NAND, sem VM, dual boot nem execução do XNU na partida final.** A [estratégia de substituição](docs/ESTRATEGIA-SUBSTITUICAO.md) define as etapas, as alternativas com ou sem Arduino/Raspberry Pi e os gates de segurança. A prioridade deixou de ser `root → kloader` e passou a ser o boot direto `checkm8 → iBSS/iBEC → Linux`, seguido do perfil `j33i-nand`.

**Pausa em 02/01/2027 · o Linux físico continua pendente.** `pin`/`stage1` passaram nos testes offline, mas nenhum wake produziu evidência de Linux. A variante HDMI não gerou sinal. A variante com LED e readback confirmou que os 8.252 bytes foram escritos, porém a primeira releitura longa falhou e o carregador bloqueou o hook; depois da escrita, a descoberta da base do XNU passou a falhar também na sonda. A hipótese de retomada é reduzir o stage1 de três páginas para **no máximo 4 KiB**, remover a inicialização HDMI duplicada e revalidar o mapa antes de qualquer hook. Os artefatos de 8 KiB estão suspensos e não devem ser usados em outro wake. `auto-boot=true` está confirmado. O [diário da sexta fase](docs/DIARIO-6.md) contém o estado físico, os logs e o procedimento de retomada.

**Pausa histórica em 31/12/2026 · `etasonATV` foi enviado com sucesso; o acesso root e o Linux físico continuam pendentes.** O `bootx` saiu de Recovery e tvOS iniciou em modo normal. O `postinstall` executou e terminou com código `100`; o `sshd` foi iniciado, mas não completou uma sessão, e AFC2 falhou. A antiga retomada previa `--tether-boot` diagnóstico antes de `kloader-9f600000`, agora rebaixada a contingência. O histórico completo está em [`docs/DIARIO-5.md`](docs/DIARIO-5.md).

| Para consultar | Conteúdo |
|---|---|
| [Regras do projeto](AGENTS.md) | Objetivo, histórico contínuo obrigatório, evidências, sanitização, testes e segurança operacional. |
| [Estratégia de substituição](docs/ESTRATEGIA-SUBSTITUICAO.md) | Objetivo Linux-only, rotas comparadas, etapas de boot/NAND/automação, opções de hardware e critérios de aceite. |
| [Diário da sexta fase](docs/DIARIO-6.md) | Boot direto, shell root, prova de `tfp0`, revisão do endereço e wake inconclusivo. |
| [Diário desde o primeiro pedido](docs/DIARIO.md) | Cronologia em UTC, intervenções físicas, comandos, falhas, correções e registros de cada tentativa recuperável. |
| [Fase 4 no Mac e guia de retomada](fase4/README.md) | PWND, `memmove` de duas iBSS e handoffs sem confirmação. |
| [Fase 5 · etasonATV e wake Linux](fase5/README.md) | Root/`tfp0`, `pin`/`stage1`, pausa e retomada com stage1 de uma página. |
| [Diário da quinta fase](docs/DIARIO-5.md) | Instalação, dry-run, `kloader`, diagnóstico AFC2/SSH e pausa com comandos de retomada. |
| [Diário da quarta rodada](docs/DIARIO-4.md) | Histórico completo do trabalho no macOS, incluindo falhas de método e de scripts. |
| [Pesquisa e estratégia](docs/PESQUISA.md) | Quem iniciou Linux nessa revisão, o que depende do sistema Apple, as limitações e os critérios de sucesso. |
| [Guia de reprodução](docs/REPRODUCAO.md) | Como verificar os arquivos, reproduzir os testes e reconstruir o kernel sem modificar a unidade. |
| [Arquivos compilados](saida/) e [manifesto](saida/SHA256SUMS) | Kernel, árvores da placa física e da virtual, configuração e pacote ARM. |
| [Registros](registros/) | Evidências do equipamento, compilação, simulações e testes na VM. Os erros e os arquivos de log vazios das tentativas iniciais foram mantidos. |

## O que ficou na Apple TV

O computador foi pareado com uma `AppleTV3,2`, placa `J33iAP`, chip A5 `0x8947`. A [leitura posterior ao reinício](registros/aparelho-20261230T191626Z.json) identificou a mesma versão Apple `8.4.4 / 12H1006` e confirmou a confiança no computador. O [anúncio de rede](registros/rede-20261230T192621Z.json) voltou a corresponder à identidade Ethernet observada por USB.

Foi criada uma pasta nova, `/Linux-A1469`, no serviço de arquivos Apple File Conduit (AFC). Ela contém `zImage`, `s5l8947x-j33iap.dtb`, `boot-bundle-s5l8947x-j33iap.bin`, `LEIA-ME.txt` e `SHA256SUMS`. As [leituras na cópia](registros/afc-20261230T191140Z.json), [antes do reinício](registros/afc-20261230T191206Z.json) e [após a partida pela tomada](registros/afc-20261230T191628Z.json) confirmaram os mesmos **9.884.830 bytes**. A [verificação final](registros/estado-final.log) confirmou os cinco tamanhos e a sessão de confiança. A pasta é de dados. O firmware, a seleção de partida e a organização das partições não foram modificados. Não foi feito backup dos dados antigos.

**Para uma partida normal nesta unidade**, deixe o micro-USB desconectado ao ligar a alimentação. Aguarde a luz estabilizar antes de conectar o cabo de dados. Durante os testes, reiniciar com o cabo conectado levou ao modo de recuperação. Não selecione Restaurar para testar Linux. A [restauração oferecida pela Apple](https://support.apple.com/pt-br/108897) reinstala o software da Apple.

## O que impede a substituição

A exploração volátil da SecureROM funciona, mas os handoffs manuais para iBSS/iBEC continuam sem execução confirmada. A DRAM externa está desligada na SecureROM, portanto o bundle não pode ser escrito diretamente nesse estágio. O `--tether-boot` completo chega ao XNU e permite root/`tfp0`, mas a contingência `pin`/`stage1` ainda não executou Linux e a variante de 8 KiB foi suspensa pela falha posterior na enumeração do mapa. A próxima etapa documentada é um stage1 de uma página com readback e revalidação do mapa; a rota direta exige nova hipótese antes de outro handoff. Nenhuma imagem de restauração foi enviada.

A instrução do dono é manter o sistema Apple até o substituto funcionar na unidade. Para demonstrar sucesso, será preciso obter uma sessão Linux na placa física, iniciar novamente só pela tomada e confirmar que o novo sistema independe das partes a remover. O perfil atual é de diagnóstico em RAM, com os controladores de armazenamento interno desativados.

## Conferência rápida sem tocar no aparelho

Execute a partir da raiz do projeto. O primeiro comando funciona também na cópia extraída do arquivo de entrega, sem o diretório de trabalho da compilação. O terceiro requer o QEMU ARM.

```bash
python3 testes/evidencias.py
python3 testes/operacoes.py
python3 testes/qemu.py --somente-console
```

O [teste com SSH](registros/teste-20261230-192650.txt) foi feito em uma placa virtual VExpress com um Cortex-A9. A [reconstrução isolada](registros/reconstrucao-20261230T192141Z.log) gerou os mesmos cinco artefatos e o manifesto, byte a byte. Essas verificações validam os arquivos no servidor. O hardware da Apple TV ainda precisa de uma partida Linux própria.
