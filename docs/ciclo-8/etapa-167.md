# 167 · Da demanda à revisão por agente

- Estado: VALIDADA em 30/12/2026 (UTC−3).
- Base: commit `294f7a6`, da [etapa 166](etapa-166.md), branch `forgeia/ciclo-8-143-171`.
- Migrações: 0038 (trabalho dos setores) e 0039 (rejeição de regras). As duas só acrescentam.
- **Não testado com modelo real, conta real nem pessoas.** Os agentes responderam pelo servidor de contrato, em homologação descartável, ou pelo Simulador. Se o parecer de um agente é bom, só um modelo real dirá.

## O que mudou

| Área | Mudança | Onde |
|---|---|---|
| Caminho do trabalho | O setor recebe, uma equipe ou um fluxo faz, outro agente confere e uma pessoa decide; depois passa ao setor seguinte | [percurso.py](../../apps/api/percurso.py) |
| Tela | Aba Trabalho dos setores, em Demandas | [trabalhos.py](../../apps/api/trabalhos.py) |
| Portas de entrada | Pessoa, demanda, portal, API, e-mail, Slack, agenda, chamado, incidente, conversa, relatório e outro setor. Uma regra da fábrica ou uma pessoa confirma o caminho | [percurso.py](../../apps/api/percurso.py) |
| Revisão | Padrão por setor, casos, tolerância e resultado por item com o trecho que prova | [percurso.py](../../apps/api/percurso.py), [tarefa.py](../../apps/api/tarefa.py) |
| Dispensa de pessoa | Só com risco baixo, exceção com prazo e amostra, revisor de verdade e nada vindo de fora | [gov116.py](../../apps/api/gov116.py) |
| Roteiro de implantação | Quatro passos novos: equipe ou kit, padrão, fluxo e primeira entrega | [dependencias.py](../../apps/api/dependencias.py) |
| Regras da fábrica | Regra em espera pode ser rejeitada, com motivo | [catalog.py](../../apps/api/catalog.py) |
| Exemplos | Três fábricas de ramos diferentes, só na simulação | [fabricas.py](../../apps/api/sementes/fabricas.py) |

## Pronto quando

| Critério | Resultado |
|---|---|
| Dois setores, duas equipes, revisão por agente, devolução, recusa de passagem e decisão humana | OK na simulação (`percurso167_sim`) e contra o servidor de contrato (`percurso167`) |
| Defeito plantado barrado, com o item apontado | OK nos dois ambientes |
| O autor nunca é o revisor | OK, também por delegação, substituição, troca de nome e volta antiga de um fluxo |
| Setor sem equipe apta espera com motivo e atalho | OK |
| Do zero à primeira entrega, pelo roteiro, em instância vazia | OK por robô, em `ensaio167`. **Nenhuma pessoa fez o caminho** |
| Transições de `docs/tecnica/transicoes.md` iguais | OK. `backlog` passou, e nem o código das transições nem o documento mudaram |

## Decisões

- **Não há motor novo.** Quem faz e quem confere são partidas de equipe e corridas de fluxo, com os mesmos tetos e proteções.
- **A demanda não anda sozinha.** Aceitar uma entrega de setor não aprova nenhuma etapa dela.
- **O setor seguinte vê só a entrega aceita.** O nome do trabalho é neutro; o assunto do pedido fica com o primeiro setor.
- **Citação que não está na entrega vira “não foi possível conferir”.**
- **O revisor preferido usa outro modelo.** No ensaio, os dois modelos eram da mesma conexão, com perfis diferentes.

## O que ficou separado, e por quê

| Módulo | Por quê |
|---|---|
| Aprovações da demanda | As funções Produto, Engenharia, QA e Operações continuam decidindo. O setor não pode substituí-las |
| Prazo do chamado | O cliente espera a resposta do chamado, não o fim do trabalho do setor. Os dois prazos correm |
| Avaliação de agentes e Qualidade e evidências | Medem o agente ou a versão. O padrão do setor mede uma entrega |
| Orquestração por especialidade | Serve às etapas da demanda. O orquestrador do setor só escolhe entre equipes e fluxos do setor |

## Defeitos achados e corrigidos

As duas revisões independentes da fase deram 24 achados, descritos no [fechamento da fase](fase-5.md#3-revisão-independente). O ensaio pela tela e a regressão acharam mais seis:

- O campo Setor ficava escondido em Mais opções, e o roteiro mandava escolhê-lo.
- Levar a um setor escondia “O que precisa ser feito”.
- A equipe pronta Escrever e revisar um documento exigia “Quem vai ler”. O setor só entrega o texto do pedido, e o trabalho ficava parado. Agora é opcional, e a tela permite marcar isso em qualquer equipe.
- O cartão dizia só “Em trabalho” quando a equipe esperava uma pessoa.
- Teto de gasto muito baixo era escrito no arquivo da equipe como `1e-06` e recusado na leitura. Achado por `lote164`.
- Na busca, “aprovar uma demanda” não mostrava mais Minhas atividades entre as três primeiras telas. Achado por `telas129`.

## Falta ou ficou de fora

- Em instância com muitas fábricas acumuladas, `atividades137` passou de 170 s. Em instância nova, levou 33 s. A lentidão com volume não foi investigada.
- Uma agenda cuja autora perdeu o acesso só deixa registro no log.
- Etapa de fluxo “Dispensada” ainda entra na compensação.
- Erro de programação no executor aparece só no log.
- A equipe pronta Responder com números exige os dados em separado e não serve a um setor sem ajuste.

## Regressão

- Instância, com o código final: `ensaio167`, `percurso167`, `lote164`, `fluxos163`, `motor154`, `equipes160`, `tarefas159`, `ferramentas158`, `provedores150`, `cofre145`, `vagas154`, `sistemas165`, `canais166`, `kits162`, `protecao156`, `dependencias130`, `matriz125` e `atividades137`.
- Simulação: `percurso167_sim`, `percurso167b_sim`, `percurso167r_sim`, `regras167_sim`, `fluxos163r_sim`, as provas das etapas 158 a 166, `backlog`, `rls` e os serviços ligados à etapa.
- Telas: `tela167` em sete larguras, sem rolagem lateral e sem falha de acessibilidade. A lista completa, com o que não passou, está no [fechamento da fase](fase-5.md#2-regressão).
- Quatro provas de tela foram corrigidas: `tela147`, `tela148`, `tela160` e `tela166` esperavam de menos ou supunham uma pendência de outro tipo.
- Cópia e restauração da simulação: 66 tabelas e 67 comparações iguais.

## Comandos

```sh
. ./engine.sh
sh tests/suite.sh percurso167_sim percurso167b_sim percurso167r_sim regras167_sim fluxos163r_sim
sh tests/suite.sh tela167.mjs
sh instancia criar staging fase5
python3 -B tests/ensaio167.py fase5
sh instancia workers fase5 2 && sh instancia subir fase5
python3 -B tests/percurso167.py fase5
python3 -B tests/lote164.py fase5
FORGEIA_ENV=simulation sh recovery38 backup
FORGEIA_ENV=simulation sh recovery38 restore REF
```
