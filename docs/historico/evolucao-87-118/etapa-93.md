# 93 · Central de integração e entrega contínuas

- Estado: validada localmente em 2026-12-24T22:52:18-03:00. Envio pendente.
- Menu: Administração → Integração e entrega contínuas.

## Três conceitos

| Conceito | No ForgeIA |
| --- | --- |
| Integração contínua | Cada commit ou PR é compilado, testado e medido |
| Entrega contínua | O pacote fica pronto e aguarda aprovação humana |
| Implantação automática | Desligada pela política deste ciclo |

## Entregue

- `apps/api/ci93.py`: projetos, filtros de ramificação, eventos assinados, execuções, cancelamento, logs mascarados, histórico e pacote determinístico.
- Os testes rodam no serviço `tools67`, sem rede, sem privilégios e sem credenciais. A cobertura mede o projeto e o código alterado.
- A assinatura é conferida antes do conteúdo. Uma entrega repetida devolve a mesma execução.
- Contrato `forgeia.regressao-ia/1`: escopo, revisão, conjunto, métricas, limiares, validade e decisão. Mudar prompt, modelo, parâmetros, ferramentas, roteamento, embeddings, segmentação, recuperação ou reranking cria outra revisão.
- Oito conectores com situação por operação. Argo CD e Flux CD aparecem como reconciliação GitOps, não como integração contínua.

## Verificação

```sh
sh tests/suite.sh ci93 tela94.mjs
```

Observado: evento duplicado não abriu segunda execução. Teste vermelho, cobertura baixa, exceção silenciosa e executor fora do ar impediram o pacote. Resultado de IA ausente, reprovado, indisponível, vencido ou de outra revisão impediu a ativação.

## Limites

- O executor aceita projetos Python de até sete arquivos.
- Os conectores são contratos locais. Nenhuma conta externa foi usada.
- Na simulação, um resultado de IA sintético só ativa como "ensaio". O executor real entra na 105.

## Reversão

Reverter o commit. As execuções permanecem no histórico.
