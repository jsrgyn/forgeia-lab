# 131 · Telas restantes no padrão novo

- Estado: validada localmente em 2026-12-26 (America/Sao_Paulo).
- Base: commit da etapa 130, branch `forgeia/ciclo-7-119-142`.

## O que mudou

| Item | Onde |
|---|---|
| Limite único do que uma tela recebe: a lista chega cortada, com o total, e o resto vem por página com busca e filtro | [vistas.py](../../../apps/api/vistas.py) |
| Visão geral e Monitor de agentes calculados no servidor. O navegador não baixa mais todas as demandas | [painel.py](../../../apps/api/painel.py), [Painel.jsx](../../../apps/web/Painel.jsx) |
| Peças comuns das telas de módulo: lista, ficha, operação recolhida, confirmação com o efeito, escolha com busca | [Colecao.jsx](../../../apps/web/Colecao.jsx), [campos.jsx](../../../apps/web/campos.jsx) |
| Os 33 módulos desenhados pelo servidor mudaram de uma vez | [Evo.jsx](../../../apps/web/Evo.jsx) |
| Os painéis próprios foram refeitos um a um | `apps/web` |
| Ajuda em cinco partes para todas as 109 telas e abas | [introducoes.json](../../../apps/web/conteudo/introducoes.json) |
| Nome de pessoa e de agente no lugar do identificador | [nomes.js](../../../apps/web/nomes.js), [admin.py](../../../apps/api/admin.py) |
| Hash, identificador e JSON em **Detalhes técnicos**, com botão de copiar | [Pecas.jsx](../../../apps/web/Pecas.jsx) |
| Recusa sem mensagem própria dizia sempre "Acesso negado". Agora diz o motivo do tipo: campos, conflito ou acesso | [catalog.py](../../../apps/api/catalog.py) |
| Saíram o quadro antigo (`Board.jsx`), as contas no navegador e os estilos globais (`legado.css` virou `conteudo.css`, sem regra sem uso) | `apps/web` |

Não há tabela nova nem mudança de dado gravado.

## Todas as telas

"Varredura" é [tela131](../../../tests/tela131.mjs): abre cada tela em cinco larguras, claro e escuro, por teclado, com a base cheia e com a base vazia. Vale para todas as linhas. "Serviço" é a suíte do módulo no servidor.

