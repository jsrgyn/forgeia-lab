# ForgeIA Lab · Ciclo 8 · etapas 143 a 171

Da plataforma que organiza e simula para a plataforma que **trabalha com modelos de verdade**: layout novo, provedores conectados, equipes de agentes, fluxos com aprovação, integrações e preparo para produção. A simulação continua existindo, com os mesmos caminhos.

## Como executar

1. Abra uma nova sessão do agente na raiz `/Volumes/MyDisc/Projetos/forgeia-lab`.
2. Cole o texto da fase, que está em [INICIAR.md](INICIAR.md). Uma fase por sessão.
3. Ao fim da fase, confira as telas indicadas pelo agente e só então abra a próxima.

O agente lê primeiro o [MESTRE.md](MESTRE.md), que vale para todas as etapas, e depois o arquivo de cada etapa. Fatos sobre licenças e provedores estão em [FONTES.md](FONTES.md), com data e endereço. O seu texto original está em [PEDIDO.md](PEDIDO.md).

## Hierarquia

| Fase | Etapa | Arquivo | Depende de |
|---|---|---|---|
| 1 · Fundação | 143 | [Linha de base e decisões](fase-1-fundacao/143-linha-de-base-e-decisoes.md) | — |
| | 144 | [Configuração por escopo e isolamento](fase-1-fundacao/144-configuracao-por-escopo.md) | 143 |
| | 145 | [Cofre e saída controlada](fase-1-fundacao/145-cofre-e-saida-controlada.md) | 144 |
| 2 · Interface | 146 | [Base visual com componentes livres](fase-2-interface/146-base-visual.md) | 143 e a sua aprovação dos pacotes |
| | 147 | [Casca e área de trabalho](fase-2-interface/147-casca-e-area-de-trabalho.md) | 146 |
| | 148 | [Leitura e dispositivos](fase-2-interface/148-leitura-e-dispositivos.md) | 147 |
| | 149 | [Todas as telas no layout novo](fase-2-interface/149-telas-restantes.md) | 148 |
| 3 · Provedores | 150 | [Catálogo de provedores e conexões](fase-3-provedores/150-catalogo-e-conexoes.md) | 145, 149 |
| | 151 | [Adaptadores de texto](fase-3-provedores/151-adaptadores-de-texto.md) | 150 |
| | 152 | [Modelo local](fase-3-provedores/152-modelo-local.md) | 151 |
| | 153 | [Ponte pessoal com Claude Code e Codex](fase-3-provedores/153-ponte-pessoal.md) | 151 |
| | 154 | [Motor dos agentes](fase-3-provedores/154-motor-dos-agentes.md) | 151, 152 |
| | 155 | [Imagem, vídeo, áudio e fala](fase-3-provedores/155-midia.md) | 154 |
| | 156 | [Proteções de entrada, saída e falha](fase-3-provedores/156-protecoes.md) | 154, 155 |
| 4 · Equipes | 157 | [Agente: papel, objetivo e história](fase-4-equipes/157-agente-papel-objetivo-historia.md) | 154, 156 |
| | 158 | [Ferramentas e permissões](fase-4-equipes/158-ferramentas.md) | 156, 157 |
| | 159 | [Tarefas e critério de pronto](fase-4-equipes/159-tarefas.md) | 157, 158 |
| | 160 | [Equipes e processos](fase-4-equipes/160-equipes-e-processos.md) | 159 |
| | 161 | [Memória e conhecimento](fase-4-equipes/161-memoria-e-conhecimento.md) | 144, 151, 152, 160 |
| | 162 | [Kits de trabalho real](fase-4-equipes/162-kits.md) | 155, 158, 160, 161 |
| 5 · Fluxos | 163 | [Fluxos](fase-5-fluxos/163-fluxos.md) | 160 |
| | 164 | [Colaboração e paralelismo](fase-5-fluxos/164-colaboracao-e-paralelismo.md) | 163 |
| | 165 | [API REST, banco de dados e MCP](fase-5-fluxos/165-integracoes-de-dados.md) | 145, 158, 164 |
| | 166 | [Slack, e-mail, navegador e LangChain](fase-5-fluxos/166-canais-e-navegador.md) | 165 |
| | 167 | [Da demanda à revisão por agente](fase-5-fluxos/167-demanda-e-revisao-por-agente.md) | 162, 164, 166 |
| 6 · Produção | 168 | [Operação de produção](fase-6-producao/168-operacao-de-producao.md) | 167 |
| | 169 | [Ensaio completo](fase-6-producao/169-ensaio-completo.md) | 168 |
| | 170 | [README, manuais e configuração](fase-6-producao/170-manuais.md) | 169 |
| | 171 | [Auditoria final e integração na `main`](fase-6-producao/171-auditoria-e-integracao.md) | 170 |

## De cada pedido para a etapa

