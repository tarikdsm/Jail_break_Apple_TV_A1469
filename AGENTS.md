# Regras do projeto Apple TV A1469

## Objetivo vigente

Substituir o sistema Apple por Linux nativo, com boot automático e raiz persistente na NAND. Não apresentar VM, dual boot ou bootstrap que execute XNU como se fosse a substituição concluída. A arquitetura e os gates estão em `docs/ESTRATEGIA-SUBSTITUICAO.md`.

## Histórico contínuo e obrigatório

1. **Alimentar o histórico durante o trabalho, não apenas ao concluir.** Registrar cada ação relevante assim que ocorrer: pesquisa que muda uma decisão, implementação, compilação, teste, comando físico, intervenção do usuário, falha, recuperação, pausa e retomada.
2. Manter um diário da fase atual em `docs/`. O registro atual é `docs/DIARIO-6.md`; ao iniciar outra fase, criar o diário correspondente e ligá-lo em `README.md`.
3. Atualizar no mesmo ciclo de trabalho os documentos de estado afetados: diário da fase, `README.md`, `00-RELATORIO.md`, o README da fase e a estratégia quando houver mudança de rumo. Não deixar instruções antigas parecerem o próximo passo atual.
4. **Antes de qualquer pausa ou interrupção**, registrar o último estado conhecido, processos ainda ativos, ação seguinte e bloqueios. Não depender da memória da conversa.
5. Para cada comando no aparelho ou alteração de artefato, preservar quando disponível: data UTC, comando, arquivo de log, código de saída, hashes e tamanho dos binários, identidade da placa e evidência produzida. Não editar o resultado histórico para transformar falha em sucesso.
6. Separar explicitamente:
   - código escrito;
   - compilação concluída;
   - teste offline ou em QEMU;
   - envio ao aparelho;
   - execução confirmada no aparelho;
   - boot físico, persistência, boot automático e substituição concluída.
7. Não usar retorno zero, upload concluído, saída de Recovery ou existência de arquivo como prova de execução sem evidência adicional. Registrar “inconclusivo” quando faltar a prova.
8. Logs públicos não podem conter ECID, NONC, SRNM, número de série, UDID, endereços individuais ou segredos. Sanitizar na origem quando possível e verificar antes de versionar. Manter firmware e dados privados em `.trabalho/`.
9. Após mudanças, executar os testes existentes relacionados, conferir links locais e `git diff --check`. Registrar o número de verificações e qualquer falha. Não declarar concluído com testes vermelhos ou implementação parcial.
10. Não apagar registros de erros. Correções posteriores devem explicar a nova evidência e manter a cronologia. Não corrigir bugs alheios à tarefa sem necessidade; documentar a pendência.

## Segurança operacional

- Começar com leitura e diagnóstico. Não executar restore, demote, formatação, escrita de boot blocks, mudança de partições ou remoção do sistema Apple fora dos gates documentados.
- Não repetir automaticamente exploit, wake, handoff ou escrita que acabou de falhar. Primeiro preservar o log e identificar uma nova hipótese ou instrumento.
- Não alterar o NVRAM sem registrar o valor anterior, o novo valor e o motivo.
- O usuário possui Arduino e/ou Raspberry Pi que podem ser considerados como ferramentas auxiliares opcionais, nunca como requisito presumido sem comparar as demais rotas.
