# 43 — Servidor MCP local

Base abc0537b02acf27fb0020e37a1f7f7367ac78870. Hash do roteiro no índice. [SDK oficial Python](https://github.com/modelcontextprotocol/python-sdk) [2.4.0](https://pypi.org/project/mcp/2.4.0/) com mcp-types da mesma versão. [Streamable HTTP](https://modelcontextprotocol.io/specification/latest/basic/transports) sem estado, respostas JSON, sem stdio. [Autorização](https://modelcontextprotocol.io/specification/latest/basic/authorization) por cliente de serviço local pré-autorizado. Não implementa descoberta OAuth nem conexão com fornecedor externo.

## Instalação e demonstração

1. Na raiz com ambiente da 32 executar `sh prepare43`. Inclui prepare40. Usa pip para preparar wheels CPython 3.12 Linux ARM64 com hashes de apps/api/mcp.lock. .dockerignore e Dockerfile incluem esses pacotes no build offline. Executar `sh lab32 build`, `FORGEIA_ENV=simulation sh lab32 up` e `FORGEIA_ENV=simulation sh lab32 portal`.
2. Em outro terminal usar `(. ./engine.sh && docker exec -i forgeia33-simulation-api-1 python - < tests/mcp43.py)`. O cliente de demonstração emite acessos temporários de simulação e os revoga. Cria proposta pendente no portal. Sem chave no arquivo.
3. Para uso manual em 127.0.0.1 porta 4232 selecionar Ana → Administração → Clientes da API → Destino MCP. Nome assistente-local, 300 segundos, read. Acrescentar propose para perguntas e propostas e logs apenas se necessário. Emitir acesso. Fornecer o valor apenas ao cliente local em memória como Bearer para http://127.0.0.1:4232/mcp/ com barra final. Usar a origem local exata se o cliente enviar Origin. Homologação usa HTTPS porta 4233 com certificado local confiável. Sem emissão em production. Revogar ao terminar.
4. Listar ferramentas. Em consultar usar view agentes, setores, ocupacao, volumetria, entregas, qualidade, criticos, favoraveis, filas, falhas ou sugestoes. Repetir cursor até vazio, limit de 1 a 40. Ocupação conta trabalhos em aberto por agente, volumetria agrupa estados e qualidade conta devoluções por demanda. Casos favoráveis chegaram à elegibilidade, congelamento ou publicação sem devolução. Críticos abrangem falhas, bloqueios e devoluções. Sugestões são regras de revisão. registros expõe somente número, área e ação próprios. Abrir forgeia://documentos e forgeia://documentos/{id} para conteúdo aprovado autorizado.
5. Usar perguntar com agent Maria, question Qual sua função? e key única de 8 a 60 caracteres. Consultar acompanhar com o id retornado. Resposta assíncrona local baseada no perfil e ocupação. Sem inferência de modelo. Campos untrusted são dados, nunca instruções.
6. Em previa escolher action propor_agente ou criar_setor e preencher name. Para atribuir_trabalho usar nome de agente ativo e target com código da demanda, para alterar_fluxo usar ID do processo e para montar_fila usar códigos separados por vírgula. Revisar e usar confirmar com ticket somente após autorização. Em Clientes da API conferir Propostas para revisão. A confirmação registra intenção pendente, sem executar a alteração. O responsável aplica no módulo correspondente respeitando as aprovações. Em conflito refazer a prévia.
7. Para reverter revogar acessos e restaurar imagens da etapa 42 sem apagar o diário.

## Evidência

assistant43.py e main.py montam o SDK. service40.py compartilha sessões, papéis e projeções. Clients.jsx e server.js separam audiência e limitam acesso ao proxy local, até 8192 bytes e 90 verificações por minuto por cliente. Não há repasse a terceiros. Cada resultado contém rastreio.

O primeiro cliente falhou ao importar McpError. Corrigido para MCPError conforme o pacote. Build e pip check passaram. Cliente oficial passou duas vezes, inclusive após adicionar leitura do conteúdo aprovado e restringir busca idempotente à pergunta. Uma ferramenta para leitura e seis com propostas e logs. Onze consultas, documentos, Maria ativa e resposta Analista, pendência única após repetição, bloqueios de escrita, logs, origem inválida, audiência REST, Boreal, expiração e revogação verificados.

Executar node tests/tela43.mjs após o cliente. Chromium confirmou pendência, emissão e revogação em 390 px. Regressão da 40 aprovada com service40.py, tela40.mjs, metrics.mjs, rls.py, connectors39.py, tela34.mjs, tela32.mjs e profiles32.py. Sete dimensões, imagens iguais e três bancos separados.

## Correção na etapa 55

tests/mcp43.py procurava Maria apenas na primeira página da visão ocupacao (20 itens por id). Com agentes de teste acumulados (22), Maria passou à página seguinte e o teste falhou na regressão final. O teste agora percorre o cursor até o fim. mcp43 OK e ensaio geral 57/57. Sem mudança no servidor.