| Nº | Pedido do usuário | Etapa |
|---|---|---|
| 1 | Layout no estilo do TailGrids File Manager, com componentes livres, para TV, celular, relógio, tablet e computador | 146 a 149 |
| 2 | Conexão real com provedores por chave, assinatura do usuário ou modelo local, com regra padrão ou própria, novos provedores, autenticar e testar | 145, 150 a 153 |
| 3 | Kits que funcionam com os modelos configurados | 162 |
| 4 | Agentes e orquestradores trabalhando com o provedor configurado | 154, 160, 167 |
| 5 | Agentes de imagem (Nano Banana), vídeo, áudio e outros | 155 |
| 6 | Simulação continua com cadastro do tipo simulador e fluxo completo | 150, 154, 155, 169 |
| 7 | Frases quebradas e letras empilhadas | 148, 149 |
| 8 | Equipe com agente, tarefa, processo, ferramenta, conhecimento e memória; a saída de um alimenta o próximo | 157, 160 |
| 9 | Papel, objetivo e história; modelo, temperatura, delegação, modo verboso; YAML; saída esperada, dependência, execução ao mesmo tempo, saída estruturada, aviso ao concluir e entrada humana | 157, 159 |
| 10 | Processo sequencial ou hierárquico, com partida e entradas do caso | 160 |
| 11 | Ferramentas prontas e próprias, com permissão desenhada: arquivo, busca, código, MCP, API e banco | 158, 165 |
| 12 | Memória curta e longa, por fábrica, setor, equipe, agente e orquestrador; conhecimento com RAG, embedding e busca vetorial | 144, 161 |
| 13 | OpenAI, Gemini, Claude e local, por agente, setor ou objetivo; vários provedores na mesma equipe; chave fora do código; cache e tetos | 144, 151, 152, 154 |
| 14 | Fluxo por fora e equipe por dentro: início, escuta, rota, estado, ramificação e persistência | 163 |
| 15 | Colaboração, especialização, comunicação e desempenho; dividir só quando vale; habilidade e persona por etapa | 160, 162, 164 |
| 16 | LangChain, REST, banco, navegador, Slack, e-mail e MCP, um por vez, com registro e trabalho simultâneo | 145, 164 a 166 |
| 17 | Erros, repetição com limite, injeção de prompt, privacidade, conferência de entrada e saída, economia | 145, 156 |
| 18 | Docker, nuvem, segundo plano, monitoramento, testes, CI/CD, custo por caso, alerta e retorno | 145, 168 |
| 19 | Protótipo rápido com equipe; processo auditável com grafo, retomada e aprovação longa; conversa que converge | 163, 164, 167 |
| 20 | Manter o que existe e ligar tudo com lógica | 143, 149, 167, 171 |
| 21 | Muitas fábricas, setores, orquestradores e agentes, isolados, como empresas de verdade; agente que revisa o trabalho de outro | 144, 167 |
| 22 | Viável como simulador, homologação e produção | 143, 168, 169 |
| 23 | README, manuais e configuração atualizados, auditoria e integração na `main` | 170, 171 |

## O que depende de você

| Quando | O que decidir ou fazer |
|---|---|
| Fim da fase 1 | Aprovar a lista única de pacotes, com licença e motivo de cada um |
| Fase 3 | Criar as chaves no site de cada provedor, com limite de gasto lá também, e digitá-las **só na tela** da plataforma. Nunca na conversa |
| Fase 3 | Se quiser modelo local, instalar o Ollama ou outro servidor no Mac, com o guia da etapa 152 |
| Etapa 153 | Ler a conclusão sobre os termos do Claude e do ChatGPT |
| Etapa 166 | Conta de e-mail e espaço do Slack de teste, se quiser provar com serviço real |
| Etapa 169 | Rodar o roteiro com serviço real e pedir a alguém que tente cinco tarefas sem ajuda |
| Qualquer hora | Dizer se o portal pode ser aberto na rede local. Hoje ele só abre no próprio Mac, então celular, TV e relógio são testados por emulação |

## O que o pedido tinha e mudou de forma

- **Template File Manager:** é pago. O layout é próprio, com componentes livres e a mesma ideia de organização.
- **"ChatGPT vídeo":** a OpenAI desligou o Sora em 24/09/2026. Vídeo é atendido pelo Gemini, e outro provedor pode entrar.
- **Assinatura básica do Claude ou do ChatGPT:** não substitui a chave de API em um produto. Entra só como ponte pessoal, se os termos permitirem.
- **LangChain:** a plataforma aceita ferramentas do ecossistema, sem instalar a biblioteca.
- **Relógio:** recebe só a visão de pendências. Cadastro em tela desse tamanho não é utilizável.

A situação dos prompts anteriores está em [AUDITORIA-119-142.md](AUDITORIA-119-142.md).
