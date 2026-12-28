# 130 · Roteiro de implantação e dependências

- Estado: validada localmente em 2026-12-26 (America/Sao_Paulo).
- Base: commit da etapa 129, branch `forgeia/ciclo-7-119-142`.

## O que mudou

| Item | Onde |
|---|---|
| Mapa único de dependências: cadastro, exigências, motivo e tela. Roteiro, formulários, prontidão e recusas da API leem dali | [dependencias.py](../../../apps/api/dependencias.py) |
| Tela **Roteiro de implantação**, com as abas Roteiro, Prontidão e Modelos prontos; próximo passo também no Início | [Roteiro.jsx](../../../apps/web/Roteiro.jsx), [Inicio.jsx](../../../apps/web/Inicio.jsx) |
| Antes de abrir o formulário a tela diz o que falta; criar e voltar com o que estava digitado e o item novo escolhido | [Dependencias.jsx](../../../apps/web/Dependencias.jsx) |
| Aviso interno a quem pode criar, um por dia para a mesma pessoa e item | [dependencias.py](../../../apps/api/dependencias.py) |
| Janela de inativar mostra o que depende do item e os passos que voltam a pendente | Estrutura, Agentes e Processos |
| Agentes, Processos e Regras no padrão de cadastro da 128, com página no servidor. Saíram `Roster.jsx` e `Designer.jsx` | [Agentes.jsx](../../../apps/web/Agentes.jsx), [Processos.jsx](../../../apps/web/Processos.jsx), [Regras.jsx](../../../apps/web/Regras.jsx) |
| Simulação ganhou um orquestrador e um processo de exemplo, para as pessoas de exemplo continuarem trabalhando | [base.py](../../../apps/api/sementes/base.py) |
| Aviso de gravação já não cobre o resultado da busca do topo | [pecas.css](../../../apps/web/pecas.css) |

Não há tabela nova. O andamento é calculado dos registros a cada leitura. Os avisos usam o diário de Notificações.

## Regras que mudam o uso

| Antes | Agora |
|---|---|
| Agente podia ser criado sem orquestrador | Precisa de um orquestrador ativo |
| Demanda podia ser aberta sem processo | Precisa de um processo ativo. A API responde 409 com a mesma frase da tela |

Entradas automáticas (e-mail, chamado, API de serviço) não passam pelo mapa: um incidente não se perde por falta de cadastro. **Instância que já existe** sem orquestrador ou sem processo passa a mostrar esses passos como pendentes. As demandas abertas seguem normalmente.

## Decisões

- O passo do motor fica feito quando há quem responda. Função que o motor não atende aparece na prontidão, não no roteiro: sem isso, a instância sem modelo conectado nunca terminaria.
- A fábrica nova já nasce com um escritório e cinco setores. O segundo passo começa feito.
- O orquestrador da fábrica inteira vale para quem cuida só de um setor. Sem isso, essa pessoa não conseguiria cadastrar agentes.
- O último agente de uma função continua sem poder parar sem substituto, regra anterior ao ciclo.

## Como repetir

```sh
. ./engine.sh
sh instancia criar staging ensaio
node tests/tela130.mjs ensaio           # precisa da instância vazia
python3 -B tests/dependencias130.py ensaio
node tests/faltas130.mjs ensaio
```

## Resultado

| Critério | Resultado |
|---|---|
| Do primeiro convite à primeira demanda só pelos atalhos | Aprovado em instância vazia, com três pessoas entrando |
| Cada dependência: ausência na tela e na API | Oito cadastros com exigência, mesma frase nos dois. O escritório só exige a fábrica, que sempre existe |
| Formulário retomado | Mantém todos os campos e traz o item novo escolhido, inclusive com outra tela no meio |
| Inativar o último setor | Cinco passos voltam a pendente e o agente afetado aparece |
| Prontidão | Onze situações plantadas, cada uma apontada e nenhuma a mais |
| Larguras, contraste, nomes e alvos | Aprovados nas cinco larguras em 14 estados |
| Regressão em instância | Aprovados: vazio121, essencial122, trabalho122, convite123, tela123, sessao124, tela124, matriz125, tela125, usuarios126, tela126, tela127, menu127, status127, listas128, tela130, dependencias130 e faltas130 |
| Regressão na simulação | 62 telas em série e as suítes de serviço aprovadas. tela82, tela124, tela128 e quatro testes de API foram adaptados: esperavam as telas antigas ou o cadastro sem exigência |

## Limites

- Conhecimento e ferramentas conferem a dependência, mas o formulário deles entra no padrão na etapa 131.
- Na simulação, seis bases de exemplo encheram (40 fontes) com as rodadas de teste e travavam a aprovação de consultas SQL. A indexação delas foi desligada pela operação normal do módulo. Já era assim: uma base cheia segura a aprovação até alguém liberar espaço.
- O retorno ao formulário fica só na aba do navegador, por duas horas.

## Reversão

`git revert` do commit desta etapa. Não há mudança de dados. Agentes e processos criados continuam válidos na versão anterior.
