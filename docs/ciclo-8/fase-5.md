# Fase 5 · Fluxos, integrações e trabalho dos setores

- Etapas: 163 a 167.
- Fechamento: 30/12/2026 (UTC−3).
- **Nada foi testado com serviço real, modelo real, conta real ou pessoas.** Nenhuma chave foi pedida, nenhum gasto foi feito.
- Nada foi enviado a servidor remoto. A homologação do usuário não foi atualizada.

## 1. Etapas

| Etapa | Registro | Commit | Pronto quando |
|---|---|---|---|
| 163 | [Fluxos](etapa-163.md) | `2532ba7` | Conferido, contra o contrato e na simulação |
| 164 | [Colaboração e trabalho em paralelo](etapa-164.md) | `dbcd5c7` | Conferido, contra o contrato e na simulação |
| 165 | [API REST, banco e MCP](etapa-165.md) | `04571ac` | Conferido contra servidores de contrato. MySQL e SQL Server ficaram de fora |
| 166 | [E-mail, Slack e navegador](etapa-166.md) | `294f7a6` | Conferido contra servidores de contrato |
| 167 | [Da demanda à revisão por agente](etapa-167.md) | o que inclui este arquivo | Conferido. O roteiro do zero foi seguido por robô, não por uma pessoa |

## 2. Regressão

