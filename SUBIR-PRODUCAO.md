# Subir a produção, passo a passo

Ambiente com as regras de uso real. Nasce vazio, recusa dados de exemplo e nunca aceita `--zerar`. Hoje serve para ensaio na própria máquina.

> ⚠️ **Não use com dados reais.** A plataforma ainda não atende às condições de [o que impede o uso real](#o-que-impede-o-uso-real). Liberar o uso real é decisão de pessoas, registrada por Produto, Engenharia, QA e Operações.

Para ensaiar sem criar o ambiente definitivo, use uma [instância descartável](docs/instalacao/operacao.md#instância-descartável): `sh instancia criar production ensaio`. Os passos são os mesmos.

## Neste computador

Faça isto antes de tudo, em cada computador novo e sempre que um comando falhar. O projeto roda em qualquer pasta de um Mac com processador Apple. Não é preciso criar unidade, formatar disco nem repetir o nome das pastas de outro computador.

1. Abra o terminal já na pasta do projeto. No VS Code, com o projeto aberto, use Terminal → Novo terminal. Em outro terminal, digite `cd `, arraste a pasta do projeto para a janela e tecle Enter. Para conferir, `ls dispositivo` responde `dispositivo`.

   Todos os comandos deste guia rodam nessa pasta, inclusive os do segundo e do terceiro terminal.

2. Confira o computador:

   ```sh
   sh dispositivo production
   ```

   O comando só confere. Ele mostra a pasta do projeto, o local da máquina virtual e cada pendência com o comando que a resolve.
3. Resolva as pendências de cima para baixo, com os [comandos abaixo](#comandos-para-resolver-as-pendências), e repita até aparecer `Pronto para subir`.

| Fique ciente | Por quê |
|---|---|
| Cada computador tem produção e dados próprios | Usuários, fábricas e demandas ficam na máquina virtual. O Git leva só o programa |
| Desligue antes de desconectar um disco externo: `(. ./env.sh && colima stop --profile forgeia-lab)` | Tirar o disco com a máquina virtual ligada pode travá-la |
| O disco do projeto precisa ser APFS, o formato padrão do Mac | Em exFAT e parecidos, as chaves ficam sem proteção |
| Não apague `.local`, `.l` nem a pasta que aparece em `Máquina virtual` | Ali estão as chaves, as cópias e os dados |

### Comandos para resolver as pendências

Rode na pasta do projeto, nesta ordem, só os que `sh dispositivo production` pedir.

**A máquina virtual travou.** O primeiro comando força o desligamento e o segundo liga de novo. O disco dela não é apagado:

```sh
(. ./env.sh && colima stop --profile forgeia-lab --force)
sh start-vm
```

**O disco da máquina virtual está quase cheio.** Desligue e ligue com mais espaço. O disco só cresce, e os dados continuam nele. Enquanto ela está desligada, todos os ambientes deste computador ficam fora do ar:

```sh
(. ./env.sh && colima stop --profile forgeia-lab)
sh start-vm 60
```

Se já tiver 60 GB, use o número que `sh dispositivo` mostrar.

**Já havia produção nesta máquina virtual.** Faça uma cópia antes de subir, porque `up` muda o banco e não tem volta:

```sh
(. ./engine.sh && docker start forgeia33-production-db-1)
FORGEIA_ENV=production sh recovery38 backup
```

Se aparecer `No such container`, não há produção anterior nela: siga adiante. Com qualquer outro erro, pare e não rode `up`.

**Faltam imagens.** Com internet, baixe os pacotes e construa. É a parte mais demorada:

```sh
sh prepare43 && sh prepare63 && sh prepare64
sh prepare67 && sh prepare69 && sh prepare66
sh lab32 build --rede
```

**Faltam as ferramentas técnicas ou o navegador dos agentes.** São opcionais, e o resto sobe sem eles. Para tê-los, com internet, rode `sh prepare67` e suba de novo. Se `prepare67` falhar, confira antes o espaço com `sh dispositivo`.

**O certificado venceu.** Ele vale 7 dias:

```sh
FORGEIA_ENV=production sh lab32 rotate-tls
```

**Confira de novo.** Resultado esperado: `Pronto para subir`.

```sh
sh dispositivo production
```

**`up` falhou.** Não abra o portal antes de resolver:

| Mensagem | O que fazer |
|---|---|
| `dependency failed to start: container …-db-1 is unhealthy` | O banco não subiu, e nada depois dele sobe. Rode `sh dispositivo production`. Se o disco estiver em ordem, leia o motivo: `(. ./engine.sh && docker logs --tail 20 forgeia33-production-db-1)` |
| `No space left on device` ou `O disco da máquina virtual tem só …` | [Aumente o disco da máquina virtual](#comandos-para-resolver-as-pendências) |
| `container … is not running`, no portal | O ambiente não está no ar. Só abra o portal depois que `health` mostrar tudo `healthy` |
| `TLS connect error`, no `curl` | O portal está fechado ou o ambiente não subiu. Deixe o portal aberto em outro terminal e repita |
| `Found orphan containers` | Só um aviso: um serviço opcional ficou de fora. Não use `--remove-orphans` |

## Antes de começar

| Situação | O que fazer |
|---|---|
| Primeira vez neste computador | Faça a [preparação](docs/instalacao/preparacao.md) inteira. Ela instala as ferramentas e constrói as imagens |
| O computador foi reiniciado | Ligue a máquina virtual com o comando abaixo |
| Já está tudo ligado | Só confira o destino |

```sh
sh start-vm
(. ./engine.sh && docker info --format '{{.Name}}')
```

Resultado esperado: `colima-forgeia-lab` na última linha. Com outro nome, pare.

## Pré-requisitos

| Item | Condição |
|---|---|
| Máquina | [Preparação](docs/instalacao/preparacao.md) concluída |
| Versão | A mesma imagem que passou pela homologação, sem construir de novo |
| Aprovação | Decisão de QA para a versão, tomada por quem não a escreveu |
| Janela | Horário combinado com Operações |
| Volta | Imagem anterior e cópia testada do banco |

## Capacidade

Valores medidos na máquina virtual de 2 processadores e 4 GB estão em [desempenho medido](docs/especificacao/tecnica.md#desempenho-medido). Meça com o seu volume antes de decidir o tamanho do servidor.

Cada serviço principal tem limite de 384 MB de memória. A API usa até 1,5 processador; os outros, até 0,75. Quem grava na mesma fábrica ao mesmo tempo espera a vez. As telas que leem a fábrica inteira atendem três consultas por vez; as outras esperam até 5 segundos.

## 1. Conferir a versão

```sh
(. ./engine.sh && docker info --format '{{.Name}}')
cat .local/share/33/python.id .local/share/33/web.id
(. ./engine.sh && docker inspect forgeia33-staging-api-1 --format '{{.Image}}')
```

Resultado esperado: `colima-forgeia-lab`, e a imagem da homologação igual ao primeiro código.
Se forem diferentes: pare. A versão a subir não é a que foi testada.

## 2. Preparar chaves e certificado

Só na primeira vez:

```sh
export FORGEIA_ENV=production
sh lab32 prepare
sh recovery38 init
```

| Segredo | Onde fica |
|---|---|
| Senhas do banco, chave mestra das fábricas e certificado | `.local/share/33/production/` |
| Chave das cópias | `.local/recovery-keys/production/` |

Os segredos entram nos serviços como arquivo, nunca como variável. Não abra, não copie para outro ambiente e não envie ao Git. Guarde uma cópia da chave das cópias em outro lugar: sem ela, a cópia não abre.

O certificado é local e vale 7 dias. Para renovar: `sh lab32 rotate-tls && sh lab32 up`.

## 3. Copiar antes de alterar

Pule se for a primeira subida.

```sh
export FORGEIA_ENV=production
sh recovery38 backup
sh recovery38 test REF
sh recovery38 restore REF
```

`REF` é o campo `ref` que `backup` mostra. Resultado esperado: `Restauração verificada`. Uma cópia que não foi restaurada não conta.

## 4. Subir

```sh
export FORGEIA_ENV=production
sh lab32 validate && sh lab32 up && sh lab32 health
```

Em outro terminal, que permanece aberto:

```sh
FORGEIA_ENV=production sh lab32 portal
```

Confirme em um terceiro:

```sh
d=.local/share/33/production
if test -f "$d/certificate"; then d="$d/$(cat "$d/certificate")"; fi
curl --noproxy '*' --cacert "$d/tls_cert" https://127.0.0.1:4234/api/readiness
```

Resultado esperado: `{"ready":true}`.

## 5. Primeiro acesso

```sh
FORGEIA_ENV=production sh lab32 convite
```

Abra https://127.0.0.1:4234/primeiro-acesso, cole o convite e cadastre o dono. As regras são as mesmas da [homologação](SUBIR-HOMOLOGACAO.md#5-gerar-o-convite).

## 6. Conferir e aprovar

1. `sh lab32 health` e https://127.0.0.1:4234/status sem alerta.
2. O dono entra. Uma conta que não existe é recusada.
3. Operações registra a versão, a cópia e a hora. Quem escreveu a versão não aprova.

## Atualizar

1. Atualize antes a homologação e termine a [conferência](SUBIR-HOMOLOGACAO.md#conferência-depois-de-subir) dela. As imagens são construídas lá, nunca aqui.
2. Faça a cópia do passo 3.
3. Confira a versão, como no passo 1.
4. `FORGEIA_ENV=production sh lab32 validate && FORGEIA_ENV=production sh lab32 up && FORGEIA_ENV=production sh lab32 health`.
5. Feche e abra o portal.

Os cadastros permanecem. O `up` atualiza o esquema do banco, e isso não se desfaz: para voltar, use a cópia.

## Voltar

| O que voltar | Como | Cuidado |
|---|---|---|
| Serviço parado | `sh lab32 up` | Nenhum dado muda |
| Versão | [Voltar a versão](docs/instalacao/operacao.md#voltar-a-versão) | O esquema do banco não volta junto |
| Dados | `sh recovery38 restore REF` | A cópia abre em banco separado. O que foi gravado depois dela não está nela |

Pare na hora se aparecer `Destino divergente`, se uma imagem for diferente da homologada, se alguém vir dado de outra fábrica ou se a conferência de saúde falhar: Ctrl+C no portal e `sh lab32 stop`. Os dados ficam preservados.

## O que impede o uso real

| Assunto | O que falta | Quem decide |
|---|---|---|
| Segundo fator | Não existe. A senha é a única prova de identidade | Segurança |
| Login corporativo | Não há OIDC nem SAML | Segurança |
| Modelo de IA | Nenhum vem ligado, e nenhum foi provado com o serviço real. Falta cadastrar a conexão, aprovar os termos e medir a qualidade das entregas | Produto e Engenharia |
| Endereço e certificado | Só endereço local e certificado local de 7 dias | Infraestrutura |
| Servidor | Uma máquina, sem alta disponibilidade | Infraestrutura |
| Cópia fora da máquina | As cópias ficam no mesmo disco | Operações |
| Cofre de chaves | As chaves são arquivos locais | Segurança |
| Vigilância | Não há alerta externo nem plantão | Operações |
| E-mail e integrações | E-mail, Slack, APIs e PostgreSQL foram provados só contra servidores de teste | Produto |
| Dados pessoais | Falta parecer jurídico e do encarregado de dados | Jurídico |
| Dependências | Falta conferência periódica de falhas conhecidas nos pacotes | Segurança |

Para escolher onde hospedar, veja o tutorial [escolher hospedagem](docs/tutoriais/escolher-hospedagem.md).
