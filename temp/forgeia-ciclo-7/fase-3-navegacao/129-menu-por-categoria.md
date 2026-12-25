# 129 · Menu por categoria e fim das duplicidades

Fase 3 · Depende de: 128 · Pedidos 12, 13, 20 e 21

## Objetivo

Substituir a lista de 87 botões por categorias que uma pessoa nova entende, cada uma com nomes claros e um só lugar por assunto.

## Mapa de partida

Os nomes à direita são os módulos atuais. Confira com o inventário da 119. Você pode ajustar um nome se o teste de localização mostrar confusão, mas nenhum módulo pode sumir sem destino.

| Categoria | Tela nova | Natureza | Módulos atuais |
|---|---|---|---|
| Início | Painel | Somente leitura | Visão geral |
| | Roteiro de implantação | Operação | nova, etapa 130 |
| Meu trabalho | Minhas atividades | Operação | Minha fila; nova na etapa 137 |
| | Demandas | Operação | Demandas, Versões |
| | Arquivos para avaliar | Operação | nova, etapa 138 |
| | Conversas | Operação | Conversas |
| | Meus pedidos | Operação | Portal do solicitante |
| Acompanhar | Fábrica ao vivo | Somente leitura | Operação, Fábrica ao vivo |
| | Monitor de agentes | Somente leitura | Agentes; nova na etapa 139 |
| | Métricas | Somente leitura | Métricas e capacidade |
| | Relatórios | Operação | Relatórios e painéis, Analistas e BI |
| | Rastros de IA | Somente leitura | Observabilidade de IA |
| Cadastros da fábrica | Fábrica, escritórios e setores | Cadastro | Estrutura, Nova unidade |
| | Usuários e perfis | Cadastro | Pessoas e acesso |
| | Agentes | Cadastro | Pessoas e agentes |
| | Personas e especialidades | Cadastro | Biblioteca de personas, Personalidades e especializações, Personas e kits |
| | Orquestradores | Cadastro | Orquestração, Coordenação |
| | Ferramentas e habilidades | Cadastro | Biblioteca, Skills, Catálogo de recursos |
| Conhecimento | Bases de conhecimento (RAG) | Cadastro | Conhecimento · RAG, Conhecimento e RAG |
| | Documentos | Cadastro | Biblioteca editorial, Biblioteca de arquivos |
| | Regras da fábrica | Cadastro | Conhecimento (DNA, Atividades, Busca, Histórico) |
| | Memória | Cadastro | Memória e provas, Memórias |
| | Mapa de conhecimento | Somente leitura | Grafo de conhecimento |
| | Transferir conhecimento | Operação | Transferência de conhecimento |
| Processos e projetos | Modelos de processo | Cadastro | Processos, Fábrica de Software |
| | Projetos e planejamento | Cadastro | Produto e planejamento |
| | Execuções | Operação | Execução durável |
| Produção por área | Kits | Operação | Kit de Direção, Kit Jurídico, Kit de Operações, Kit de Finanças, Kit de Dados, Kit de Vendas, Kit de Social & Conteúdo, Kit de Marketing, Kit de Design, Kit de Programação |
| | Texto, imagem, áudio, vídeo e documentos | Operação | Revisão de texto, Estúdio de imagem, Áudio local, Vídeo local, Documentos locais, Design e UX |
| Engenharia | Código e tecnologias | Operação | Programação, Ferramentas técnicas, Engenharia e tecnologias, Runtimes e formatos |
| | Integração e entrega | Operação | Integração e entrega contínuas, Pipelines, Ambientes temporários, Artefatos e versões, Publicações, Infraestrutura |
| | Dados e SQL | Operação | Biblioteca SQL, Bancos de dados, Impacto no ERP |
| Qualidade | Qualidade e evidências | Operação | Central de qualidade, QA e evidências |
| | Avaliação de IA | Operação | Avaliações de IA |
| Atendimento | Chamados | Operação | Central de atendimento, Suporte e logs, Suporte, Entrada de incidentes |
| | Incidentes e mudanças | Operação | Incidentes e problemas, Prazos, serviços e mudanças |
| Inteligência artificial | Conexões e modelos | Cadastro | IA · Conexões, IA · Local, IA · Modelos e perfis, Gateway de IA |
| | Escolha de modelo | Cadastro | IA · Políticas de seleção, Comparação e roteamento |
| | Prompts | Cadastro | Engenharia de prompts |
| | Custos | Cadastro | Custos e orçamento |
| Integrações | Sistemas e APIs | Cadastro | Central de integrações, Central de APIs, Serviços e Git, Integrações · Google Workspace |
| | Acesso externo à plataforma | Cadastro | Clientes da API, Central MCP, Agentes externos (A2A), Interoperabilidade, Webhooks de saída |
| | Mensagens | Cadastro | E-mail, Notificações |
| Governança | Autonomia e emergência | Operação | Governança e emergência |
| | Segurança e privacidade | Cadastro | Segurança e privacidade, Segurança e operação |
| Sistema | Status | Somente leitura | página da etapa 127 |
| | Cópia e recuperação | Somente leitura | Recuperação |
| | Exportar e importar | Operação | Portabilidade |
| | Padrões da plataforma | Padrão da plataforma | perfis, estados, tipos e catálogos da etapa 121 |

## Construir

1. **Um registro de telas** em um só arquivo: chave, nome, descrição de uma linha, categoria, natureza, palavras de busca, permissão e disponibilidade. Menu, busca, rotas e manuais usam a mesma fonte.
2. **Categorias por perfil.** Quem não usa uma área não a vê. A ordem segue o trabalho: primeiro o que a pessoa faz, depois o que configura.
3. **Unificações com abas ou etapas**, e não um item de menu por módulo. Onde dois módulos editam o mesmo assunto, há uma tela de entrada. Onde são coisas distintas, explique a diferença em uma frase.
4. **Conhecimento:** "Conhecimento · RAG" cuida de bases e coleções; "Conhecimento e RAG" liga bases a agentes. São duas partes do mesmo assunto: viram abas de "Bases de conhecimento". O aprofundamento é da etapa 134.
5. **Endereço antigo continua funcionando** por redirecionamento, e a busca encontra pelo nome antigo, para que manuais e testes não se percam.
6. **Lista de telas** com filtro por natureza, para o administrador ver de uma vez o que é parametrização, operação, consulta e padrão.

## Pronto quando

- Teste automático prova que cada um dos 87 módulos e das telas fora do menu tem exatamente um destino, e que nenhuma operação ficou inalcançável.
- Vinte tarefas escritas em linguagem comum, como "suspender uma pessoa" ou "ligar um manual a um agente", chegam à tela certa pela busca ou em até três cliques.
- Nenhuma categoria tem dois itens com nome parecido. O menu do administrador cabe em 1280×850 com as categorias recolhidas.
- Tela com selo Somente leitura ou Padrão da plataforma não tem ação de gravar, conferido contra as operações reais.

## Commit

`feat(portal): [129] organizar menu por categoria e unificar telas duplicadas`