| Tela | Antes | Agora | Teste próprio | Aprofunda em |
|---|---|---|---|---|
| Início · Painel | O navegador baixava todas as demandas e fazia as contas | Números prontos do servidor, dez itens por setor | tela128 | — |
| Início · Roteiro de implantação › Roteiro | Já no padrão desde a 130 | Ganhou limite e ajuda | tela130 | — |
| Início · Roteiro de implantação › Prontidão | Já no padrão desde a 130 | Ganhou limite e ajuda | tela130 | — |
| Início · Roteiro de implantação › Modelos prontos | Já no padrão desde a 130 | Ganhou limite e ajuda | tela130 | — |
| Meu trabalho · Minhas atividades | Já no padrão desde a 128 | Ganhou limite e ajuda | tela128, tela129, tela35, tela42 | 137 |
| Meu trabalho · Demandas › Todas | Já no padrão desde a 128 | Ganhou limite e ajuda | tela124, tela127, tela128, tela130 | — |
| Meu trabalho · Demandas › Versões | Já no padrão desde a 128 | Ganhou limite e ajuda | tela128 | — |
| Meu trabalho · Conversas | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela110, tela116 | — |
| Meu trabalho · Meus pedidos | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela114 | — |
| Acompanhar · Fábrica ao vivo › Eventos | Lista solta de eventos | Eventos com filtro de setor e exportação | tela35, tela42, tela58, tela83 | 140 |
| Acompanhar · Fábrica ao vivo › Escritório | Desenho com cores ilegíveis no tema claro | Mesma cena, legenda legível, ficha e filas paginadas | tela35, tela42, tela58, tela83 | 140 |
| Acompanhar · Monitor de agentes | Todas as execuções numa página | Execuções paginadas, com filtro por situação e especialidade | tela128 | 139 |
| Acompanhar · Métricas | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela113 | — |
| Acompanhar · Relatórios › Relatórios e painéis | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela113 | — |
| Acompanhar · Relatórios › Análise de base | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela52 | — |
| Acompanhar · Rastros de IA | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela103 | — |
| Cadastros da fábrica · Fábrica, escritórios e setores › Estrutura | Já no padrão desde a 128 | Ganhou limite e ajuda | tela127, tela128, tela129, tela130 | 132 |
| Cadastros da fábrica · Fábrica, escritórios e setores › Nova unidade | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | gravar131 | — |
| Cadastros da fábrica · Usuários | Já no padrão desde a 128 | Ganhou limite e ajuda | tela122, tela125, tela126, tela127 | — |
| Cadastros da fábrica · Perfis e permissões › Perfis | Já no padrão | Só a ajuda e o contraste da matriz | tela122, tela125 | — |
| Cadastros da fábrica · Perfis e permissões › Exceções da fábrica | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela35 | — |
| Cadastros da fábrica · Agentes | Já no padrão desde a 130 | Ganhou limite e ajuda | tela124, tela129, tela130, tela82 | 133 |
| Cadastros da fábrica · Personas e especialidades › Personas prontas | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela88 | 133 |
| Cadastros da fábrica · Personas e especialidades › Personalidades | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela83, tela84, tela85 | 133 |
| Cadastros da fábrica · Personas e especialidades › Pacotes | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela57 | 133 |
| Cadastros da fábrica · Orquestradores › Planos | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela58, tela79 | — |
| Cadastros da fábrica · Orquestradores › Delegações | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | gravar131 | — |
| Cadastros da fábrica · Ferramentas e habilidades › Ferramentas | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | gravar131 | 134 |
| Cadastros da fábrica · Ferramentas e habilidades › Habilidades | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | gravar131 | 134 |
| Cadastros da fábrica · Ferramentas e habilidades › Catálogo | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela115 | — |
| Conhecimento · Bases de conhecimento › Bases e coleções | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela81 | 134 |
| Conhecimento · Bases de conhecimento › Ligar a agentes | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela129, tela82 | 134 |
| Conhecimento · Documentos › Editorial | Editor e listas na mesma coluna | Lista, texto e dados separados; abas no celular | tela47, tela84 | 135 |
| Conhecimento · Documentos › Arquivos | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela83b | 138 |
| Conhecimento · Regras da fábrica | Já no padrão desde a 130 | Ganhou limite e ajuda | tela122, tela125, tela128, tela130 | — |
| Conhecimento · Memória › Memórias e provas | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela107 | 134 |
| Conhecimento · Memória › Memória de trabalho | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | gravar131, tela107 | 134 |
| Conhecimento · Mapa de conhecimento | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela108 | — |
| Conhecimento · Transferir conhecimento | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela86 | — |
| Processos e projetos · Modelos de processo › Processos | Já no padrão desde a 130 | Ganhou limite e ajuda | tela124 | — |
| Processos e projetos · Modelos de processo › Fábrica de software | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | serviço e varredura | — |
| Processos e projetos · Projetos e planejamento | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela92 | — |
| Processos e projetos · Execuções | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela129 | — |
| Produção por área · Kits › Direção | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | gravar131 | — |
| Produção por área · Kits › Jurídico | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | gravar131, tela-area | — |
| Produção por área · Kits › Operações | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | gravar131 | — |
| Produção por área · Kits › Finanças | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | gravar131 | — |
| Produção por área · Kits › Dados | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | serviço e varredura | — |
| Produção por área · Kits › Vendas | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | gravar131 | — |
| Produção por área · Kits › Social & Conteúdo | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela71 | — |
| Produção por área · Kits › Marketing | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela70 | — |
| Produção por área · Kits › Design | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela69 | — |
| Produção por área · Kits › Programação | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela68 | — |
| Produção por área · Texto, imagem, áudio, vídeo e documentos › Texto | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela62 | — |
| Produção por área · Texto, imagem, áudio, vídeo e documentos › Imagem | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela63 | — |
| Produção por área · Texto, imagem, áudio, vídeo e documentos › Áudio | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela65 | — |
| Produção por área · Texto, imagem, áudio, vídeo e documentos › Vídeo | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela64 | — |
| Produção por área · Texto, imagem, áudio, vídeo e documentos › Documentos | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela66 | — |
| Produção por área · Texto, imagem, áudio, vídeo e documentos › Protótipos | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela49 | — |
| Engenharia · Código e tecnologias › Projetos e decisões | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | gravar131 | — |
| Engenharia · Código e tecnologias › Verificações | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela67 | — |
| Engenharia · Código e tecnologias › Formatos | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela53 | — |
| Engenharia · Código e tecnologias › Agente de código | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | serviço e varredura | — |
| Engenharia · Integração e entrega › Integração | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela94 | — |
| Engenharia · Integração e entrega › Pipelines | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela94 | — |
| Engenharia · Integração e entrega › Ambientes | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela94 | — |
| Engenharia · Integração e entrega › Artefatos | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | serviço e varredura | — |
| Engenharia · Integração e entrega › Publicações | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela129 | — |
| Engenharia · Integração e entrega › Infraestrutura | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela99 | — |
| Engenharia · Dados e SQL › Consultas | Editor com listas inteiras ao lado | Consultas paginadas, busca de banco e resultado em tabela | tela85 | — |
| Engenharia · Dados e SQL › Conexões de leitura | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela48, tela52, tela85 | — |
| Engenharia · Dados e SQL › Impacto no ERP | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela109 | — |
| Qualidade · Qualidade e evidências › Central de qualidade | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | gravar131 | — |
| Qualidade · Qualidade e evidências › Casos e provas | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela50 | — |
| Qualidade · Avaliação de IA | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela104 | — |
| Atendimento · Chamados › Atendimento | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela114, tela89 | — |
| Atendimento · Chamados › Registros técnicos | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela51 | — |
| Atendimento · Chamados › Defeitos | Já no padrão desde a 128 | Ganhou limite e ajuda | tela128, tela42 | — |
| Atendimento · Chamados › Entrada de fora | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela42 | — |
| Atendimento · Incidentes e mudanças › Incidentes e problemas | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela101 | — |
| Atendimento · Incidentes e mudanças › Prazos e mudanças | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela101 | — |
| Inteligência artificial · Conexões e modelos › Conexões | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | serviço e varredura | — |
| Inteligência artificial · Conexões e modelos › Modelos locais | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | gravar131 | — |
| Inteligência artificial · Conexões e modelos › Perfis de modelo | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | gravar131 | — |
| Inteligência artificial · Conexões e modelos › Gateway | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela61 | — |
| Inteligência artificial · Escolha automática › Regras de escolha | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | gravar131 | — |
| Inteligência artificial · Escolha automática › Comparação | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela104 | — |
| Inteligência artificial · Prompts | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela104 | — |
| Inteligência artificial · Custos | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela112 | — |
| Integrações · Sistemas e APIs › APIs | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela59 | — |
| Integrações · Sistemas e APIs › Conectores | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela39 | — |
| Integrações · Sistemas e APIs › Serviços e Git | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela46 | — |
| Integrações · Sistemas e APIs › Google Workspace | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela83c | — |
| Integrações · Acesso externo à plataforma › Clientes da API | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela40, tela43 | — |
| Integrações · Acesso externo à plataforma › MCP | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela60 | — |
| Integrações · Acesso externo à plataforma › Agentes de fora | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela111 | — |
| Integrações · Acesso externo à plataforma › Pacotes de troca | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela-area | — |
| Integrações · Acesso externo à plataforma › Webhooks | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela41 | — |
| Integrações · Mensagens › Meus avisos | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela45 | — |
| Integrações · Mensagens › E-mail | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela130, tela44 | — |
| Governança · Autonomia e emergência | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela116 | — |
| Governança · Segurança e privacidade › Segurança e privacidade | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | gravar131 | — |
| Governança · Segurança e privacidade › Operação segura | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | gravar131 | — |
| Governança · Trilha de registros | Todas as seções de uma vez, lista até onde o módulo mandava | Seções com lista paginada, ficha e operação recolhida | tela129 | — |
| Sistema · Cópia e recuperação | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela38 | — |
| Sistema · Padrões da plataforma › O que vem pronto | Já no padrão desde a 129 | Ganhou limite e ajuda | tela129 | — |
| Sistema · Padrões da plataforma › Todas as telas | Já no padrão desde a 129 | Ganhou limite e ajuda | serviço e varredura | — |
| Sistema · Exportar e importar | Painel próprio, com a lista inteira e os formulários abertos | Lista paginada com busca, ficha e operações recolhidas, efeito dito antes | tela37 | — |
| Sistema · Peças da interface | Já no padrão desde a 128 | Ganhou limite e ajuda | serviço e varredura | — |

