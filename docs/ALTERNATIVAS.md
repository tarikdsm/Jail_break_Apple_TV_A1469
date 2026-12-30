# A A1469 poderia executar Linux em um aplicativo autorizado?

Verificação de 30 de dezembro de 2026. O objetivo principal é o kernel na própria Apple TV. Esta consulta testa uma hipótese separada, a de o sistema Apple hospedar uma máquina virtual ou um programa de usuário que resolva parte do problema.

**Conclusão.** Não encontrei um canal documentado para instalar e executar esse aplicativo na A1469 com o sistema original. A pergunta tem duas partes. É preciso que a Apple TV aceite o aplicativo e que o aplicativo consiga executar um kernel convidado. A primeira condição já não se cumpre nos canais verificados.

## Compatibilidade verificada

| Possibilidade | Evidência e resultado |
|---|---|
| Identificação correta | A [tabela de modelos](https://support.apple.com/pt-br/101605) separa a A1469, Apple TV de 3ª geração Rev. A, da Apple TV 4K de 3ª geração. A [consulta USB](../fase2/registros/placa-20261230T200133Z.json) confirma `AppleTV3,2`, `J33iAP` e `12H1006`. |
| App Store | A [Apple explica que a 3ª geração só pode atualizar os aplicativos incluídos](https://support.apple.com/pt-br/102348). A [geração de 2015 que introduziu o tvOS e seu SDK](https://www.apple.com/newsroom/2015/09/09Apple-Brings-Innovation-Back-to-Television-with-The-All-New-Apple-TV/) usa um processador A8. A unidade testada tem um A5. |
| Perfis, aplicativos próprios e linguagens de script | Nos [requisitos do Apple Configurator](https://support.apple.com/pt-br/guide/apple-configurator-mac/cadbf9a73b/mac), a operação para a 3ª geração fica restrita aos perfis. No material dessa geração não encontrei uma interface suportada para instalar um interpretador Python, um navegador programável, um aplicativo WebKit próprio ou um emulador. O funcionamento de serviços internos de conteúdo não implica um ambiente de execução de terceiros. |
| VM ou emulador de sistema completo | O [exemplo de virtualização da Apple](https://developer.apple.com/documentation/virtualization/running-gui-linux-in-a-virtual-machine-on-a-mac) exige um Mac. A [ficha do UTM SE](https://apps.apple.com/us/app/utm-se-retro-pc-emulator/id1564628856) cita, entre outras plataformas, iOS e iPadOS 15 ou posterior. Não lista a Apple TV A1469. Mesmo uma VM bem-sucedida ainda dependeria do sistema hospedeiro. |
| Programa de espaço de usuário | O [iSH Shell](https://apps.apple.com/us/app/ish-shell/id1436902243) exige, entre outras plataformas, iOS ou iPadOS 11 ou posterior, sem suporte declarado para a A1469. Um ambiente de shell que traduz chamadas de sistema executa programas de usuário. Por si só, essa modalidade não cumpre a meta de executar o kernel Linux da placa. |
| Arquivos transferidos por micro-USB | A [ficha técnica da 3ª geração](https://support.apple.com/pt-br/112429) descreve a porta para serviço e suporte. O AFC pareado aceitou os cinco arquivos da primeira etapa. Nos ensaios o sistema da Apple permaneceu como responsável pela partida. Consulte o [diário da primeira fase](DIARIO.md). |

## Uso possível como receptor

O [guia da Apple de 2015, página 26](https://cdsassets.apple.com/live/6GJYWVAV/user/ma1704_macbook_retina_12_inch_early2015_essentials.pdf#page=26) cita especificamente o modelo A1469 para AirPlay ponto a ponto a partir do Software Apple TV 7.0. A [ficha da própria geração](https://support.apple.com/pt-br/112429) também documenta reprodução de mídia proveniente de Mac ou PC com iTunes e a saída HDMI. São dados históricos. A interoperabilidade atual depende do aplicativo de origem, formato, rede, disponibilidade dos serviços e dispositivo transmissor. Não validei reprodução com uma televisão, remetente AirPlay ou conta pessoal.

Para aproveitar a caixa como receptor, o servidor Linux pode continuar hospedando a mídia. Um cliente compatível faria a reprodução ou o espelhamento pela Apple TV. Nesse arranjo o Linux permanece no servidor. Nada foi transmitido, nenhuma conta foi configurada e nenhum serviço novo foi exposto na rede local.

## Escopo da verificação

O levantamento comparou as fichas da Apple TV e dos dois programas, a disponibilidade da App Store, o escopo do Configurator, os requisitos das APIs de virtualização e os guias históricos de AirPlay. A página inicial antiga de virtualização não forneceu conteúdo utilizável no primeiro acesso. A documentação específica para Linux no Mac permitiu confirmar o requisito. Não houve teste de instalação de aplicativo incompatível. Uma via nativa requer uma etapa de inicialização reconhecida por esta revisão, descrita em [Vias oficiais](VIAS-OFICIAIS.md).
