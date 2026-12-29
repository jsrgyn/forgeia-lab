# Falhas e recuperação

Os comandos abaixo rodam na pasta do projeto. Troque `simulation` por `staging` ou `production` conforme o ambiente. O uso normal dos comandos está em [Operação](../instalacao/operacao.md).

| Sinal | Causa provável | Procedimento |
|---|---|---|
| Portal não abre | a ponte com o navegador está parada | `FORGEIA_ENV=simulation sh lab32 portal` em outro terminal |
| 502 no portal | API reiniciando ou parada | `FORGEIA_ENV=simulation sh lab32 health` |
| 503 com aviso de banco ocupado | consulta longa ou muitas gravações | espere e repita; nada foi gravado |
| API encerrada com código 137 | memória esgotada | confira `OOMKilled` com os comandos abaixo e feche o que não usa |
| 429 | pedidos demais em um minuto | aguarde até um minuto |
| 409 em sequência | outra pessoa gravou no mesmo item | atualize a tela e repita |
| Verificação técnica "Indisponível" | serviço `tools67` parado | `FORGEIA_ENV=simulation sh lab32 health`; depois repita a execução |
| Trabalho parado com "Nenhum provedor apto" | não há modelo conectado para a especialidade | conecte um modelo autorizado e retome, ou cancele |
| Tela diz que o módulo está indisponível | fechado neste ambiente ou serviço opcional parado | leia na própria tela o motivo e o que falta |
| 402 em respostas de IA | limite de gasto | veja **Inteligência artificial → Custos** |
| 423 em respostas de IA | fornecedor revogado ou parada de emergência | veja **Governança → Segurança e privacidade** e **Governança → Autonomia e emergência** |
| Trabalho suspenso por emergência | parada ativa | outra pessoa confere os efeitos e retoma |
| Chamado não chega do GLPI | conexão inativa ou sem mapeamento | confira a conexão em **Atendimento → Incidentes e mudanças** |
| Rastro não chega ao destino | destino fora do ar ou fila cheia | as respostas seguem; reenvie depois |
| Ambiente temporário não aparece | falta o comando de quem opera | `sh efemero95 sync` |
| "O serviço de saída não está no ar" em Conexões | serviço `saida` fora do ar; o resto funciona | `FORGEIA_ENV=staging sh lab32 health`; depois `sh lab32 up` |
| "Credencial precisa ser cadastrada de novo" | a base veio de outra instalação ou a chave da saída mudou | quem administra cadastra a chave outra vez |
| "O nome do destino aponta para uma rede interna" | o endereço resolve para dentro da máquina ou da rede local | confira o nome; não há como liberar |
| Autorização some | o conteúdo mudou | peça outra autorização |
| `Revisar inventário antes do backup` | banco mais recente que o código | use a versão do código que criou o banco |
| Base de conhecimento parada depois de reiniciar | a indexação se perdeu com a API | peça para indexar outra vez |

Para ver se faltou memória, na simulação:

```sh
. ./engine.sh
docker info --format '{{.Name}}'
docker inspect forgeia33-simulation-api-1 --format '{{.State.OOMKilled}} {{.State.ExitCode}}'
```

O primeiro comando precisa responder `colima-forgeia-lab`. Se responder outro nome, pare.

## Voltar uma mudança

| Mudou | Volte com | Não volta |
|---|---|---|
| Prompt, política, relatório ou catálogo | a operação de retorno da própria tela | nada se perde |
| Versão publicada | o retorno à versão estável, em **Engenharia → Integração e entrega → Publicações** | o que já foi enviado para fora |
| Código da plataforma | a versão anterior do código, imagens refeitas e ambiente no ar | migração já aplicada |
| Dados | restauração em banco isolado, comparação e decisão de uma pessoa | o que foi gravado depois da cópia |

Não apague volumes para resolver falha. Nunca use `git reset --hard`, `down -v` ou `volume rm` com esse fim. Se o banco não subir, guarde uma cópia do estado e siga a restauração em [Operação](../instalacao/operacao.md).
