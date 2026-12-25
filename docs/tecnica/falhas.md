# Falhas e recuperação

| Sinal | Causa provável | Procedimento |
|---|---|---|
| Portal não abre | ponte parada | `FORGEIA_ENV=simulation sh lab32 portal` em outro terminal |
| 502 no portal | API reiniciando ou parada | `sh lab32 health`; veja o estado abaixo |
| API encerrada com código 137 | memória esgotada | confira `OOMKilled`; não rode mais de três suítes ao mesmo tempo |
| 429 | limite de sessões | aguarde até um minuto |
| 409 em sequência | duas pessoas ou dois testes na mesma organização | atualize o módulo e repita |
| Índice em Na fila após reinício | tarefa perdida com a API | **Reindexar** |

```sh
. ./engine.sh
docker info --format '{{.Name}}'   # colima-forgeia-lab
docker inspect forgeia33-simulation-api-1 --format '{{.State.OOMKilled}} {{.State.ExitCode}}'
FORGEIA_ENV=simulation sh lab32 up
```

Não apague volumes para resolver falha. Se o banco não subir, faça a cópia do estado e siga o [guia 14](../manuais/14-portabilidade-recuperacao.md).
