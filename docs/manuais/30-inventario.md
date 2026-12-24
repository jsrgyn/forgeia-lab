# 30 · Inventário do ciclo 4

1. Entre em Aurora pelo perfil humano indicado no guia. Abra Administração e escolha a entrada da tabela. Se um módulo estiver desativado, confira o ambiente e a atribuição antes de tentar alterar uma permissão.
2. Para kits, confirme na ordem o estado da área, a avaliação da skill, a ferramenta ativa, o kit concedido e a persona atribuída ao agente. A [matriz de habilidades](../ciclo-4/matriz-habilidades.md) relaciona cada habilidade à ferramenta, evidência e condição de ativação.
3. Depois da operação, confira Auditoria e os identificadores da entrega no módulo. Uma negativa deve ser investigada pelo responsável. Suporte não altera a configuração.

| Procedimento | Menu em Administração | Evidência e teste |
|---|---|---|
| [17 · Personas, habilidades e kits](17-personas.md) | Personas e kits · Interoperabilidade | [57](../ciclo-4/etapa-57.md), [78](../ciclo-4/etapa-78.md) |
| [18 · Planos e revisão cruzada](18-planos.md) | Orquestração | [58](../ciclo-4/etapa-58.md), [79](../ciclo-4/etapa-79.md) |
| [19 · Conexões e ferramentas de API](19-apis.md) | Central de APIs | [59](../ciclo-4/etapa-59.md), [78](../ciclo-4/etapa-78.md) |
| [20 · Servidor local e MCP Builder](20-central-mcp.md) | Central MCP | [60](../ciclo-4/etapa-60.md), [78](../ciclo-4/etapa-78.md) |
| [21 · Provedores, cotas e orçamento](21-gateway.md) | Gateway de IA | [61](../ciclo-4/etapa-61.md) |
| [22 · Revisão e guia de estilo](22-texto.md) | Revisão de texto | [62](../ciclo-4/etapa-62.md) |
| [23 · Imagem, marca e exportação](23-imagens.md) | Estúdio de imagem | [63](../ciclo-4/etapa-63.md) |
| [24 · Vídeo, som e legendas](24-midia.md) | Vídeo local · Áudio local | [64](../ciclo-4/etapa-64.md), [65](../ciclo-4/etapa-65.md) |
| [25 · Modelos de documentos e arquivos](25-documentos.md) | Documentos locais | [66](../ciclo-4/etapa-66.md) |
| [26 · Análise e execução técnica isolada](26-tecnicas.md) | Ferramentas técnicas | [67](../ciclo-4/etapa-67.md) |
| [27 · Programação e Design](27-programacao-design.md) | Kit de Programação · Kit de Design | [68](../ciclo-4/etapa-68.md), [69](../ciclo-4/etapa-69.md) |
| [28 · Marketing, Social e Vendas](28-campanha.md) | Kit de Marketing · Kit de Social & Conteúdo · Kit de Vendas | [70](../ciclo-4/etapa-70.md), [71](../ciclo-4/etapa-71.md), [72](../ciclo-4/etapa-72.md) |
| [29 · Dados, Finanças, Operações, Jurídico e Direção](29-gestao.md) | Kit de Dados · Kit de Finanças · Kit de Operações · Kit Jurídico · Kit de Direção | [73](../ciclo-4/etapa-73.md), [74](../ciclo-4/etapa-74.md), [75](../ciclo-4/etapa-75.md), [76](../ciclo-4/etapa-76.md), [77](../ciclo-4/etapa-77.md) |

## Serviços, sinalizadores e operação

| Caminho ou comando | Uso | Guia |
|---|---|---|
| POST /api/admin/{projeto} | Módulos internos com sessão, organização e versão esperada. A ativação de Personas e kits e de Orquestração é por ambiente | [17](17-personas.md), [18](18-planos.md) |
| POST /api/v1/{projeto}/kit-run e /graphql sob o mesmo projeto | Execução ética com Rui e escopo kit-run | [11](11-api-rest-graphql.md), [19](19-apis.md) |
| GET /api/v1/openapi.json e /api/v1/asyncapi.json | Operações e evento lab.forgeia.kit.v1 | [13](13-webhooks-n8n.md) |
| /mcp/ | Cliente com audiência própria e descoberta controlada | [12](12-mcp.md), [20](20-central-mcp.md) |
| sh lab32 health, sh lab32 portal | Saúde e acesso. Informar FORGEIA_ENV. Não ligar DEBUG | [Início rápido](../../README.md) |
| sh tests/regression79.sh e sh tests/campaign79.sh | Operação em série em simulação, com banco de exemplos já preparado | [Ensaio e variáveis](../ciclo-4/etapa-79.md) |
| sh recovery38 backup e restore | Inventário, cópia e conferência isolada | [14](14-portabilidade-recuperacao.md) |

Os serviços mcp60, office66 e tools67 dão suporte aos guias 20, 25 e 26. Não exponha os sockets nem altere a rede. Os controles de publicação de terceiros não estão habilitados. O [inventário anterior](16-inventario-recursos.md) cobre os demais caminhos.