A última coluna é a etapa que aprofunda a tela. Nenhuma ficou fora do padrão comum.

## Decisões

- O corte mora num lugar só, na saída do módulo. Módulo novo nasce com limite, sem código próprio.
- Campo que escolhe em lista longa vira busca no servidor. Abaixo de 100 opções continua sendo uma lista.
- Lista cortada mostra os mais novos. Em campos, a ordem alfabética do módulo é mantida.
- O seletor de tema dentro do editor e da Biblioteca SQL saiu: vale a aparência escolhida na conta. O papel da prévia continua à parte.
- O filtro por marcador da biblioteca editorial virou busca, que também procura nos marcadores. O indicador de memória do navegador saiu por não ajudar a decidir nada.

## Como repetir

```sh
. ./engine.sh
python3 -B tests/operacoes131.py          # nenhuma operação perdida
python3 -B tests/limites131.py            # rotas e módulos com limite
sh tests/suite.sh painel131               # números da Visão geral
node tests/tela131.mjs                    # base cheia, na simulação
node tests/gravar131.mjs                  # formulários sem roteiro próprio
sh instancia criar staging ensaio         # base vazia
node tests/tela123.mjs ensaio
node tests/tela131.mjs ensaio
```

As telas da simulação foram conferidas uma por vez. Duas baterias juntas na mesma máquina dão falha por demora.

