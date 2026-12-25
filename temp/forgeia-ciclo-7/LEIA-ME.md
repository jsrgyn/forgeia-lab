# ForgeIA Lab · Ciclo 7 · etapas 119 a 142

Refatoração de acesso, navegação, cadastros e operação humana. O alvo principal é a **homologação** (https://127.0.0.1:4233), que passa a nascer vazia para o administrador montar a própria fábrica.

## Como executar

1. Abra uma nova sessão do agente na raiz `/Volumes/MyDisc/Projetos/forgeia-lab`.
2. Cole o texto da fase, que está em [INICIAR.md](INICIAR.md). Uma fase por sessão.
3. Ao fim da fase, confira as telas indicadas pelo agente e só então abra a próxima.

O agente lê primeiro o [MESTRE.md](MESTRE.md), que vale para todas as etapas, e depois o arquivo de cada etapa.

## Hierarquia

| Fase | Etapa | Arquivo | Depende de |
|---|---|---|---|
| 1 · Fundação | 119 | [Linha de base, cópias e decisões](fase-1-fundacao/119-linha-de-base.md) | — |
| | 120 | [Pessoas e fábricas saem do código](fase-1-fundacao/120-pessoas-e-fabricas-no-banco.md) | 119 |
| | 121 | [Homologação e produção nascem vazias](fase-1-fundacao/121-ambientes-vazios.md) | 120 |
| | 122 | [Módulos essenciais fora da simulação](fase-1-fundacao/122-modulos-essenciais.md) | 121 |
| 2 · Acesso | 123 | [Convite único e dono da instância](fase-2-acesso/123-convite-unico-e-dono.md) | 121 |
| | 124 | [Login, sessão e senha](fase-2-acesso/124-login-sessao-senha.md) | 123 |
| | 125 | [Perfis e permissões](fase-2-acesso/125-perfis-e-permissoes.md) | 124 |
| | 126 | [Gestão de usuários](fase-2-acesso/126-gestao-de-usuarios.md) | 125 |
| 3 · Navegação | 127 | [Rotas, menu lateral e página de status](fase-3-navegacao/127-rotas-menu-status.md) | 126 |
| | 128 | [Padrão de cadastro, formulário e paginação](fase-3-navegacao/128-padrao-cadastro-paginacao.md) | 127 |
| | 129 | [Menu por categoria e fim das duplicidades](fase-3-navegacao/129-menu-por-categoria.md) | 128 |
| | 130 | [Roteiro de implantação e dependências](fase-3-navegacao/130-roteiro-e-dependencias.md) | 129 |
| | 131 | [Telas restantes no padrão novo](fase-3-navegacao/131-telas-restantes.md) | 130 |
| 4 · Cadastros | 132 | [Fábrica, escritórios e setores](fase-4-cadastros/132-fabrica-escritorios-setores.md) | 131 |
| | 133 | [Agente como profissional](fase-4-cadastros/133-agente-profissional.md) | 132, 134 |
| | 134 | [Conhecimento, skills, ferramentas e memória](fase-4-cadastros/134-conhecimento-skills-ferramentas.md) | 132 |
| | 135 | [Editor Markdown](fase-4-cadastros/135-editor-markdown.md) | 134 |
| | 136 | [Habilidades de React e React Native](fase-4-cadastros/136-react-e-react-native.md) | 133, 134, 135 |
| 5 · Operação | 137 | [Minhas atividades](fase-5-operacao/137-minhas-atividades.md) | 133 |
| | 138 | [Arquivos produzidos](fase-5-operacao/138-arquivos-produzidos.md) | 137 |
| | 139 | [Monitor de agentes](fase-5-operacao/139-monitor-de-agentes.md) | 138 |
| | 140 | [Fábrica ao vivo](fase-5-operacao/140-fabrica-ao-vivo.md) | 139 |
| 6 · Entrega | 141 | [Ensaio completo](fase-6-entrega/141-ensaio-completo.md) | 140 |
| | 142 | [Manuais e entrega](fase-6-entrega/142-manuais-e-entrega.md) | 141 |

Na fase 4, a ordem de execução é 132, 134, 133, 135, 136.

## De cada pedido para a etapa

| Nº | Pedido do usuário | Etapa |
|---|---|---|
| 1 | Simulação com exemplos; homologação e produção vazias | 121 |
| 2 | Primeiro convite cadastra o administrador dono, que cria usuários com perfil | 123, 125, 126 |
| 3 | Usuários entram com login ou e-mail e senha, conforme o perfil | 124, 126 |
| 4 | Tela e rota de login | 124 |
| 5 | Situação dos serviços em rota própria, com atalho e volta | 127 |
| 6 | Administração moderna: criar, alterar, inativar, visualizar e listar | 127 a 131 |
| 7 | Escrever Markdown com um editor usual de mercado | 135 |
| 8 | Fábrica ao vivo com animação de cada estado e das passagens de trabalho | 140 |
| 9 | Paginação e limite de registros por página | 128, 131 |
| 10 | Homologação e produção só com o cadastro essencial | 121, 122 |
| 11 | Menu lateral fixo e área central de trabalho | 127 |
| 12 | Dependência explícita e nomes de menu sugestivos | 129, 130 |
| 13 | Separar telas de leitura das que criam, alteram e inativam | 128, 129 |
| 14 | Suspender acesso, último login, última atividade e volume | 126 |
| 15 | Monitorar e inspecionar um agente | 139 |
| 16 | Pessoa vê, decide, pausa e cancela atividades, com filas por situação | 137 |
| 17 | Introdução em formulário técnico: o que é, para que serve, como configurar | 128, 131 |
| 18 | Responsáveis e autores são usuários cadastrados | 120, 132 a 134 |
| 19 | Agente com nome, profissão, setor, habilidades, chefe e identificador único | 133 |
| 20 | Duplicidade entre "Conhecimento e RAG" e "Conhecimento · RAG" | 129, 134 |
| 21 | Menus por categoria: parametrização, consulta e padrão da plataforma | 129 |
| 22 | Baixar, visualizar e decidir sobre arquivos produzidos, com registro de quem decidiu | 138 |
| 23 | Disposição de campos, rótulos e informações | 128, 131 |
| 24 | Um convite por instância, sem validade depois do uso | 123 |
| 25 | Agentes com habilidades de React e React Native | 136 |
| 26 | README, manuais e especificação do produto inteiro, sem etapas, com passo a passo dos três ambientes | 142 |
| 27 | Subir a homologação mantendo os cadastros ou, com `--zerar`, em base nova | 121, 124, 142 |

A situação dos prompts anteriores está em [AUDITORIA-31-118.md](AUDITORIA-31-118.md).
