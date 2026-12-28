# 132 · Fábrica, escritórios e setores com responsáveis reais

- Estado: validada localmente em 2026-12-26 (America/Sao_Paulo).
- Base: commit da etapa 131, branch `forgeia/ciclo-7-119-142`.

## O que mudou

| Item | Onde |
|---|---|
| Aba **Fábricas**: nome, descrição, ramo, fuso, responsável e situação. Só o administrador da instância | [fabricas.py](../../../apps/api/fabricas.py), [Fabricas.jsx](../../../apps/web/Fabricas.jsx) |
| "Escritório" no lugar de "Unidade" em telas e mensagens. O tipo gravado continua `Unidade`, para não reescrever histórico | [Estrutura.jsx](../../../apps/web/Estrutura.jsx) |
| Setor e equipe com finalidade, substituto, horário e orquestrador; quadro **O que falta** | [structure.py](../../../apps/api/structure.py) |
| Responsável é uma pessoa com acesso ativo, gravada pela chave. Os nomes antigos foram convertidos | [estrutura132.py](../../../apps/api/migrations/versions/estrutura132.py) |
| Aviso quando o responsável não vê o lugar, com **Conceder o perfil** para o administrador | Estrutura |
| Lista e árvore, com o registro ao lado | Estrutura |
| Fuso da fábrica em prazos, telas, relatórios e consultas | `people.zone()`, [metrics.mjs](../../../apps/web/metrics.mjs) |
| Aba **Afastamentos**: passa ao substituto no primeiro dia e devolve depois do último | [ausencias.py](../../../apps/api/ausencias.py), [Afastamentos.jsx](../../../apps/web/Afastamentos.jsx) |
| Inativar exige destino para lugares, demandas e agentes | Estrutura |
| Prontidão aponta fábrica inativa ou sem responsável e afastamento parado | [dependencias.py](../../../apps/api/dependencias.py) |

Tabela nova: `absences`, com isolamento por fábrica e incluída na cópia. A regra adicional deixou de oferecer "Unidade": só havia um valor, com o mesmo efeito de "todas".

## Decisões

- Responder por um lugar não dá acesso às telas dele. A tela avisa e o administrador concede. Ninguém concede a si próprio.
- Na volta, só retorna ao titular o que ainda está com o substituto. Troca feita por alguém durante o período é mantida.
- Fábrica inativa recusa trabalho novo na API, nas telas e na fila. Consulta e histórico continuam.
- A regressão mostrou que três recortes da lista de demandas podiam cruzar cada demanda com o histórico inteiro, quando o banco ainda não tinha estatísticas da tabela. A consulta agora lê o histórico uma vez.

## Como repetir

```sh
. ./engine.sh
sh instancia criar staging ensaio
python3 -B tests/estrutura132.py ensaio
# as telas pedem outra instância vazia
sh instancia criar staging telas
node tests/tela132.mjs telas
FORGEIA_ENV=staging FORGEIA_INSTANCIA=ensaio python3 -B recovery38.py backup
```

## Resultado

| Critério | Resultado |
|---|---|
| Duas fábricas, três escritórios e cinco setores com responsáveis diferentes, pela tela | Aprovado em instância vazia |
| Responsável suspenso | Aviso na aba Estrutura e na Prontidão |
| Ciclo, tipo incompatível e responsável de outra fábrica | Recusados na API; a tela nem oferece |
| Substituição com relógio controlado | Passa no primeiro dia, devolve depois do último, sem repetir |
| Duas fábricas em fusos diferentes | O mesmo instante aparece com duas horas de diferença, na tela e nas consultas |
| Larguras, contraste, nomes e alvos | Aprovados nas cinco larguras |
| Migração sobre dados existentes | Aprovada na simulação, que já tinha cadastros |
| Cópia e restauração | 41 tabelas na cópia, 42 comparações iguais no banco restaurado |
| Regressão de serviço | structure13, access14, metr113, bi113, sla102, support89, notify45, gov116, social71, finance74, ops75, ceo77, docs118, operacoes131 e limites131 |
| Regressão em instância | tela130, faltas130, dependencias130, matriz125, usuarios126, tela126, tela127, menu127, listas128, sessao124 e vazio121 |
| Regressão de tela na simulação | tela128, telas129, tela131 (parte) e gravar131 |

Quatro testes foram ajustados aos rótulos novos: tela128, tela130, gravar131 e tela30. A medida da rota nova entrou em limites131.

## Limites

- `bi113` e `sla102` criam e leem os mesmos chamados. Rodadas juntas, uma atrapalha a outra. Separadas, passam.
- Eventos antigos que guardaram o nome do responsável em texto continuam como estavam. Só o cadastro atual foi convertido.
- O horário de trabalho do setor é informação da ficha. Os prazos seguem usando os calendários de **Prazos, serviços e mudanças**.

## Reversão

`git revert` do commit desta etapa e restauração da cópia feita antes da atualização: a versão anterior não lê o responsável pela chave.
