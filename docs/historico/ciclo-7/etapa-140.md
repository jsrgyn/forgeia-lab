# 140 · Fábrica ao vivo

- Estado: validada localmente em 2026-12-27 (America/Sao_Paulo).
- Base: commit da etapa 139, branch `forgeia/ciclo-7-119-142`.

## O que mudou

| Item | Onde |
|---|---|
| Quadro, novidades por cursor, ficha do agente, planos e reprodução, só de leitura | [cena.py](../../../apps/api/cena.py) |
| Regra que transforma fatos em situação e trajeto, com fila para rajadas | [cena.mjs](../../../apps/web/cena.mjs) |
| Escritório, personagens, portas, linha do tempo e ficha | [Office.jsx](../../../apps/web/Office.jsx), [Personagem.jsx](../../../apps/web/Personagem.jsx), [escritorio.css](../../../apps/web/escritorio.css) |
| Modo TV com a mesma regra de situação; demonstração recusada fora da simulação | [office.py](../../../apps/api/office.py), [admin.py](../../../apps/api/admin.py) |
| Queda da API no meio de uma resposta não derruba mais o servidor web | [server.js](../../../apps/web/server.js) |

Não há migração nem tabela nova: a cena lê os fatos criados na [etapa 139](etapa-139.md). A escolha está na decisão 20 dos [ADRs](../../tecnica/adrs.md).

## Decisões

- A situação sai do último fato do agente. O servidor e a tela usam as mesmas regras, enviadas pelo servidor.
- Fase curta fica visível por um tempo mínimo na tela. O registro e a linha do tempo mantêm o horário real.
- Em rajada, passagens iguais e seguidas viram uma só, com a quantidade ao lado.
- Atraso acima de 5.000 fatos recarrega o quadro. Abaixo disso, a tela recebe só o que faltou.
- O formulário administrativo e os atalhos de configuração saíram da cena. As listas de fila e de demandas também: estão em Atividades.
- A tela mantém o selo “Operação”, porque ativar o modo TV troca a sessão.

## Como repetir

```sh
. ./engine.sh
sh instancia criar staging ensaio
node tests/tela140.mjs ensaio
sh instancia remover ensaio
sh instancia criar staging ensaio
python3 -B tests/cena140.py ensaio
sh instancia remover ensaio
JOBS=1 sh tests/suite.sh tela35.mjs
```

`tela35` usa a simulação, com o portal dela aberto.

## Resultado

| Critério | Resultado |
|---|---|
| Ensaio com orquestrador, dois agentes, dúvida, resposta, devolução, revisão e aprovação | 46 fatos e 15 trajetos na tela, iguais aos gravados |
| Quinze situações provocadas e capturadas | Aprovado. Nenhuma aparece sem fato |
| Situação calculada na tela e no servidor | 164 comparações iguais |
| Queda da conexão | A cena para, avisa e volta sem pular nem repetir |
| API reiniciada e API morta três vezes no meio da resposta | A cena seguiu do mesmo ponto; o servidor web ficou de pé |
| Leitura durante gravações simultâneas | 640 fatos lidos em blocos, sem falta nem repetição |
| 70.000 fatos | Quadro em até 0,30 s e novidades em até 0,07 s, na rodada mais lenta |
| 100 agentes, 50 mesas por página | 60,4 quadros por segundo em calma e 60,1 em rajada de 900 fatos; pior quadro em 17 ms; memória de 5,6 para 6,5 MB |
| Movimento reduzido e leitor de tela | Trajeto vira texto e realce; no máximo um aviso a cada 20 s |
| Alcance por setor | Aprovado na API e na tela |
| Larguras e contraste | Aprovados nas cinco larguras e nos dois temas |
| Regressão na simulação | orch58, chat110, live24, access14, profiles83, mcp43, a2a111, limites131, tela35, tela42, tela58, tela83, tela110, tela128, telas129, tela129 |
| Regressão em instância vazia | monitor139, tela139, atividades137, tela137, arquivos138, tela138, vazio121, matriz125, tela125, listas128, menu127, usuarios126, status127, agentes133, tela133 |

Defeitos achados e corrigidos nesta etapa:

- A API reiniciada no meio de uma resposta derrubava o servidor web, que não voltava sozinho. O defeito já existia; a cena, que mantém uma resposta aberta, o tornou frequente.
- A página rolava para um espaço em branco abaixo do escritório.

`live24` passou do limite de tempo do banco em duas rodadas com instâncias criadas em paralelo. Sozinha, passou em quatro de quatro. `orch58` falhou uma vez nas mesmas condições e passou nas duas seguintes. `live24` compara toda a tabela de eventos da simulação, hoje com 137 mil linhas, e tende a ficar mais sensível.

## Limites

- Os quadros por segundo foram medidos em navegador sem janela, não em monitor físico.
- Passagem para uma mesa que está em outra página de salas aparece só na linha do tempo.
- “Conversando” e “Bloqueado” foram provocados na tela pela mesma função que grava os fatos. A gravação a partir da conversa é conferida em `chat110`, e a do bloqueio, em `monitor139`.
- `tela29` testa a cena antiga e não foi adaptada. `tela35` e `tela140` cobrem o escritório atual.

## Reversão

`git revert` do commit desta etapa. Não há dado a desfazer.
