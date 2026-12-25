# 112 · FinOps e fornecedores

- Estado: validada localmente em 2026-12-25T08:43:13-03:00.
- Menu: Administração → Custos e orçamento.

## Entregue

- `apps/api/fin112.py`: consumo por organização, setor, agente, demanda, fornecedor, modelo, tipo, execução local e retrabalho.
- O razão deriva dos registros de origem. Cada requisição ou reserva entra uma vez, em qualquer visão.
- Preços com moeda e vigência. Preço novo não muda custo já apurado.
- Limites em valor, tokens, chamadas e tempo, por mês ou no total. `*` dá o mesmo teto a cada sessão, tarefa ou agente.
- O saldo é conferido antes de cada tentativa do modelo. A saída também tem limite.
- Reserva, conciliação, tempo esgotado e liberação para chamadas fora da transação.
- Previsão, custo por resultado aprovado e comparação manual versus assistida, com premissas na tela.
- Cache com prazo e expurgo. A chave inclui organização, ambiente, classes, fontes, prompt, modelo e política.
- Migração `cache112` (0016), que só amplia os tipos da tabela apagável.
- O núcleo `evo.py` lê apenas o tipo pedido. Antes, cada chamada relia a área inteira.

## Como o custo aparece

| Tipo | Significado |
|---|---|
| Medido | Uso informado na conciliação |
| Estimado | Contagem local de tokens ou reserva ainda sem retorno |
| Sem tarifa | Desconhecido; nunca vira zero |

## Verificação

```sh
sh tests/suite.sh fin112 a2a111 obs103 chat110 tela112.mjs
```

Observado: cinco execuções somaram BRL 4,75. A repetição não somou e a execução sem tarifa ficou separada. Duas reservas simultâneas disputaram um saldo: uma passou e a outra foi recusada. Após o tempo esgotado, a segunda tentativa foi barrada antes da chamada. O cache não serviu outra organização, outra classe, fonte alterada nem prompt novo.

## Limites

- O teto é preventivo. A cobrança final é a do fornecedor.
- Não houve fornecedor pago. Os valores são fictícios.
- Os modelos locais contam tokens por estimativa.
- Embeddings, reranking e sombra internos rodam sem tarifa. Chamadas externas desse tipo precisam usar a reserva.
- Não há conversão de moeda. Gasto em outra moeda não cabe em teto obrigatório.
- O cache começa desligado.

## Reversão

Encerre os limites, desligue e expurgue o cache e reverta o commit. A migração pode permanecer.
