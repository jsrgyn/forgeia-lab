# 113 · Capacidade, relatórios e painéis

- Estado: validada localmente em 2026-12-25T08:54:02-03:00.
- Menu: Administração → Métricas e capacidade; Administração → Relatórios e painéis.

## Entregue

- `apps/api/metr113.py`: 11 métricas com fórmula, unidade, fonte, período, responsável, fuso e amostra; simulador de filas; qualidade da IA.
- `apps/api/bi113.py`: construtor, versões, revisão de QA, publicação, cópia, volta de versão, painéis e distribuição.
- `apps/api/pdf113.py`: PDF próprio, sem dependência nova. Exportação também em XLSX e CSV.
- `apps/api/personas/113.txt`: as seis especialidades pedidas.
- `apps/web/Widgets.jsx`: Painel, Construtor e gráficos de barras e linha.
- Três modelos: capacidade e filas, qualidade de código e releases, incidentes GLPI com SLA.

## Regras

- Não há SQL livre. A fórmula aceita só contas e funções de uma lista.
- Só relações com chave única são aceitas. Uma relação que repetiria linhas é recusada.
- Pessoas e títulos aparecem para Produto e Operações. Os demais veem "restrito", também em filtros.
- Chamados: QA e Autoria veem só os próprios.
- Denominador zero aparece como "sem dado". O total é calculado sobre as linhas.
- O envio confere o acesso de cada pessoa. O arquivo é gerado de novo ao baixar, com outra conferência.
- No modo TV toda pessoa sai mascarada e não há detalhamento.

## Verificação

```sh
sh tests/suite.sh metr113 bi113 tela113.mjs
```

Observado: tela, CSV, XLSX e PDF trouxeram os mesmos valores, conferidos com contagem direta dos registros. Uma pessoa bloqueada não recebeu o envio nem baixou o anterior. No PDF, textos longos quebraram dentro da margem sem perder caracteres. A fila de uma pessoa ficou perto da espera teórica. Requisição recusada e avaliação inconclusiva ficaram fora da nota e apareceram à parte.

## Limites

- Os dados do laboratório são fictícios e quase todos de poucos dias. As métricas não representam uma operação real.
- O simulador atende na ordem de chegada, com chegada e duração exponenciais. O resultado é sempre marcado como simulado.
- A distribuição usa o aviso interceptado do laboratório. Nenhum e-mail sai. Alguém precisa acionar a entrega do que venceu.
- O PDF aceita caracteres latinos. Outros alfabetos viram "?".
- Os nomes de relatório e painel são texto livre e aparecem na TV.

## Reversão

Encerre os envios e reverta o commit. Não há migração.
