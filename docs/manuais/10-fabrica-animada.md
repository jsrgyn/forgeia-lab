# 10 · Fábrica animada (escritório virtual)

Manual da **Fábrica ao vivo**: o escritório virtual com uma mesa por agente, a visão de eventos **Ao vivo** e o **Modo TV**. Complementa [MANUAL §14 · Operação e Fábrica ao vivo](../MANUAL.md#14-operação-e-fábrica-ao-vivo). Conectores em [08](08-ferramentas-conexoes.md); comunicação em [09](09-comunicacao.md).

## Situação

| Recurso | Situação | Evidência |
|---|---|---|
| Escritório com mesas, filtros, paginação, zoom, ficha | Real e testado no laboratório (Chromium 390 px e 1920×1080) | [etapa 35](../ciclo-3/etapa-35.md), `tests/tela35.mjs` |
| Atualização em tempo real (SSE), desconectar e reconectar | Real e testado | [etapa 35](../ciclo-3/etapa-35.md) |
| Modo Demonstração (100 agentes “Exemplo N”) | **Simulado**, gerado pela API (`office.py`), não grava nada | [etapa 35](../ciclo-3/etapa-35.md) |
| Agentes em si | Simulados: não há modelo de linguagem; o campo Modelo mostra “Simulação” quando não há outro | `office.py` |
| Modo TV na página inicial e TV de totais | Real e testado em navegador headless | [etapas 34](../ciclo-3/etapa-34.md) e [35](../ciclo-3/etapa-35.md) |
| Celular (retrato, toque, pinça) | Testado em emulação 390×844 com toque; **pinça física e teclado nativo não testados** | [etapa 34](../ciclo-3/etapa-34.md) |
| TV física, controle remoto, FPS sustentado | **Não testado** | [etapas 34 e 35](../ciclo-3/etapa-35.md) |
| Acessibilidade | Modo lista, movimento reduzido, teclado; **sem auditoria com leitor de tela nem certificação WCAG** | [etapa 54](../ciclo-3/etapa-54.md) |
| Conversa completa entre agentes no escritório | **Ausente** no escritório; ele mostra só o resumo da última delegação | `office.py` |

## Pré-requisitos

1. Pilha de simulação ativa conforme a [etapa 54 · Guia de operação](../ciclo-3/etapa-54.md#guia-de-operação). O recurso só existe com o ensaio de ciclo ativo e para projetos não listados em `FORGEIA_DISABLED_PROJECTS`.
2. Abrir http://127.0.0.1:4232 e escolher o perfil em **SIMULAÇÃO · PERFIL LOCAL**.

## Perfil e permissão

- Ver: qualquer perfil com **Ler** no projeto. Cada perfil vê somente o próprio projeto (Aurora ou Boreal), pelo isolamento RLS.
- **Inativar** agente e atalhos de configuração (Estrutura, Pessoas e agentes, Designer, Biblioteca): só quem tem **Gerenciar modelo**, e apenas em **Ao vivo**.
- A TV de totais troca a sessão interativa por uma credencial **somente leitura** de até 15 minutos.

## Abrir

1. Escolha, por exemplo, **Ana** no seletor.
2. Abra **Acompanhar → Fábrica ao vivo**. A aba **Eventos** mostra o que acontece agora.
3. Clique em **Fábrica ao vivo**. O cabeçalho mostra o modo (AO VIVO), o título e um relógio.
4. Aguarde a linha de estado **Sincronizado · Última atualização hh:mm:ss**.

## Visão “Ao vivo” (lista de eventos)

| Elemento | Uso |
|---|---|
| **Setor observado** | Todos, Administração, Produto, Engenharia, Operações, Autoria, QA, Qualidade, Suporte |
| Linha de estado | Fila · Espera máxima · p50 · p95 · Falhas · Tentativas · Devoluções distintas · Decisões humanas · “Tokens e custos indisponíveis” |
| Alertas | `setor · código · Falha` |
| **Exportar eventos exibidos** | Baixa `historico.json` só com o que está na tela |
| Lista | `#seq · data · setor · código · tipo · vN · agente`; histórico de 30 dias |

## Escolher setor e localizar agentes

1. No escritório, use a fileira de botões de setor (gerados pelos setores existentes) ou **Mapa geral** para voltar a todos (também zera zoom, busca e filtro).
2. **Buscar agente** procura por nome e função.
3. **Estado** filtra por um dos 12 estados (tabela abaixo).
4. As mesas aparecem em salas por setor, **12 por página**. Use **Anterior** e **Próxima**; a linha mostra `N agentes · página X`.
5. Se nada combinar: “Sem agentes neste recorte.”

**Exemplo:** Ana, Fábrica ao vivo → Exibição **Demonstração** → setor Engenharia → Estado **Esperando fila** → clique na mesa “Exemplo 1”.

## Consultar tarefas e conversas autorizadas

- Clique numa mesa para abrir a **Ficha do agente**: nome; função · responsável humano · estado; Ferramenta, Habilidades, Modelo; Prazo; até 12 tarefas (`código vN · estado`). **Fechar ficha** encerra.
- Abaixo do mapa (só em Ao vivo): **Fila · próximo trabalho**, cada tarefa (`código · especialidade · estado · segundos`) e cada demanda (`código · estado · minutos · motivo` para Devolvida ou Bloqueada).
- **Conversas:** quando a última mensagem de uma delegação é do tipo delegar, o agente fica **Conversando** e a mesa mostra o resumo dessa mensagem. A caixa de mensagens completa fica em Cadastros da fábrica → Orquestradores → aba Delegações. Nada é inferido: o estado vem das operações registradas.

## Mudanças de estado

| Estado | Quando aparece |
|---|---|
| Livre | Agente ativo sem tarefa |
| Pausado | Agente pausado ou tarefa pausada |
| Esperando fila | Tarefa na fila |
| Esperando humano | Tarefa aguardando decisão humana |
| Falha | Tarefa em falhas |
| Conversando | Delegação em andamento |
| Bloqueado | Demanda da tarefa bloqueada |
| Programando · Testando · Planejando · Lendo | Tarefa executando, conforme função (Programador, QA, Arquiteto/Líder técnico, demais) |
| Desconectado | Estado previsto na legenda |

Abra **Legenda** para ver a cor de cada estado. Quando um agente é inativado, aparece por instantes “*Nome* · saída confirmada”.

**Inativar:** na ficha, escolha **Transferir N tarefa(s)** para outro agente da mesma função e nível (ou Sem destino se não houver tarefas), clique **Inativar** e confirme a caixa “Inativar … e transferir …?”. O agente inativo some do escritório. Para desfazer, em Cadastros da fábrica → Agentes abra o agente e use **Revalidar permissões** e depois **Ativar**; as tarefas transferidas não voltam sozinhas.

## Tempo real × simulação

| Exibição | Fonte | Grava algo? |
|---|---|---|
| **Ao vivo** | Fila e agentes reais do laboratório; recarrega a cada novo evento | Só ações explícitas (Inativar) |
| **Demonstração** | 100 agentes fictícios criados pela API | Não |
| **Reprodução histórica** | Eventos já recebidos; controle deslizante **Evento** mostra data, código e resumo | Não |

O relógio usa o horário do servidor; **Fuso horário** muda apenas a exibição.

## Modo TV

Há duas formas:

1. **Página inicial → Modo TV** (`/?tv`): mostra só a saúde de API, Banco de dados e Worker (“Operacional” ou “Sem confirmação”). Sem nomes, formulários ou ações.
2. **TV · encerrar sessão e exibir totais** (no escritório, em Ao vivo ou Demonstração): encerra sua sessão e mostra **Agentes**, **Fila** e **Gargalos** (falha, bloqueio ou espera humana), com indicação “Ao vivo” ou “Demonstração”. Atualiza a cada 10 s. O botão fica desabilitado se o quadro estiver congelado.

Controles da TV: **Ocultar indicadores** / **Mostrar indicadores**, **Tela cheia** (só se o dispositivo permitir; senão “Tela cheia indisponível neste dispositivo.”), **Sair da TV**. Setas movem o foco e Enter ativa. Trocar de aba mascara os dados (“Exibição pausada”). Após 15 min aparece “Totais indisponíveis”. Para voltar: **Sair da TV** e escolher o perfil de novo. Qualquer escrita com a credencial da TV é recusada (401/403).

## Celular

- Em retrato estreito (até 650 px), o resumo por setor aparece primeiro; toque em **Abrir mapa** / **Ocultar mapa**.
- Arraste para panorâmica; pinça com dois dedos amplia de 0,6× a 2×.
- Girar o aparelho preserva ficha aberta e zoom.

## Zoom, filtros e lista

- **Ampliar** (＋) e **Reduzir** (−) em passos de 0,2 (0,6× a 2×).
- **Modo lista** troca o desenho das mesas por lista; **Ver salas** volta.
- Com o foco no **Mapa navegável**, setas rolam o mapa.

## Reconexão

1. **Desconectar** congela o quadro: “Desconectado · quadro congelado”.
2. **Reconectar** retoma: “Sincronizado”.
3. Com a aba oculta, a atualização pausa e retoma ao voltar.
4. Se houver lacuna na sequência, aparece “Reconciliação de lacuna em andamento” e a lista é recarregada.
5. Antes de agir após reconectar, confira a fila (ver [MANUAL §18](../MANUAL.md#18-solução-de-problemas), “Desatualizado”).

## Acessibilidade

- **Modo lista** como alternativa ao desenho; cada mesa é um botão com nome e estado.
- **Reduzir movimento** pausa animações; a preferência de movimento reduzido do sistema também é respeitada. Mesas fora da tela pausam animações.
- Link “Ir para o painel” na página inicial; foco visível; navegação por teclado no mapa e na TV.
- **Desempenho** mostra memória JavaScript aproximada quando o navegador informa.

## Verificar resultado

- Em Ao vivo, o número **Fila** do resumo deve coincidir com a fila da API (assim o teste 35 confere).
- Em Demonstração: 100 agentes, 12 mesas por página, “Exemplo 13” na página 2.

## Logs e auditoria

- Eventos: **Exportar eventos exibidos** (visão Ao vivo).
- Inativações e transferências: **Auditoria** de Cadastros da fábrica → Agentes.
- Execuções por agente: página **Agentes** do portal.

## Erros comuns

| Sintoma | Causa | Correção |
|---|---|---|
| “Carregando escritório…” persistente ou mensagem de erro | Sessão expirada ou API indisponível | Reescolher o perfil; conferir saúde |
| “Sessão indisponível. Confira o acesso.” | Perfil sem Ler ou sessão trocada | Entrar novamente |
| Operação não aparece | Projeto desativado ou ensaio de ciclo inativo | Conferir `FORGEIA_DISABLED_PROJECTS` |
| Botão TV desabilitado | Quadro congelado | **Reconectar** |
| “Totais indisponíveis” na TV | Credencial de 15 min vencida | **Sair da TV** e entrar de novo |
| `429` ao entrar | Limite de 30 logins por minuto | Aguardar Retry-After (60 s) |
| `502` do portal | Intermitência do proxy | Ver [etapa 54 · Contingência](../ciclo-3/etapa-54.md#contingência) |

## Como desativar ou desfazer

- Sair do escritório: clique em **Ao vivo** ou em outra página.
- Sair da TV: **Sair da TV**.
- Desativar o recurso para um projeto: `FORGEIA_DISABLED_PROJECTS` (ver [MANUAL §15](../MANUAL.md#15-novo-escritório-por-modelo-segundo-negócio-e-portabilidade)).
- Reverter software: voltar às imagens da etapa 34 (conforme [etapa 35](../ciclo-3/etapa-35.md)); sem migração.

## Pontos não confirmados

- O estado **Desconectado** está na legenda, mas nenhum caminho do código o atribui a um agente.
- A **Reprodução histórica** mostra “resumo” do evento quando existir; não foi verificado se os eventos têm esse campo.
- Demonstração não tem função de agente; a busca considera só o nome.
