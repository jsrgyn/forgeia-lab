# 141 · Ensaio completo

- Estado: validada localmente em 2026-12-28 (America/Sao_Paulo).
- Base: commit `b32418b`, branch `forgeia/ciclo-7-119-142`.
- Imagens da rodada: API `e181c404e2a9` e web `8615f5168dc2`, construídas do mesmo commit no início da rodada.

## O que mudou

| Item | Onde |
|---|---|
| Rodada única: constrói as imagens, cria instâncias vazias e executa os roteiros 1 a 8 e 10 | [ensaio141.sh](../../../tests/ensaio141.sh) |
| Roteiros de tela: do convite à entrega, acesso, duas fábricas e todas as telas | [tela141.mjs](../../../tests/tela141.mjs), [roteiros141.mjs](../../../tests/roteiros141.mjs), [apoio141.mjs](../../../tests/apoio141.mjs) |
| Falhas provocadas | [falhas141.py](../../../tests/falhas141.py) |
| Volume | [volume141.py](../../../tests/volume141.py) |
| Cópia, restauração, atualização da versão anterior e `--zerar` | [recupera141.py](../../../tests/recupera141.py) |
| Testes de cada etapa em instância vazia | [vazias.sh](../../../tests/vazias.sh) |
| Lista das suítes da simulação | [simulacao141.txt](../../../tests/simulacao141.txt) |

