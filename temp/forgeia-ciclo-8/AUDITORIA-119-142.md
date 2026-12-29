# Auditoria dos prompts anteriores · etapas 119 a 142

Feita em 29/12/2026 sobre o commit 13172e0, antes de retirar os prompts do ciclo 7 de `temp`.

## Resultado

| Pasta retirada | Etapas | Commits na `main` | Situação registrada |
|---|---|---|---|
| `forgeia-ciclo-7` | 119 a 142 | todas | 24 validadas |

Dos 27 pedidos daquele ciclo, 25 constam como atendidos e 2 como parciais.

## Como foi conferido

- Cada número de etapa foi procurado no histórico da `main`. As 24 têm ao menos um commit e registro próprio em `docs/historico/ciclo-7`, com estado validado. A 136 ficou bloqueada na autorização de pacotes e foi validada depois.
- `main`, `origin/main` e a branch do ciclo 7 apontam para o mesmo commit, pela última informação local do servidor.
- O relatório final e os registros das etapas 141 e 142 foram lidos por inteiro. Os demais, só pelo estado.
- Os testes **não foram repetidos** nesta auditoria. A etapa 143 faz a regressão.
- Os prompts retirados continuam no histórico do Git: `git show 13172e0:temp/forgeia-ciclo-7/MESTRE.md`.

## O que não foi atendido e continua valendo

| Origem | Pendência | Destino |
|---|---|---|
| Pedido 12 | Nomes de menu não testados com pessoas | 169, roteiro 12 |
| Pedido 25 | Agentes React sem modelo que escreva o código | 154 e 162. Aparelho ou emulador continua fora |
| 141 | Instrução escondida em documento, nunca ensaiada até o fim com agente | 156 e 169 |
| 141 | Falhas conhecidas nos pacotes, não conferidas | 168, item 8 |
| 142 | `devkit68` falha desde antes do ciclo 7 | 143, item 4, e correção na 162, com o kit de Programação |
| Limite | Nenhum modelo de linguagem ligado | 150 a 154 |
| Limite | Sem segundo fator | 168, item 5 |
| Limite | Sem login corporativo | Pendente. Exige provedor de identidade |
| Limite | Escolha de modelo só usa a conexão simulada | 154, item 4 |
| Limite | "Demandas atuais" da fábrica de software lê quatro códigos fixos | 167 |
| Limite | Entrada assinada de chamados não mostra o segredo | 165 e 167 |
| Limite | Pasta fixa nos comandos; outra máquina não testada | 168, item 6 |
| Limite | Consentimento do Google Workspace sem botão | Pendente. Exige conta de teste |
| Limite | Regra pendente não pode ser recusada | 167 |
| Limite | Custos e projetos incompletos para quem cuida de um só setor | 144 e 168 |

## Funcionou no teste e falhou no uso

| Problema relatado | Causa provável | Etapa |
|---|---|---|
| Frases quebradas e letras uma embaixo da outra | `overflow-wrap:anywhere` no `body`, com colunas que podem encolher sem limite. O teste antigo media rolagem lateral, e não leitura | 148 |