## Resultado

| Critério | Resultado |
|---|---|
| Tabela cobre 100% das telas | 109 linhas, geradas do registro de telas |
| Nenhuma lista sem limite no servidor | `limites131`: 34 rotas enumeradas, 90 módulos medidos, 661 listas cortadas, 773 de 773 itens lidos por página |
| Ajuda com as cinco partes | Conferida em todas as telas por `tela131`, na tela e no arquivo |
| Sem janela do navegador e sem JSON cru | Nenhuma ocorrência nas duas bases |
| Larguras, teclado e dois temas | Base cheia: 109 telas e abas. Base vazia: 105, mais três de outra função, que dizem quem pode conceder |
| Operações de antes | `operacoes131`: 1.023 conferidas, nenhuma perdida. `gravar131`: 19 formulários e ações, em 17 telas sem roteiro próprio, aceitos pelo servidor |
| Regressão na simulação | 64 roteiros de tela em série, todos aprovados. 76 suítes de serviço aprovadas na rodada final. Tutoriais 7 a 17 aprovados |
| Regressão em instância vazia | Aprovados: vazio121, zerar121, essencial122, trabalho122, tela122, convite123, tela123, sessao124, tela124, matriz125, tela125, usuarios126, tela126, tela127, status127, menu127, listas128, tela130, dependencias130, faltas130 e tela131 |

## O que a regressão achou

| Defeito | Correção |
|---|---|
| Texto e legenda da Fábrica ao vivo ilegíveis no tema claro (contraste 1,3) | Cor em um ponto ao lado, texto na cor da tela |
| Traço "não" da matriz de perfis com contraste 3,99 | Cor mais escura |
| Dois diagramas na mesma tela com o mesmo identificador | Identificador próprio em cada desenho |
| Coordenação, Biblioteca, Central MCP, Central de APIs, Modelos e Políticas só ofereciam as 100 primeiras opções em alguns campos | Campo com busca |
| Conflito de versão respondia "Acesso negado" | "Os dados mudaram. Atualize a tela e repita." |
| Rótulos de resultado sem acento, como "Requisicao" | Acento posto no nome da chave |
| "ForgeIA LabAcesso" colado na tela de entrada | Espaço entre os dois |

## Limites

- As listas de agente em Google Workspace mostram os 100 mais novos. Os outros entram pelo identificador.
- Instruções de habilidades e ferramentas já registradas em quatro kits (Jurídico, Programação, Vendas e Social) ainda citam número de etapa. Mudar o texto criaria uma versão nova de cada registro.
- Em Demandas, ordenar e buscar por responsável usa o identificador, não o nome.
- `promotion37` fala com a homologação em uso e por isso não vale como prova aqui. Foi incluído por engano em uma rodada e parou por falta do arquivo de entrada, dentro da simulação, antes de abrir conexão. A homologação não foi tocada. A mudança ali foi só devolver os 100 registros mais novos do histórico.
- `roster17`, `selection12`, `tela37` e `tela79` dependem da pilha antiga ou de base própria, como registrado na [119](etapa-119.md) e na [126](etapa-126.md).
- `sessao124` e `listas128` medem tempo e falharam com a máquina dividida entre baterias. Sozinhas, passaram.
- `devkit68` e `tela36` já falhavam antes do ciclo e continuam falhando.
- `tela14` a `tela32`, `portal` e `portal12` são roteiros do primeiro ciclo, sem uso.

## Reversão

`git revert` do commit desta etapa. Não há mudança de dados.