Os defeitos achados foram corrigidos na etapa de origem, cada um com commit e teste próprios. Eles estão em [Defeitos](#defeitos-corrigidos).

## Como repetir

```sh
. ./engine.sh
FORGEIA_ENV=simulation sh lab32 portal      # em outro terminal, se ainda não estiver aberto
sh tests/ensaio141.sh                       # tudo; aceita só uma parte: homologacao, producao, anterior, copias, simulacao
sh tests/vazias.sh convite123.py essencial122.py
```

O ensaio recusa rodar com mudança sem commit no produto. Usa a homologação do usuário só para leitura, a fim de provar que ela não mudou.

## Resultado

Rodada única de 28/12/2026, 02:28, com duração de 37 minutos. Os 15 passos passaram, sem falha.

Foram quatro rodadas completas nesta madrugada. A de `b9004a8` passou, mas um teste posterior achou um defeito no portal. A de `41875e2` falhou por falta de memória na API e por um alarme falso. A de `6ac8592` falhou em um roteiro que não esperava a gravação. Cada causa foi corrigida, e a rodada recomeçou do zero.

| Roteiro | Homologação descartável | Produção descartável |
|---|---|---|
| 1 a 3 e 10 · Do convite à entrega, acesso, duas fábricas e telas | OK, 177 s | OK, 178 s |
| 5 · Falhas provocadas | OK, 44 s | OK, 44 s |
| 7 · Cópia e restauração | OK, 48 comparações iguais | OK, 48 comparações iguais |
| 6 · Volume | OK, 125 s | OK, 124 s |

| Outro roteiro | Resultado |
|---|---|
| 4 · Simulação | 71 testes de serviço, 67 de tela e as ferramentas de agentes: OK |
| 7 · Cópias da simulação e das duas feitas pela versão anterior | Restauradas em banco isolado, com 48, 27 e 27 comparações iguais |
| 8 · Atualização da versão anterior | Do esquema 0016 ao 0027 sem perder linha. O dono recupera o acesso, e `--zerar` leva ao primeiro acesso |
| 9 · Segurança | Exame em separado, em [Segurança](#segurança) |
| 11 · Localização | Não testado com pessoas |
| Testes de cada etapa em instância vazia | Os testes próprios das etapas 120 a 140 passaram, cada um em instância ou banco novo. Rodaram em `b9004a8` ou depois, fora da rodada única |

As telas foram abertas em dois temas e cinco larguras: 113 telas, com contraste, nomes para leitor de tela, teclado e foco conferidos. Nenhum leitor de tela real foi usado.

### Volume

Base com 507 usuários, 204 agentes, 5.050 demandas, 10.008 execuções e 119 mil fatos, ocupando 467 MB. Cada valor é o tempo do meio em sete pedidos.

| Medida | Homologação | Produção |
|---|---|---|
| Minhas atividades | 196 ms | 204 ms |
| Demandas | 109 ms | 115 ms |
| Agentes | 26 ms | 30 ms |
| Monitor de agentes | 268 ms | 260 ms |
| Fábrica ao vivo | 149 ms | 136 ms |
| Cadastrar demanda | 53 ms | 62 ms |
| Maior espera para gravar durante o passe de avisos | 93 ms | 96 ms |
| Dez pessoas, 350 pedidos: metade até | 1.200 ms | 1.151 ms |
| Dez pessoas, 350 pedidos: 95% até | 1.985 ms | 1.980 ms |
| Memória da API, limite de 384 MB | 185 MB | 183 MB |

Na simulação, com perto de 180 mil registros, cinco pessoas abriram 80 vezes as telas de Custos, Métricas, Relatórios e Observabilidade. Todas responderam, e o pico da API foi de 425 MB, de um limite de 768.

### Homologação do usuário

O retrato da homologação do usuário, tirado no começo da fase e repetido depois da rodada, é idêntico em dados, versão, contêineres e volumes. O esquema dela continua 0016, porque ela não foi atualizada.

## Matriz dos 27 pedidos

Situação: **atendido** tem prova em instância vazia ou na simulação; **parcial** diz o que falta.

| Nº | Pedido | Etapa | Tela | Prova | Situação |
|---|---|---|---|---|---|
| 1 | Simulação com exemplos; homologação e produção vazias | 121 | Primeiro acesso; seletor da simulação | `ensaio141` (homologação, produção e simulação), `vazio121` | Atendido |
| 2 | Primeiro convite cadastra o dono, que cria usuários com perfil | 123, 125, 126 | Primeiro acesso; Usuários | `tela141` roteiro 1, `convite123` | Atendido |
| 3 | Entrada com login ou e-mail e senha, conforme o perfil | 124, 126 | Entrar | `tela141` roteiro 2, `sessao124`, `matriz125` | Atendido. Segundo fator e login corporativo não foram pedidos aqui e seguem ausentes |
| 4 | Tela e rota de login | 124 | `/entrar` | `tela124` | Atendido |
| 5 | Situação dos serviços em rota própria, com atalho e volta | 127 | `/status` | `status127`, `tela127` | Atendido |
| 6 | Administração moderna: criar, alterar, inativar, visualizar e listar | 127 a 131 | Cadastros da fábrica | `tela128`, `telas129`, `tela131`, `tela132` a `tela134` | Atendido nos cadastros. Os módulos técnicos usam o formulário comum, com histórico no lugar de inativar quando o registro é imutável |
| 7 | Escrever Markdown com editor usual de mercado | 135 | Documentos | `tela135`, `corpo135` | Atendido. Colagem testada com trechos no formato do Word e do Google Docs, não com os programas abertos |
| 8 | Fábrica ao vivo com animação dos estados e das passagens | 140 | Fábrica ao vivo | `cena140`, `tela140`, `tela35` | Atendido. Fluidez medida em navegador sem janela |
| 9 | Paginação e limite por página | 128, 131 | Todas as listas | `listas128`, `limites131`, `volume141` | Atendido |
| 10 | Homologação e produção só com o cadastro essencial | 121, 122 | Padrões da plataforma | `essencial122`, `vazio121` | Atendido |
| 11 | Menu lateral fixo e área central | 127 | Todas | `tela127`, `menu127` | Atendido |
| 12 | Dependência explícita e nomes de menu sugestivos | 129, 130 | Roteiro de implantação | `dependencias130`, `tela130`, `tela129` | **Parcial**: a localização pelos nomes não foi testada com pessoas |
| 13 | Separar telas de leitura das que criam e alteram | 128, 129 | Selo em cada tela | `telas129` | Atendido |
| 14 | Suspender acesso, último login, última atividade e volume | 126 | Usuários | `usuarios126`, `tela126`, `tela141` roteiro 2 | Atendido |
| 15 | Monitorar e inspecionar um agente | 139 | Monitor de agentes | `monitor139`, `tela139`, `tela141` roteiro 1 | Atendido. Custo aparece como “Sem dado”: o motor local não tem preço |
| 16 | Ver, decidir, pausar e cancelar atividades, com filas | 137 | Minhas atividades | `atividades137`, `tela137`, `tela141` roteiro 1 | Atendido para demandas, trabalhos de agente e planos. Revisões internas de outros módulos ficam na tela de cada um |
| 17 | Introdução em cada formulário técnico | 128, 131 | O que é e como usar | `tela131`, conferência dos 117 textos | Atendido |
| 18 | Responsáveis e autores são usuários cadastrados | 120, 132 a 134 | Estrutura, Agentes, Bases | `pessoas120`, `estrutura132`, `agentes133`, `saberes134` | Atendido. Evento antigo que guardou nome em texto continua como foi escrito |
| 19 | Agente com nome, profissão, setor, habilidades, chefe e código único | 133 | Agentes | `agentes133`, `tela133` | Atendido |
| 20 | Duplicidade entre “Conhecimento e RAG” e “Conhecimento · RAG” | 129, 134 | Bases de conhecimento | `tela129`, `saberes134` | Atendido |
| 21 | Menus por categoria | 129 | Menu lateral | `tela129`, `telas129` | Atendido |
| 22 | Baixar, visualizar e decidir sobre arquivos, com registro | 138 | Arquivos produzidos | `arquivos138`, `tela138`, `tela141` roteiro 1 | Atendido. PPTX só tem informações e download |
| 23 | Disposição de campos, rótulos e informações | 128, 131 | Todas | `tela141` roteiro 10 | Atendido nas cinco larguras e nos dois temas. Sem leitor de tela real |
| 24 | Um convite por instância, sem validade depois do uso | 123 | Primeiro acesso | `convite123`, `recupera141` | Atendido |
| 25 | Agentes com habilidades de React e React Native | 136 | Agentes; Verificações | `react136`, `tela136` | **Parcial**: o código é verificado e empacotado em ambiente isolado. Nenhum aparelho ou emulador foi usado, e não há modelo de linguagem para escrever o código |
| 26 | README, manuais e especificação sem etapas | 142 | Documentação | Etapa 142 | Pendente. Entra na 142 |
| 27 | Subir mantendo os cadastros ou, com `--zerar`, em base nova | 121, 124, 142 | Terminal | `recupera141 anterior`, `zerar121` | Atendido. O manual entra na 142 |

## Defeitos corrigidos

| Etapa | Defeito | Correção |
|---|---|---|
| 122 | Serviço morto por erro ou falta de memória não voltava | Volta sozinho, até dez vezes |
| 122 | Cada serviço era conferido a cada 2 segundos. Os ambientes parados ocupavam de 30% a 60% da máquina virtual, e a estreia de seis pessoas juntas chegava ao tempo limite | Confere rápido só ao subir e depois a cada 15 segundos. Com a simulação corrigida, o uso parado caiu para 16% a 19% |
| 124 | Dois cookies na mesma resposta chegavam ao navegador como um só | O portal repassa cada um |
| 124 | Dez pessoas juntas recebiam “muitos pedidos” | O limite passou a ser por sessão |
| 124 | Suspender ou bloquear deixava sessão aberta em um caminho | As sessões terminam na hora |
| 124 | Seis pessoas entrando juntas pela primeira vez deixavam a API cinco segundos parada pela própria cota de processador | Cota de 0,75 para 1,5. A estreia do grupo caiu de 12 a 13 s para 7 a 9 s |
| 125 | Responsável de escritório ou setor não via nenhum processo da fábrica | Passa a ver |
| 126 | Um administrador podia trocar a senha do dono e tomar a conta | Recusado |
| 127 | Endereço inexistente abria tela sem explicação | Página própria |
| 128 | Tabela do monitor passava da largura em 800 px | Corrigido |
| 130 | O roteiro mostrava totais de setores fora do alcance e travava com leituras simultâneas | Respeita o alcance e lê sem trava exclusiva |
| 131 | Ninguém conseguia aprovar a leitura de PDF ou imagem feita por outra pessoa; a investigação de impacto recusava o número vindo da tela; a janela de publicação usava o fuso do servidor; a ajuda da prioridade dizia o contrário do que a fila faz | Corrigidos |
| 131 | Assinatura gerada pela plataforma às vezes era recusada como se fosse senha digitada | O campo assinado pela plataforma não passa por esse exame |
| 131 | Custos e Métricas traziam inteiros os registros de todas as chamadas de IA. Várias aberturas juntas levavam a API da simulação a 722 de 768 MB, e processos ao lado eram mortos | Só os campos usados, com o mesmo resultado, e fila das leituras pesadas. Pico abaixo de 400 MB com cinco pessoas. `memoria141` confere |
| 131 | `tela83c` acusava como segredo um identificador sorteado com “a1” | Defeito do teste. Procura a palavra inteira |
| 131 | Quatro roteiros de tela aceitavam o aviso da gravação anterior e às vezes perdiam um campo | Defeito dos testes. Esperam a resposta da própria ação |
| 132 | Alocar demanda exigia a versão de outro cadastro | Usa a própria |
| 134 | Não dizia por que a pessoa não podia revisar | Diz antes de tentar |
| 134 | O exemplo da tela Memória citava um cliente da simulação, também em homologação e produção vazias | Exemplo neutro. `tela122` confere |
| 135 | PDF do documento era cortado sem aviso | O próprio PDF diz quantos parágrafos ficaram de fora |
| 137 | Entrega ilegível, contador do menu escondia rótulos e telas lentas com milhares de demandas | Nomes do cadastro, estilo próprio e índices |
| 137 | Pedir vários trabalhos juntos podia terminar em erro 500: o portal e o executor seguravam a fábrica em ordem contrária | O executor segura a fábrica antes de reservar. `falhas141` força o encontro dos dois |
| 138 | Planilha grande estourava a memória; dois desvios permitiam conteúdo ativo | Leitura por partes e recusa |
| 138 | Com o certificado aceito por exceção, **Baixar** falhava depois de seis segundos de página parada | A página busca o arquivo e explica a recusa. `tela138` espera nove segundos antes de baixar |
| 139 | Com base cheia e dez pessoas juntas, leituras pesadas passavam do limite, e a memória da API crescia até ela reiniciar | Consultas refeitas com o mesmo resultado, três leituras pesadas por vez e memória estável. `volume141` faz 350 pedidos, dez ao mesmo tempo |
| 137 | Uma vez por minuto o executor conferia os avisos de todas as pessoas sem soltar a trava da organização. Com 500 pessoas, quem gravava nessa hora esperava até 2,2 s | A trava é devolvida a cada décimo de segundo. A maior espera caiu para 0,09 s. `volume141` mede essa espera |
| 140 | O teste contava com o aviso de queda em todo reinício da API, mas ela passou a voltar tão depressa que às vezes a tela só espera | Defeito do teste. `tela140` cobre parada, com aviso obrigatório, e três reinícios rápidos sem pular nem repetir fato |
| 140 | Com muita história, abrir um registro e copiar os fatos para a Fábrica ao vivo percorriam tudo, e o banco ficava quase sempre ocupado | Colunas com índice (esquemas 0026 e 0027), leitura só do que é novo e compilação de consultas desligada. Abrir um registro na simulação foi de até 3 s para 1 a 4 ms, e ler Publicações inteira, de 1,2 s para 55 ms. Teste `eventos140` |

## Segurança

Outra sessão de agente examinou sessão, senha, convite, CSRF, cabeçalhos, envio de arquivo, texto colado, permissões e registros. Achou um problema alto, quatro médios e cinco baixos. Todos foram corrigidos com teste.

Não foram examinados: instrução escondida em documento, do começo ao fim, com agente; código ativo no editor visual; gravação em cada um dos 94 módulos; MCP, A2A e API com credencial válida; e falhas conhecidas nos pacotes, que exigem consulta à rede.

Riscos aceitos e registrados: sem HSTS; objeto comprimido dentro de PDF não é inspecionado; credencial da API pode valer até 10 minutos depois de a senha ser redefinida.

## Localização com pessoas

**Não testado com pessoas.** O usuário precisa tentar, sem ajuda. Sugestão de cinco tarefas:

1. Suspender o acesso de uma pessoa.
2. Descobrir por que uma demanda está parada.
3. Ligar um manual a um agente.
4. Baixar um arquivo que um agente produziu.
5. Ver quem aprovou uma decisão.

## Prontidão por ambiente

| Ambiente | Situação | O que falta para uso real |
|---|---|---|
| Simulação | Pronta para uso com dados inventados | Não se destina a uso real |
| Homologação | Pronta para uso com dados inventados, depois que o usuário atualizar a dele | Teste com pessoas |
| Produção | Só ensaio local | Segundo fator, login corporativo, modelo de IA conectado, servidor, certificado público, cópia fora da máquina, cofre de chaves, vigilância e parecer jurídico |

A decisão é humana e não foi tomada aqui.

## Limites

- A pasta do laboratório é fixa nos comandos. Outra máquina ou pasta não foi testada.
- A simulação acumulou perto de 180 mil registros de testes. As telas dela são mais lentas do que as de uma fábrica nova.
- Suítes da simulação rodam uma de cada vez. Em paralelo, disputam a trava da fábrica e param por tempo. O ensaio inteiro usa uma fila só: a máquina virtual tem dois processadores e, com duas filas, as consultas passam do tempo limite.
- Listas técnicas do portal mostram até 100 itens e avisam o corte. A ficha abre qualquer item pelo código.
- `devkit68`, `tela36`, `tela37`, `tela79`, `tela84` e os roteiros da pilha antiga já não faziam parte da lista e continuam fora.
- Portais abertos antes da etapa 127 usam a ponte antiga e podem travar em “Carregando…”. É preciso fechar e abrir.

## Reversão

`git revert` do commit desta etapa remove só testes e registro. Cada correção se desfaz pelo próprio commit.
