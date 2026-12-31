# Continuação no MacBook · IOKit

> **Documento histórico da preparação da fase 3. Para retomar o trabalho, use [o guia da fase 4](../../fase4/README.md).** A fase 4 obteve PWND e aprovou a sonda em SRAM, mas demonstrou que a DRAM externa está desligada na SecureROM. **Não execute o `boot` direto para `0x8fe00000` descrito abaixo.** O `memmove` das iBSS foi comprovado; os handoffs não confirmaram iBSS/iBEC. A alternativa persistente com `etasonATV` exige autorização específica antes de qualquer escrita na NAND.

**Responsável por esta parte: Kimi K3.1 Pro, com intervenções físicas do proprietário.** Este guia continuou a fase 3 após as tentativas Linux sem `PWND`. A compilação IOKit ainda não havia sido executada no Mac quando o texto foi preparado; ela já ocorreu na fase 4.

## Requisitos

- MacBook com Xcode Command Line Tools: `clang`, `make`, `xcrun` e Python 3.
- O arquivo `AppleTV-A1469-fase3-macos.zip` extraído preservando a estrutura.
- Cabo micro-USB direto, fonte e controle remoto. HDMI não é necessário.
- Não abrir Blackb0x, iTunes/Finder restore ou qualquer opção **Restaurar/Install Jailbreak**.

Se as ferramentas de desenvolvimento não existirem, instale as ferramentas oficiais da Apple com `xcode-select --install`. Não é necessário Homebrew, PyUSB nem libusb instalado pelo usuário.

## 1. Conferir e compilar

Na raiz extraída do projeto:

```bash
shasum -a 256 -c MANIFESTO.sha256
bash fase3/scripts/preparar-macos.sh
bash fase3/scripts/verificar-macos.sh
```

O primeiro comando compila:

- `fase3/saida/macos/gaster`, usando IOKit;
- `fase3/saida/macos/a1469-loader`, usando o `lilirecovery` no commit fixado.

Ele grava `fase3/registros/macos-preparacao-*.log`. Se a compilação falhar, preserve o log e não execute o exploit.

## 2. Entrar em SecureROM DFU

1. Desligue a fonte por 10 segundos e conecte o micro-USB diretamente ao Mac.
2. Religue e use **DOWN+MENU** até o LED piscar rapidamente.
3. Na transição seguinte, use **MENU+PLAY/PAUSE** até o novo piscar rápido.
4. O LED pode voltar ao padrão anterior ao soltar. O critério é DFU `05ac:1227`, não o LED.

Não conecte HDMI e não selecione Restaurar.

## 3. Obter PWND com IOKit

```bash
sudo -v
sudo python3 fase3/scripts/carregador.py pwn-gaster --duracao 120
```

O resultado exigido é `Now you can boot untrusted images.` e relatório `resultado: aprovado`. Se a unidade desaparecer ou for para Recovery, desligue por 10 segundos, repita DFU e tente novamente. O gaster repete estágios automaticamente; cada chamada do carregador tem limite de 120 s e gera `.log` e `.json`.

**Não prossiga se `PWND:[checkm8]` não for confirmado.**

## 4. Executar a sonda

```bash
sudo python3 fase3/scripts/carregador.py probe
```

A sonda tem 14 bytes e não acessa periféricos. O utilitário escreve e relê o código em SRAM, executa `R0 XOR 0xa1469003` e exige:

```text
EXEC retorno=0xb372c67b esperado=0xb372c67b
SONDA_APROVADA
```

Esse é o primeiro teste que comprova execução própria sem alterar o armazenamento.

## 5. Carregar o Linux

Somente depois da sonda aprovada:

```bash
sudo python3 fase3/scripts/carregador.py boot --confirmar
```

O loader verifica o SHA-256 `027ef53e6c4f18bfd6b955b0b1579e5718eec70be5936fe949c962017f3d922a`, grava os 4.630.176 bytes em `0x8fe00000`, relê cada bloco e só então solicita o salto. O limite dessa ação é de 600 s.

O estado `transporte_verificado_salto_solicitado` **não comprova Linux**. É preciso encontrar o console da unidade:

```bash
ls /dev/cu.usbmodem* /dev/tty.usbmodem* 2>/dev/null
```

Se aparecer um dispositivo serial CDC, abra-o a 115200 baud, por exemplo:

```bash
screen /dev/cu.usbmodemXXXX 115200
```

O initramfs também prevê `usb0` em `10.55.0.2/24`; o host pode usar `10.55.0.1/24`. A chave privada do proprietário não acompanha o ZIP e não é necessária para o console serial.

## 6. Devolver evidências ao projeto

Copie os novos `fase3/registros/*` e os logs de compilação de volta ao diretório principal. Não apague tentativas falhas. O resultado físico só será registrado como sucesso quando houver console Linux com:

- modelo `S5L8947X j33iap`;
- versão `7.3.11-a1469-r2`;
- arquitetura `armv7l`;
- diagnóstico de memória, interrupções e temporizadores;
- ausência de `/dev/mtd0` e `/dev/nand0`.

Depois disso, ainda será necessária uma segunda partida a frio para avaliar autonomia.

## Proibições deste caminho

Não use `demote`, `decrypt`, `kbag`, `-d`, `-f`, `flash-nor`, `idevicerestore`, `Install Jailbreak` ou montagem de `disk0s1s1/disk0s1s2`. Não remova o sistema Apple durante o ensaio.
