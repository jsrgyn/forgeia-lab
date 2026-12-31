# Subir a simulação, passo a passo

Ambiente para conhecer a plataforma. Traz duas fábricas de exemplo, uma de software e uma agência de marketing, com pessoas, agentes e demandas inventados. Não tem senha. Os serviços de fora são simulados.

## Antes de começar

O projeto roda em qualquer pasta de um Mac com processador Apple. Nos comandos, troque `CAMINHO` pelo caminho onde ele está. Para conferir o computador e ver o que falta: `sh dispositivo simulation`.

| Situação | O que fazer |
|---|---|
| Primeira vez neste computador | Faça a [preparação](docs/instalacao/preparacao.md) inteira. Ela instala as ferramentas e constrói as imagens |
| O computador foi reiniciado | Ligue a máquina virtual com o comando abaixo |
| Já está tudo ligado | Só confira o destino |

```sh
cd "CAMINHO/forgeia-lab"
sh start-vm
(. ./engine.sh && docker info --format '{{.Name}}')
```

Resultado esperado: `colima-forgeia-lab` na última linha. Com outro nome, pare.

## Subir pela primeira vez

Terminal 1:

```sh
cd "CAMINHO/forgeia-lab"
export FORGEIA_ENV=simulation
sh lab32 prepare
sh lab32 validate && sh lab32 up && sh lab32 health
```

| Comando | Faz |
|---|---|
| `prepare` | Cria a pasta e as chaves deste ambiente. Só na primeira vez |
| `validate` | Confere a configuração. Não altera nada |
| `up` | Aplica o esquema do banco, carrega os exemplos e sobe os serviços |
| `health` | Lista a situação de cada serviço |

Resultado esperado: `health` mostra `db`, `api`, `worker`, `web`, `data48`, `mcp60`, `office66` e `tools67` como `healthy`.
Se `prepare` falhar com `FileExistsError`: o ambiente já foi preparado. Siga para `validate`.

## Abrir

O portal fica em um segundo terminal, que permanece aberto:

```sh
cd "CAMINHO/forgeia-lab"
FORGEIA_ENV=simulation sh lab32 portal
```

1. Abra http://127.0.0.1:4232.
2. Escolha uma pessoa de exemplo.
3. Confira a faixa de simulação no topo e o painel da fábrica.

Para confirmar pelo terminal:

```sh
curl --noproxy '*' -fsS http://127.0.0.1:4232/api/readiness
```

Resultado esperado: `{"ready":true}`.

## Quem é quem nos exemplos

| Fábrica | Autoria | Produto | Engenharia | QA | Operações |
|---|---|---|---|---|---|
| Aurora | Lia | Ana | Rui | Carla | Davi |
| Boreal | Eva | Bia | Bruno | Ivo | Teo |

Ana administra Aurora e Bia administra Boreal. Quem é de uma fábrica não vê a outra. Para trocar de pessoa, clique no nome no topo e saia.

Comece pelo [primeiro projeto](docs/tutoriais/primeiro-projeto.md) ou por outro [tutorial](docs/tutoriais/README.md).

## Parar

1. No terminal do portal, Ctrl+C.
2. No outro:

```sh
FORGEIA_ENV=simulation sh lab32 stop
```

Os dados permanecem. Para voltar, use `sh lab32 up` e `sh lab32 portal`.

## Atualizar

```sh
sh lab32 build
FORGEIA_ENV=simulation sh lab32 up
```

Se aparecer `A imagem do banco ainda não existe nesta versão`, rode uma vez, com internet: `sh lab32 build --rede`.

Feche e abra o portal. Os registros que você criou permanecem.

## Se algo falhar

Veja [diagnóstico](docs/instalacao/operacao.md#diagnóstico).
