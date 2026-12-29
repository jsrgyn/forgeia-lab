# 144 · Configuração por escopo e isolamento de muitas fábricas

- Estado: VALIDADA em 29/12/2026, 03:30 (UTC−3).
- Base: commit `25522e7`, branch `forgeia/ciclo-8-143-171`.
- Esquema: 0028, aditivo. Nenhuma linha existente muda.

## O que mudou

| Item | Onde |
|---|---|
| Uma conta só: recebe o lugar e devolve o valor e de onde ele veio | [escopos.py](../../apps/api/escopos.py) |
| Oito níveis, 11 parâmetros e dois modos: vale o mais próximo ou vale o mais restritivo | `PARAMS` em escopos.py |
| Valor fixado para os níveis abaixo | aba **Configuração efetiva** |
| Autonomia, gasto, ferramentas, modelo, provedor, persona e classe de dado consultam a mesma conta | `gov116`, `fin112`, `routing`, `roster`, `delegation`, `matriz` |
| Setor de origem de memória, base, conexão e entrega, aplicado por política de linha | [escopos144.py](../../apps/api/migrations/versions/escopos144.py) |
| Compartilhamento entre setores com motivo, prazo, decisão e fim | aba **Compartilhamento** do setor |
| Fila do executor sem espera entre fábricas | `scheduler.py`, `apps/worker/main.py` |

## Pronto quando

| Critério | Resultado |
|---|---|
| Tabela de casos nos dois modos | 187 casos para os 11 parâmetros, com nível vazio, valor fixado, setor inativo e agente que muda de setor |
| Resultado aprovado continua igual | Sem valor cadastrado nos níveis, a conta nova não entra e os testes anteriores passam sem mudança. Com valor, 384 decisões de autonomia e 12 pontos de recusa de gasto coincidem com os da regra equivalente que já existia |
| Banco, API e tela concordam no isolamento | Fábrica A não lê B. Setor A não lê B sem aprovação. Encerrar vale na leitura seguinte |
| Testes anteriores | `gov116`, `fin112`, `mem107`, `rag81`, `ciclo20` (skills) e `matriz125` aprovados |
| 20 fábricas gravando | Tabela abaixo |
| Cópia e restauração | Simulação e duas instâncias restauradas em volume separado, com 53 comparações iguais. Arquivo cortado e chave ausente recusados |

### Vinte fábricas

Cada fábrica com três setores, dois orquestradores e seis agentes. Com 19 fábricas ocupadas, o executor acha a livre em 0,62 s.

| Medida | Uma fábrica | Vinte fábricas |
|---|---|---|
| Tempo do meio, uma gravação por segundo em cada fábrica | 31,2 ms | 22,9 ms (0,73 vez) |
| Tempo do meio no limite da máquina | 18,6 ms, 48,9 gravações por segundo | 417,5 ms, 44,7 por segundo |

O critério é atendido no ritmo de trabalho. No limite, as vinte disputam os 2 processadores da máquina virtual, e não uma trava: com a trava de uma fábrica presa de propósito, 133 gravações de 7 tipos nas outras 19 seguiram sem esperar.

## Como repetir

```sh
. ./engine.sh
JOBS=1 sh tests/suite.sh gov116 fin112 mem107 rag81 ciclo20 matriz125
sh instancia criar staging cicserv
python3 -B tests/escopos144.py cicserv
python3 -B tests/fabricas144.py cicserv
sh instancia criar staging cictela     # outro terminal: sh instancia portal cictela
node tests/tela144.mjs cictela
```

## Defeitos achados pela revisão independente e corrigidos

- Gravar a configuração não conferia a permissão **Gerenciar modelo** no servidor. A tela escondia os botões, mas uma chamada direta passava.
- No chat, a conta usava o apelido da sala, e não o cadastro do agente. Teto e autonomia do setor não valiam ali.
- Base obrigatória que passava a outro setor sumia sem aviso. Agora o trabalho para e diz qual é a base.
- Modelo fixado podia perder para a escolha da sessão, e a tela de escolha automática não aplicava os provedores permitidos.
- Quem tinha alcance limitado via só parte do gasto na conferência do teto. A soma agora é inteira, sem aparecer para a pessoa.
- Agente com ferramenta vetada travava a distribuição do trabalho, mesmo havendo outro apto.
- O banco aceitava registrar pedido ou decisão em nome de outra pessoa. Agora recusa.
- Duas fábricas mudando o valor da instância ao mesmo tempo podiam perder uma das mudanças.
- Com muitas fábricas ocupadas, o executor podia demorar demais. A espera agora tem teto de 0,6 s.
- O cadastro do agente aceitava persona diferente da fixada acima.

## Defeitos achados pelos testes e corrigidos

- A política de linha de pedidos de arquivo consultava a de arquivos, que consultava a primeira. O banco recusava por repetição sem fim.
- A tela oferecia a decisão de um compartilhamento a quem não tinha perfil para gravar.
- Quem respondia pelo setor não conseguia soltar um item do próprio setor.

## Limites

- A separação entre setores vale para agentes. Pessoas veem o que o perfil permite.
- Item sem setor vale para a fábrica inteira. Memória, base e conexão que já existiam começam assim, até alguém dizer de que setor são.
- Documentos da Biblioteca, manuais e fontes de Observabilidade não têm setor. O chat lê essas fontes.
- O teto definido em **Toda a instância** vale para cada fábrica, e não para a soma delas.
- A prova das vinte fábricas cumpre o critério no ritmo de uma gravação por segundo em cada fábrica. Sem pausa entre gravações, o tempo passa do dobro, por falta de processador.
- Quem tem perfil limitado a um setor continua com totais parciais em Custos e com os próprios registros em Projetos. O teto do setor é calculado por inteiro. A tela completa fica para a etapa 168, que divide essa pendência com esta.
- O executor tem três vagas para a instância inteira. Uma fábrica com muitos trabalhos longos pode ocupar as três.
- Cadastro de pessoas e de perfis é da instância, e por isso continua com uma trava só.
- Temperatura, idioma, modo verboso e limite de voltas ficam guardados. Passam a valer quando houver modelo conectado, na fase 3.
- Fixar um valor não afrouxa um limite que já estava mais apertado abaixo.

## Reversão

`git revert` do commit devolve o comportamento anterior. As três tabelas ficam no banco sem uso. Para manter o código e desligar o efeito, volte a herdar os valores e solte os itens pela tela.