| Grupo | Resultado |
|---|---|
| Em instância descartável | Passaram `ensaio167`, `percurso167`, `lote164`, `fluxos163`, `motor154`, `equipes160`, `tarefas159`, `ferramentas158`, `provedores150`, `cofre145`, `vagas154`, `sistemas165`, `canais166`, `kits162`, `protecao156`, `dependencias130`, `matriz125`, `atividades137`, `sessao124`, `usuarios126` e `react136` |
| Simulação, etapas do ciclo | Passaram as provas de serviço das etapas 158 a 160 e 162 a 167, mais `memoria161_sim`, `midia155_sim`, `texto151_sim` e `protecao156_sim` |
| Simulação, etapas antigas | Passaram `backlog`, `rls`, `orch58`, `api59`, `service40`, `support89`, `portal114`, `inbox42`, `chat110`, `bi113`, `glpi101`, `gov116`, `central60`, `sql85`, `qual96` e `aval105` |
| Telas | Cinco não passaram no fechamento, todas por motivo anterior a esta fase. Hoje passam: veja [Pendências resolvidas](#6-pendências-resolvidas-depois-do-fechamento) |

Na primeira rodada em instância, nove provas falharam. Repetidas em instância nova, com um executor, passaram. Os motivos: seis procuravam o executor por um nome que muda quando há dois, `matriz125` exige instância vazia, e `atividades137` ficou lenta com muitas fábricas acumuladas. `tarefas159` foi recusada por gravação simultânea.

As telas que não passaram no fechamento:

| Tela | Motivo |
|---|---|
| `tela131` | O aviso Falhas recentes aparece por causa das falhas provocadas nas provas |
| `tela36` | Selecionar tudo é recusado por tamanho |
| `tela132` | Usa a lista suspensa antiga, trocada na fase 2 |
| `tela138` | A fila entrega o pedido a um agente de outro setor, que não pode abrir o arquivo. Falhou nas quatro tentativas; na fase 4, passou em uma de cinco |
| `tela141` | Três das quatro partes passaram. A quarta procura o título no lugar antigo |

Não foram rodadas: `tela37`, `tela79` e `tela-area`, que pedem outros parâmetros; `tela122` e `tela130`, que já falhavam na fase 4 por layout antigo; `tela14` a `tela30` e `tela32`, que dependem de ambientes que não existem mais. `ambiente122` segue com a falha antiga dos seis módulos.

Duas instâncias criadas no mesmo instante disputam a mesma faixa de rede, e nenhuma sobe. Criadas uma depois da outra, funcionam.

## 3. Revisão independente

Duas sessões de agente receberam o código e os critérios e só leram. Os 24 achados foram corrigidos junto com a etapa 167, inclusive os que nasceram na 163, 164 e 165. As provas novas não foram executadas contra o código antigo.

| Etapa | Achado | Correção |
|---|---|---|
| 163 | Gravação externa sem resposta certa era tentada de novo | Vira pergunta a uma pessoa: já aconteceu ou não |
| 163 | Erro ao ler a resposta refazia uma gravação concluída | O efeito é registrado antes de ler a resposta e não se repete |
| 163 | Compensação à espera de pessoa travava o fluxo | A pessoa consegue responder |
| 163 | Voltar no fluxo ou reabrir uma aprovação refazia envios | O que já saiu não sai de novo |
| 163 | Cancelar deixava efeito por desfazer, sem aviso | O subfluxo é desfeito, e o fim diz o que ficou sem conferir |
| 163 | A volta de um roteador lia etapas antigas e parava o fluxo | Cada etapa é relida antes de ser tratada |
| 163 | Dois subfluxos juntos podiam gastar o dobro do teto | O teto de cada um fica reservado |
| 163 | Ramos paralelos paravam por teto sem ter gasto | O saldo é dividido, e o ramo espera a sobra |
| 163 | Um fluxo com problema derrubava evento e agenda dos outros | Cada fluxo começa por si, e a falha aparece no cartão |
| 163 | Quem aprovou podia repetir o fluxo e virar também quem pediu | A repetição é recusada |
| 164 | O lote com desconto podia perder resposta paga ou ser enviado duas vezes | A volta não paga o teto de novo, e a intenção é gravada antes do envio |
| 163 | A publicação aceitava etapa de risco que podia escapar da aprovação | Aprovação que pode ser pulada não conta como garantia |
| 165 | A consulta ao banco podia ler coluna negada | O analisador recusa as formas que o enganavam |
| 167 | Demanda nascida fora entrava como conteúdo de dentro | A marca acompanha a demanda |
| 167 | A marca de conteúdo de fora se perdia na passagem | Atravessa os setores |
| 167 | A dispensa de pessoa valia sem revisor e com citação inventada | Exige revisor e citação que exista |
| 167 | Fora da simulação, a dispensa nunca acontecia | Conteúdo interno e externo foram separados |
| 167 | O trabalho parava sem motivo quando quem conduzia perdia o acesso | Outra pessoa do setor assume, e a história registra |
| 167 | Uma agenda inválida derrubava as outras | Cada uma corre por si, com o motivo no cartão |
| 167 | Tentar de novo esquecia o motivo da devolução | O motivo fica até a nova entrega |
| 167 | Autor de volta antiga do fluxo podia virar revisor | Todas as voltas contam como autoria |
| 167 | O setor seguinte via parte do pedido pelo título | Nome neutro, e só vê depois que a passagem chega |
| 167 | Com mais de 200 trabalhos abertos, os novos paravam | Quem só espera pessoa não ocupa a fila |
| 167 | O limite de voltas virava erro de banco | A tela explica o limite |

O que ficou como está foi anotado no registro da [167](etapa-167.md#falta-ou-ficou-de-fora).

## 4. Cópia e restauração

As migrações 0034 a 0039 não apagam dados. A 0039 troca um índice por outro mais amplo e refaz uma regra de acesso. Com o código final, a cópia da simulação levou 66 tabelas em 19 s. A restauração, em volume separado, deu 67 comparações iguais em 18 s.

## 5. Ensaio pela tela

`ensaio167`, em instância descartável vazia, com o servidor de contrato no lugar do provedor: convite, dono, fábrica, setores, pessoas, regras, agentes, equipe pronta testada e aprovada por outra pessoa, padrão do setor, trabalho feito, conferido por outro agente e aceito por uma pessoa. A rodada final correu do início ao fim sem interrupção.

```sh
. ./engine.sh
sh instancia criar staging fase5
python3 -B tests/ensaio167.py fase5
sh instancia remover fase5
```

## 6. Pendências resolvidas depois do fechamento

Em 30/12/2026, com as imagens construídas da branch `forgeia/ciclo-8-143-171`. O commit `9417bc3` entrou por avanço direto. O envio à `main`, pedido pelo usuário no mesmo dia, está em [decisões](../decisoes.md).

### Fila por setor

A demanda alocada a um setor vai só para agente desse setor ou de lugar abaixo dele. Sem agente da função ali, vale a fábrica inteira. Com o agente do setor pausado ou cheio, o pedido é recusado e a tela diz o motivo.

A prova é [fila167](../../tests/fila167.py), com oito blocos: setor, visão de cada responsável, escritório, setor sem agente, agente pausado, agente cheio, troca de setor e pessoa com alcance limitado. Com a regra desligada, ela falha no primeiro bloco.

### Telas

| Prova | Resultado | O que mudou |
|---|---|---|
| `tela36` | Passou | Três defeitos na exportação e um no teste, descritos abaixo |
| `tela131` | Passou: 125 telas e abas | O aviso Falhas recentes não conta como defeito da tela |
| `tela132` | Passou | A causa não era a lista suspensa: o formulário passou a vir em passos, e o teste agora pede a página inteira |
| `tela138` | Passou em três de três rodadas | A fila por setor |
| `tela141` | Passaram as quatro partes, em 187 s | O título no lugar atual |

`atividades137`, `arquivos138`, `sessao124`, `percurso167` e `tela137` passaram.

`atividades137` falhou uma vez com o código final, com "A plataforma está ocupada agora". A causa era a lista de atividades: logo depois de uma carga grande, o banco ainda supunha a tabela pequena, e a consulta passava do limite de 3 s. A prova agora cria essa condição de propósito. Antes da correção, ela falhava, com listas de 1,4 a 2,8 s. Depois, passou em duas instâncias.

### Defeitos encontrados e corrigidos

| Onde | Defeito | Correção |
|---|---|---|
| Portabilidade | A unidade "por milhão de tokens" era tratada como segredo e barrava todo modelo com preço | Só essa expressão passa. Qualquer outro "token" continua barrado, com prova em `reject36` |
| Portabilidade | Vínculo com setor inativo impedia exportar tudo | O vínculo fica fora, como o setor |
| Portabilidade | Agente com ferramenta pronta ou de sistema ligado não podia ser exportado | A ferramenta entra como referência. A que não existe mais fica de fora |
| Avisos | O aviso de fluxo, equipe ou setor abria "Agente não encontrado" | Abre a atividade |
| Atividades | Depois de uma carga grande, a lista respondia "A plataforma está ocupada agora" | A alocação é lida à parte, sem junção. Prova em `atividades137` |
| Fluxos | "Há mudanças que ainda não foram gravadas" aparecia sem mudança, porque o banco devolve os campos em outra ordem | A tela compara o conteúdo. Prova em `tela163` |
| `tela36` | Marcava o primeiro item antes de o filtro responder, e passava sem exportar um fluxo | Espera um item do tipo certo |

`portable36` conferiu a assinatura dos dois pacotes: 33 objetos no fluxo e 1.050 na fábrica inteira.

### Suítes ligadas à fila

| Onde | Passaram |
|---|---|
| Instâncias descartáveis | `fila167`, `agentes133`, `escopos144`, `react136`, `dependencias130`, `estrutura132`, `motor154`, `tarefas159`, `vagas154` e, com dois executores, `lote164` |
| Simulação | `backlog`, `rls`, `orch58`, `service40`, `cancela137`, `support89`, `regras167_sim`, `percurso167_sim`, `percurso167b_sim`, `percurso167r_sim`, `tarefas159_sim` e `equipes160_sim` |

### Tutoriais

[Primeira equipe](../tutoriais/primeira-equipe.md) e [Primeiro fluxo](../tutoriais/primeiro-fluxo.md) foram percorridos na simulação, do início ao fim, por agente num navegador sem janela, com cliques no que está à vista. Os dois chegam ao resultado esperado. O texto mudou onde travava:

- A tela não se atualiza sozinha: é preciso usar **Atualizar módulo**.
- "Espera uma pessoa" aparece na tarefa ou na etapa. O título continua como Executando.
- Os campos têm nome próprio e já vêm com um exemplo.
- A entrega fica na aba **Resultado**, e a aprovação tem um segundo botão.

### Espera e cópia de eventos

Em 31/12/2026, "A plataforma está ocupada agora" voltou por outro motivo: a leitura esperava mais de 3 s por quem estava gravando.

| Onde | Defeito | Correção |
|---|---|---|
| Leitura das telas | Desistia depois de 3 s de espera por uma gravação lenta | Só essa espera vai até 8 s. Prova em `atividades137` |
| Cópia de eventos em segundo plano | Depois de uma carga grande, podia passar do limite de 3 s | As duas tabelas são lidas em separado. Prova em `eventos140` |
| `monitor139` | Lia a situação do agente nos 10 s em que "Passando" ainda vale, e a carga da prova passava do limite de 3 s | Espera o sinal acabar e dá mais tempo à carga |
| `equipes160_sim` | Contava partidas numa lista limitada a 900 | Conta no banco |

As duas provas do produto falharam com o código antigo e passaram com o novo.

Com esse código, passaram as telas `tela36`, `tela131`, `tela132`, `tela137`, `tela138`, `tela141` e `tela163`, todas as suítes ligadas à fila listadas acima, e `atividades137`, `arquivos138`, `sessao124`, `percurso167`, `monitor139`, `eventos140`, `live24` e `fluxos163_sim`.

### O que continua aberto

- `tela132` falhou uma vez em 30/12/2026, e o motivo não ficou registrado. Em 31/12/2026, em instância vazia e com as suítes da simulação ao lado, passou.
- O disco da máquina virtual às vezes para: duas gravações levaram 5 s no mesmo instante. A causa da parada não foi investigada. Acima de 8 s de espera, a tela ainda responde "A plataforma está ocupada agora". Uma gravação que espera outra continua com o limite de 3 s.
- Nenhuma pessoa seguiu os tutoriais.

```sh
. ./engine.sh
sh instancia criar staging fila167
python3 -B tests/fila167.py fila167
node tests/tela138.mjs fila167
sh instancia remover fila167
node tests/tela36.mjs
```

## Real, contrato e simulação

| Tipo | O que entrou |
|---|---|
| Serviço real | Nenhum |
| Servidor de contrato, na máquina | Fluxos, lote com desconto, API, banco, MCP, e-mail, Slack, navegador e trabalho dos setores |
| Só simulação | Regras de entrada, agenda dos setores, rejeição de regras e as três fábricas de exemplo |

## Decisões que dependem do usuário

1. Testar ou não com modelo real. Sem isso, não se sabe se o parecer do agente revisor é bom.
2. Testar ou não e-mail e Slack com uma conta dele, pelo [roteiro do manual](../manuais/integracoes/sistemas.md#testar-com-a-sua-conta).
3. Aprovar ou não os drivers de MySQL e SQL Server, que não estão na lista da [etapa 143](etapa-143.md).
4. Pedir ou não a uma pessoa que siga o roteiro do zero.
5. Decidida em 30/12/2026: a fila fica limitada ao setor da demanda. Está em [decisões](../decisoes.md).
6. Permitir ou não a dispensa de pessoa em trabalho de risco baixo. Ela vem desligada: só vale com exceção aprovada, com prazo e amostra.
