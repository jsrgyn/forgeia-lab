# 121 · Homologação e produção nascem vazias

- Estado: validada localmente em 2026-12-25T16:33:19-03:00.
- Base: `bed3df0`, branch `forgeia/ciclo-7-119-142`.

## O que mudou

| Item | Onde |
|---|---|
| Exemplos só na simulação. Fora dela a carga se recusa a rodar | `apps/api/sementes`, [fixtures.py](../../../apps/api/fixtures.py) |
| Migrações sem pessoa nem fábrica em banco novo de homologação e produção | migrações `0002`, `0004` e `0007` |
| `sh lab32 up --zerar`, com conferência de destino, confirmação digitada, cópia testada e retomada | [zerar.py](../../../zerar.py), [profiles32.py](../../../profiles32.py) |
| Instância descartável com criação e remoção por rótulo | [instancia.py](../../../instancia.py), [alvo.py](../../../alvo.py) |
| Kits que são exercício pronto respondem o motivo de não existir fora da simulação | [ambiente.py](../../../apps/api/ambiente.py) |
| Campos de tela sem nome de exemplo preenchido | `apps/web` |
| Faixa: "Simulação · dados de exemplo", "Homologação", "Produção · ensaio isolado" | [server.js](../../../apps/web/server.js) |

Mudar uma migração antiga não afeta quem já a aplicou: o Alembic só a executa em banco novo. A homologação do usuário mantém o que tinha.

## Como repetir

```sh
. ./engine.sh
sh instancia criar staging ensaio
python3 -B tests/vazio121.py ensaio
python3 -B tests/zerar121.py ensaio
sh instancia criar production ensaioprod
python3 -B tests/vazio121.py ensaioprod
sh instancia remover ensaioprod
sh instancia remover ensaio
```

Os dois testes só aceitam instância com o rótulo de descartável.

## Resultado observado

| Critério | Homologação nova | Produção nova |
|---|---|---|
| Tabelas com linha, entre 28 | só `alembic_version` e `heartbeat` | só `alembic_version` e `heartbeat` |
| Leituras: 87 módulos com 5 funções, mais fila, catálogo, execuções, ao vivo e TV | 456, sem erro 500 | 456, sem erro 500 |
| Nome de pessoa ou fábrica de exemplo nas respostas | nenhum | nenhum |
| Carga de exemplos | recusada | recusada |

Na produção a entrada é recusada por desenho. A leitura usou o mesmo aplicativo em outro processo do contêiner, sem essa trava.

As telas foram percorridas com `tests/tela122.mjs`, já com o build da etapa 122: 97 telas em cinco tamanhos, com a faixa certa e sem rolagem lateral. Nove delas mostravam só o formulário, sem aviso de vazio, e foram corrigidas na [122](etapa-122.md).

| `--zerar` | Resultado |
|---|---|
| Simulação, produção, opção desconhecida, ação errada, sem terminal e confirmação errada | Recusado, base idêntica |
| Marcador divergente e falha na cópia | Nada apagado, portal de volta |
| `up` sem o parâmetro | Volume, marcador e cada tabela iguais |
| Interrupção depois de apagar | `up` e `health` avisam que não terminou. Repetir concluiu com zero registros |
| Cópia feita pelo comando | Recuperada em destino isolado, 29 comparações iguais |
| Volumes do usuário | Homologação idêntica antes e depois. Simulação e produção presentes |

| Regressão da simulação, com as imagens desta etapa | Resultado |
|---|---|
| Serviços | 46 suítes novas, 32 antigas, `bi113`, `sec97`, `markdown84`, 4 fluxos, `adapters46`, 6 kits de área e 6 roteiros passaram |
| Repetidos sozinhos | `rag81`, `backlog`, `editor47` e `sec97` falharam com outros testes ao lado, por trava ou versão desatualizada, e passaram isolados |
| Telas, em sequência | 61 de 62 passaram |
| Falhas que já existiam na [119](etapa-119.md) | `devkit68` e `tela36` |

O teste `tela35` aceitava a resposta de outro módulo e foi corrigido. `tela82` recebe o alias que a `tela81` imprime. Testes que gravam na mesma fábrica não podem rodar ao mesmo tempo: a primeira tentativa, com telas e serviços juntos, derrubou `tela103`, `tela104` e `tela107`, que passaram em sequência.

## Limites

- A base zerada não tem usuário e ainda não há tela para criar o primeiro. Zerar a homologação do usuário só faz sentido depois da etapa 124.
- Nenhum agente executou `--zerar` na homologação do usuário.
- `sh instancia remover` apaga também as cópias e as chaves da instância.

## Reversão

Reverta o commit. Uma base zerada volta pela cópia mostrada no fim do comando.
