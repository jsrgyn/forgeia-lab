# Fase 4 · Equipes de agentes

- Etapas: 157 a 162.
- Fechamento: 30/12/2026 (UTC−3).
- **Nada foi testado com serviço real, modelo real ou pessoas.** Nenhuma chave foi pedida, nenhum gasto foi feito.
- Nada foi enviado a servidor remoto. A homologação do usuário não foi atualizada.

## 1. Etapas

| Etapa | Registro | Commit | Pronto quando |
|---|---|---|---|
| 157 | [Agente em tela e YAML](etapa-157.md) | `02eec28` | Conferido, contra o contrato e na simulação |
| 158 | [Ferramentas e permissões](etapa-158.md) | `fe58397` | Conferido, contra o contrato e na simulação |
| 159 | [Tarefas e critério de pronto](etapa-159.md) | `979d3a9` | Conferido, contra o contrato e na simulação |
| 160 | [Equipes e processos](etapa-160.md) | `47e4865` | Conferido, menos um item: o uso por pessoa leiga em 15 minutos só foi feito por robô |
| 161 | [Memória e conhecimento](etapa-161.md) | `0f31974` | Conferido. Qualidade da busca com modelo real não medida |
| 162 | [Kits de trabalho real](etapa-162.md) | o que inclui este arquivo | Conferido. Cópia de kit entre duas instalações diferentes não testada |

## 2. Regressão

| Grupo | Resultado |
|---|---|
| Código final, em instância descartável | `kits162`, `ensaio162`, `escopos144`, `memoria161`, `motor154`, `protecao156`, `ferramentas158`, `agentes157`, `essencial122`, `saberes134`, `matriz125`, `usuarios126`, `react136` e `sessao124` |
| Em instância descartável, antes da última correção | `equipes160` e `tarefas159`. A correção foi de uma linha em `motor.py` e só afeta trabalho fora de equipe |
| Simulação, etapas do ciclo | `revisao162_sim`, `kits162_sim`, `memoria161_sim`, `equipes160_sim`, `tarefas159_sim`, `ferramentas158_sim`, `protecao156_sim`, `midia155_sim` e `texto151_sim` |
| Simulação, etapas antigas | `rls`, `kits57`, `orch58`, `gov116`, `profiles83`, `aval105`, `rag81`, `crash25`, `recover25`, `access14`, `gateway61`, `text62`, `chat110`, `cat115`, `qual96`, `comp106`, `service40` e os nove exercícios de área |
| Telas | 84 de 93 passaram |

Das 84, 69 passaram na rodada geral. As outras 15 passaram depois, com a preparação ou a instância que pedem: `tela42`, `tela123`, `tela124`, `tela126`, `tela127`, `tela136`, `tela138`, `tela139`, `tela140`, `tela144`, `tela145`, `tela148`, `tela152`, `tela153` e `tela155`.

Duas dessas não são firmes:

- `tela138` passou em uma de cinco rodadas. A fila sorteia o agente entre os setores, e o de outro setor não abre o arquivo para ajustar. A escolha já era assim antes desta fase.
- `tela139` falhou na primeira rodada e passou na segunda. A causa não foi investigada.

`tela144` precisou de dois ajustes na prova: o número de parâmetros, de 11 para 30, e o campo Setor de origem, que virou Alcance na 161.

As nove que não passaram:

| Tela | Motivo | É desta fase? |
|---|---|---|
| `tela122` | Espera o endereço na faixa do topo, que a tela não mostra mais | Não. A prova é anterior ao layout da fase 2 |
| `tela130`, `tela132` | Usam a lista suspensa antiga, trocada na fase 2 | Não |
| `tela131` | Conta como defeito o aviso Falhas recentes em Operação. As falhas foram provocadas pelas provas, na base de ensaio | A tela está certa. A base cheia de falhas é efeito das provas desta fase |
| `tela36` | Selecionar tudo é recusado por tamanho | Não. Já falhava na fase 3 |
| `tela37`, `tela79`, `tela-area` | Não rodadas: pedem um pacote, uma campanha ou outros parâmetros | Não se sabe |
| `tela141` | Três das quatro partes passaram: do convite à entrega, acesso por perfil e duas fábricas. A quarta procura o título da tela dentro da área de rolagem, e ele fica fora dela | Não. O título mudou de lugar na fase 2 |

`tela14` a `tela30` e `tela32` não foram rodadas: dependem de ambientes que não existem mais, como registrado na [fase 3](fase-3.md#2-regressão). `atividades137` e `tela137` passaram à parte, com o código final, em instância descartável.

### Efeito das provas na simulação

- Duas provas desativaram o agente de exemplo Caio. Ele foi reativado, e as provas não limpam mais por nome.
- 64 cópias dele, criadas por provas, foram renomeadas para “Cópia de ensaio”.
- 18 partidas abandonadas por provas foram canceladas.

## 3. Revisão independente

Duas sessões de agente receberam o diff e os critérios e só leram o código. Os 24 achados foram conferidos e corrigidos, e o que ficou como está foi anotado no registro da [162](etapa-162.md#revisão-independente-da-fase). O mais grave: tarefas simultâneas recebiam, cada uma, toda a sobra do teto de gasto.

A regressão achou mais um defeito, também corrigido: na 12ª falha em tarefa de equipe, o agente parava de receber trabalho.

## 4. Cópia e restauração

Houve duas migrações, `0032` e `0033`, e as duas só acrescentam. Cópia e restauração foram feitas na 161, já com a `0033`: 59 comparações iguais na simulação, 57 e 59 na instância. A 162 não muda o banco, e a cópia não foi repetida.

## 5. Ensaio pela tela

`ensaio162`, em instância descartável, com o servidor de contrato no lugar do provedor: kit instalado, habilidades aprovadas por outra pessoa, equipe preparada, avaliada e ativada, partida com custo e prazo à vista, decisão de outra pessoa e entrega.

```sh
. ./engine.sh
sh instancia criar staging f4
python3 -B tests/ensaio162.py f4
sh instancia remover f4
```

## Real, contrato e simulação

| Tipo | O que entrou |
|---|---|
| Serviço real | Nenhum |
| Servidor de contrato, na máquina | Agentes, ferramentas, tarefas, equipes, memória, busca por significado e os dez kits |
| Só simulação | Exercícios de área, regras da casa e as telas da rodada geral |

## Decisões que dependem do usuário

1. Testar ou não um kit com modelo real. A chave é cadastrada por ele na tela, com teto baixo. Sem isso, não se sabe se os textos dos kits são bons.
2. Pedir ou não a uma pessoa sem conhecimento técnico que monte uma equipe em até 15 minutos.
3. Limitar ou não a fila ao setor da demanda. Hoje um agente de outro setor pode fazer o trabalho e depois não conseguir ajustar o arquivo.
4. Exigir ou não uma segunda pessoa para as tarefas de um kit importado. Hoje só as habilidades passam por revisão.
5. Manter ou não a troca de modelo valendo na hora, antes da nova avaliação do kit.
