# 106 · Comparação e roteamento de modelos

- Estado: validada localmente em 2026-12-25T05:49:42-03:00. Envio pendente.
- Menu: Administração → Comparação e roteamento.

## Entregue

- `apps/api/comp106.py`: comparação com os mesmos casos, fontes, prompt, repetições e teto de chamadas.
- Roteador que usa o menor modelo aprovado para a tarefa. Antes ele elimina por permissão, classe do dado, capacidade, contexto, disponibilidade, qualidade, latência e custo.
- Uma resposta reprovada na validação passa uma vez a um modelo mais capaz, dentro da verba restante. Se falhar de novo, vai para revisão humana.
- Pergunta vaga recebe pedido de esclarecimento.

## Verificação

```sh
sh tests/suite.sh comp106 aval105
```

| Modelo | Tarefa simples | Tarefa complexa | Medição |
|---|---|---|---|
| local-extrativo-p | 12/12 | 0/4 | executada |
| local-extrativo-g | 12/12 | 4/4 | executada |
| simulado-rapido | 12/12 | 0/4 | simulada |
| simulado-completo | 12/12 | 4/4 | simulada |

Observado: o modelo menor atendeu a tarefa simples e perdeu a vez ao falhar em nova suíte. Com os modelos locais fora do ar, o dado interno não foi para fornecedor externo.

## Limites

- GPT, Claude, Gemini, DeepSeek e Qwen não foram medidos. Não há credencial nem modelo instalado neste ciclo.
- Os provedores simulados usam o mesmo motor local. Eles não representam nenhum produto comercial.

## Reversão

Desabilite os perfis e reverta o commit.
