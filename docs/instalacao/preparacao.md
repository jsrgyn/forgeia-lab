# Preparação da máquina

Faça uma vez por computador. No fim, as imagens estão construídas e qualquer um dos três ambientes pode subir.

## Requisitos

| Item | Valor |
|---|---|
| Computador | Mac com processador Apple (arm64). Linux e Windows não são suportados pelos comandos deste repositório |
| Pasta | Qualquer uma, em disco APFS, sem dois-pontos nem vírgula no caminho. Os comandos conferem se ela é a deste projeto |
| Memória | 4 GB livres para a máquina virtual |
| Disco | 15 GB livres para começar. Com o uso, a máquina virtual pode chegar a 60 GB |
| Rede | Na preparação. Depois, só para falar com um provedor de IA que você cadastrar |
| Ferramentas | Colima, Docker CLI, plugin Compose, Python 3.12 ou superior, Git, OpenSSL e curl. Node 22 ou superior só para os testes de tela |
| Permissão | A do dono da pasta. Nenhum comando usa `sudo` |

## 1. Instalar as ferramentas

```sh
brew install colima docker docker-compose python node git
```

Resultado esperado: o Homebrew termina sem erro.
Para confirmar: `colima version && docker --version && python3 --version`.
Se falhar: rode `brew doctor` e siga as instruções dele.

## 2. Entrar na pasta

```sh
sh dispositivo
```

Rode com o terminal já na pasta do projeto. No VS Code, Terminal → Novo terminal abre nela. Em outro terminal, digite `cd `, arraste a pasta para a janela e tecle Enter.

Resultado esperado: a pasta do projeto, o local da máquina virtual e a lista do que falta. Na primeira vez há pendências: os passos seguintes as resolvem.
Se aparecer `Esta pasta não é a raiz do ForgeIA Lab`: entre na pasta certa e repita.

## 3. Criar as pastas e chaves locais

```sh
sh prepare
```

Resultado esperado: a versão do Docker Compose na última linha.
Para confirmar: `ls .local/share` mostra `admin`, `app` e `init.sql`.
Se aparecer `Restaurar segredos originais antes de continuar`: a máquina já foi preparada e falta um arquivo. Recupere o original de uma cópia. Não crie outro sobre um banco que existe.

> As pastas `.local` e `.l` guardam chaves e cópias. A máquina virtual fica dentro de `.l` ou, se o caminho for longo demais para o macOS, em `.forgeia` na sua pasta de usuário. `sh dispositivo` mostra o local. Não vão para o Git. Não apague nem compartilhe.

## 4. Ligar a máquina virtual exclusiva

```sh
sh start-vm
```

Cria ou liga a máquina `forgeia-lab`, com 2 processadores, 4 GB de memória e disco de até 60 GB, que só ocupa no Mac o que for usado. Repita depois de reiniciar o Mac. Para um disco maior, desligue a máquina e informe o tamanho: `sh start-vm 90`. Ele só cresce.

Resultado esperado: o Colima termina com `done`.

## 5. Conferir o destino

Faça esta conferência sempre que abrir um terminal.

```sh
(. ./engine.sh && docker context show && docker info --format '{{.Name}}')
```

Resultado esperado: `colima-forgeia-lab` nas duas linhas. Só prossiga com esse nome.
Se aparecer `Socket exclusivo indisponível`: a máquina virtual está parada. Volte ao passo 4.

## 6. Baixar os pacotes conferidos

Cada pacote tem o código de conferência gravado no repositório. Um arquivo diferente é recusado.

```sh
sh prepare43 && sh prepare63 && sh prepare64
sh prepare67 && sh prepare69 && sh prepare66
```

| Comando | Traz |
|---|---|
| `prepare43` | Bibliotecas de API e MCP |
| `prepare63`, `prepare64` | Imagem e vídeo |
| `prepare67` | Serviço de ferramentas técnicas, React e React Native. É o mais demorado |
| `prepare69` | Fontes, extraídas do pacote baixado por `prepare67` |
| `prepare66` | Serviço de documentos |

Resultado esperado: cada conferência termina com `OK`.
Se falhar por rede: repita o mesmo comando. O que já foi baixado é reaproveitado.

## 7. Construir as imagens

Na primeira vez, com rede:

```sh
sh lab32 build --rede
```

Este comando também monta a imagem do banco, com a busca por significado. O código-fonte é conferido antes de compilar.

Nas seguintes, sem rede:

```sh
sh lab32 build
```

Para confirmar: `cat .local/share/33/python.id .local/share/33/web.id .local/share/33/db.id` mostra três códigos que começam com `sha256:`.
Se falhar em `COPY .local/deps…`: falta um pacote do passo 6.
Se aparecer `A imagem do banco ainda não existe nesta versão`: rode uma vez com `--rede`.
Se falhar em `pip` ou `npm` sem rede: rode uma vez com `--rede`.

Os três ambientes usam as mesmas imagens. Construir não altera nenhum ambiente no ar: a versão só entra quando você roda `sh lab32 up`.

## Próximo passo

[Simulação](../../SUBIR-SIMULADO.md), [homologação](../../SUBIR-HOMOLOGACAO.md) ou [produção](../../SUBIR-PRODUCAO.md).
