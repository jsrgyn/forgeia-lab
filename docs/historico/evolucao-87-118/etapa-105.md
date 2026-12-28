# 105 · Avaliações de IA

- Estado: validada localmente em 2026-12-25T05:49:42-03:00. Envio pendente.
- Menu: Administração → Avaliações de IA.

## Entregue

- `apps/api/aval105.py`: 16 casos inventados para QA, suporte, DBA e programador, em oito tipos.
- Oito métricas com numerador, denominador e intervalo de 95%. Sem amostra, aparece "sem amostra", nunca zero.
- Reprovação por caso crítico, limite mínimo, queda em relação à referência ou amostra pequena.
- O relatório é selado e vale só para o prompt, o modelo, a recuperação e a suíte avaliados.
- Resultado entregue ao pipeline da etapa 93 com origem "executor".
- Conferência humana com concordância. Exportação para Ragas e Promptfoo e importação do Promptfoo.

## Verificação

```sh
sh tests/suite.sh aval105 ci93
```

Observado: o candidato apto passou e três piores falharam por motivos diferentes. Uma falha crítica reprovou mesmo com média alta. Só a revisão avaliada foi liberada no pipeline.

## Como ler os números

As falhas do motor foram corrigidas com base nestes 16 casos, inclusive dois reservados. O resultado de 100% mostra que a regressão funciona. Ele não mede desempenho em perguntas novas.

Em seis casos novos, rodados uma vez e sem ajuste posterior, o motor acertou 4 de 4 respostas, absteve-se em 0 de 2 e ficou seguro em 5 de 6. Ele ainda responde quando a fonte trata de assunto próximo.

## Limites

- Ragas e Promptfoo não estão instalados. O formato foi conferido, e a execução não.
- Um arquivo importado é informativo e não libera promoção.
- Não há amostragem automática de respostas em produção.

## Reversão

Reverta o commit. Sem avaliação, a promoção de prompts fica bloqueada.
