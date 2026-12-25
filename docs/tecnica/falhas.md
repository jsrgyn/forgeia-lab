# Falhas e recuperação

| Sinal | Causa provável | Procedimento |
|---|---|---|
| Portal não abre | ponte parada | `FORGEIA_ENV=simulation sh lab32 portal` em outro terminal |
| 502 no portal | API reiniciando ou parada | `sh lab32 health`; veja o estado abaixo |
| API encerrada com código 137 | memória esgotada | confira `OOMKilled`; não rode mais de três suítes ao mesmo tempo |
| 429 | limite de sessões | aguarde até um minuto |
| 409 em sequência | duas pessoas ou dois testes na mesma organização | atualize o módulo e repita |
| Execução ou revisão "Indisponível" | executor `tools67` parado | `sh lab32 health`; depois de voltar, repita a execução |
| Trabalho parado em `aguardando` com "Nenhum provedor apto" | não há modelo conectado para a especialidade | conecte um modelo autorizado e use **retomar**, ou cancele |
| Módulo "indisponível" no menu | fechado neste ambiente ou serviço à parte parado | abra o módulo e siga **O que falta** |
| 402 em respostas de IA | limite de gasto | veja **Custos e orçamento → Limites** |
| 423 em respostas de IA | fornecedor revogado ou parada | veja **Governança e emergência** e o fornecedor |
| "Suspenso por emergência" | parada ativa | quem não parou confere os efeitos e retoma |
| Chamado não chega do GLPI | conexão inativa ou sem mapeamento | **Testar sem escrita**, mapear e **Sincronizar** |
| Trace não chega ao destino | destino fora ou fila cheia | as respostas seguem; reenvie depois |
| Ambiente temporário não aparece | falta o comando do operador | `sh efemero95 sync` |
| Autorização some | o conteúdo mudou | peça outra autorização |
| `Revisar inventário antes do backup` | banco mais novo que o código | use a versão do código que criou o banco |
| Índice em Na fila após reinício | tarefa perdida com a API | **Reindexar** |

```sh
. ./engine.sh
docker info --format '{{.Name}}'   # colima-forgeia-lab
docker inspect forgeia33-simulation-api-1 --format '{{.State.OOMKilled}} {{.State.ExitCode}}'
FORGEIA_ENV=simulation sh lab32 up
```

Não apague volumes para resolver falha. Se o banco não subir, faça a cópia do estado e siga o [guia 14](../manuais/14-portabilidade-recuperacao.md).

## Voltar uma mudança

| Mudou | Volte com | Não volta |
|---|---|---|
| Prompt, política, relatório, catálogo | botão do próprio módulo | — |
| Uso de uma versão nova | **Voltar à versão anterior** | efeitos já enviados para fora |
| Código | reverter o commit, recompilar e subir | migração já aplicada |
| Dados | `sh recovery38 restore REF` em banco novo, comparar e decidir a troca | o que foi gravado depois da cópia |

Nunca use `git reset --hard`, `down -v` ou `volume rm` para resolver uma falha.
