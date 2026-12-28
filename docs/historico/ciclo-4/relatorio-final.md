# Relatório do ciclo 4 · agência fictícia

A simulação de Aurora está apta para ensaios com supervisão humana. A homologação tem serviços locais saudáveis e transferência assinada testada, mas o acesso de operador por convite precisa de validação separada. Produção permanece bloqueada. O resultado não autoriza contato externo, compra ou publicação.

## Resultado por frente

| Etapas | Resultado | Como conferir |
|---|---|---|
| 56–58 | Diagnóstico, aprovação de dependências e orquestração com revisão cruzada | [Catálogo](../manuais-anteriores/17-personas.md) e [planos](../manuais-anteriores/18-planos.md) |
| 59–61 | Loja HTTP fictícia, servidores MCP locais e gateway de respostas sintéticas | [APIs](../manuais-anteriores/19-apis.md), [MCP](../manuais-anteriores/20-central-mcp.md) e [gateway](../manuais-anteriores/21-gateway.md) |
| 62–67 | Texto por regras, arquivos locais, áudio tonal e ferramentas isoladas | [Inventário de operação](../manuais-anteriores/30-inventario.md) |
| 68–77 | Dez áreas com kits ativos no ensaio | [Decisões, tempos, custos e checklist](etapa-79.md) |
| 78 | ZIP com assinatura e ativação em homologação. Cliente de exemplo por REST, GraphQL e MCP | [Evidência da transferência](etapa-78.md) |
| 79–80 | Campanha coordenada, backup restaurado, manuais e revisão de regressões | [Reprodução em cópia limpa](etapa-80.md) |

Os agentes de ensaio usam Téo e Ada em Programação, Lia e Mila em Design, Rui e Nara em Marketing, Bia e Tereza em Social e Conteúdo, Caio em Vendas, Vera em Dados, Otávio em Finanças, Nina e Ivo em Operações, Dora no Jurídico e Helena na Direção. Os nomes podem coincidir com perfis humanos simulados. O agente não aprova o próprio trabalho. Consulte a [matriz de 42 habilidades](matriz-habilidades.md) e o [índice de 25 etapas](progresso.md) para condições de ativação e provas por funcionalidade.

## Verificação independente da documentação

A cópia versionada de 5cbcabb forneceu os testes. A raiz autorizada forneceu os scripts de isolamento e o ambiente já provisionado. Os tempos abaixo são de uma execução local, sem compromisso de desempenho.

| Teste | Segundos | Teste | Segundos |
|---|---:|---|---:|
| API 40 | 11 | Central MCP 60 | 35 |
| Webhooks 41 | 11 | Gateway 61 | 12 |
| Cliente MCP 43 | 5 | Revisão 62 | 7 |
| BI 52 | 3 | Imagens 63 | 5 |
| Central de APIs 59 | 22 | Vídeo 64 | 38 |
| Documentos 66 | 36 | Ferramentas 67 | 27 |

Os 12 testes passaram. A campanha adicional parou na leitura do histórico de Social após Marketing, Programação e Design. O banco cancelou a consulta ao atingir três segundos. A correção 50ed099 mantém a primeira posição de cada identificador, seleciona o conteúdo mais recente e preserva as 30 ações mais recentes. Nenhum registro foi apagado e o limite não mudou. A comparação com os eventos brutos em Aurora retornou 68 vídeos, 43 itens de Social e 12 áudios, sem registros desses módulos em Boreal naquele ensaio. A tentativa interrompida c568bb72af não equivale a uma entrega.

## Operação e limites

Siga o [início rápido](../manuais-anteriores/README-raiz.md), a [instalação](../manuais-anteriores/01-instalacao-simulacao.md) e a [recuperação](../manuais-anteriores/14-portabilidade-recuperacao.md). Para a primeira sessão confira os serviços, atribuições e configurações no [inventário](../manuais-anteriores/30-inventario.md). A pilha de simulação tinha oito serviços saudáveis e a de homologação cinco. Os três contratos de perfil foram testados em memória com nomes e destinos fictícios. Cada um recusou portas e destinos dos demais. Essa verificação não iniciou o terceiro ambiente nem testou login real.

Antes de piloto, revisar acessibilidade com usuários, confirmar retenção de memórias nas cópias e revisar permissões por setor. Os dados usados são sintéticos. O motor de documentos e o FFmpeg processam arquivos localmente. Confira as licenças nas etapas [63](etapa-63.md), [64](etapa-64.md), [66](etapa-66.md), [67](etapa-67.md) e [69](etapa-69.md). Não há validação comercial de Canva, Nano Banana, redes sociais, anúncios ou provedores de IA. Não há provedor de identidade de produção aprovado.

A segunda tentativa 89213d79cd também atingiu o limite na leitura de Social. O commit f9f0a04 acrescenta uma tentativa de leitura sob ponto de salvamento da transação apenas quando o PostgreSQL informa expiração de consulta. Um teste com tempo local de 2 ms provocou a falha e conferiu que o resultado recuperado e a organização permaneceram iguais. O limite normal de três segundos foi preservado. Os planos interrompidos permanecem no histórico, sem aprovação final.

A conferência documental numa cópia do índice do Git percorreu 60 arquivos Markdown, 621 referências relativas a arquivos e 24 exemplos JSON. Verificou os 30 guias, as etapas 56–80, a numeração da matriz de habilidades e a presença das novas entradas de Administração no inventário 30. O teste de links verifica o arquivo de destino, sem avaliar âncoras internas ou sites externos. O portal respondeu com OpenAPI 3.1.0 e AsyncAPI 3.0.0. A prova de MCP usou o cliente do laboratório, sem registrar tokens.

Na campanha a231b3f9f3 o kit Social passou. O fluxo de Operações recebeu 422 ao gerar a planilha. O serviço de documentos mantinha 83 processos zumbis e limite de 96. A correção 07f791c usa o processo de inicialização do contêiner para recolher os filhos encerrados. A rede continua isolada e o limite de processos é o mesmo. O ensaio `sh tests/processos66.sh` conferiu seis XLSX consecutivos, valores recalculados e nenhum processo zumbi.

## Fechamento local

A cópia limpa de 07f791c concluiu a campanha 54e1858d94. Os planos 78a68989-161a-4c4d-9c91-452902736c59 e c1fd6e7a-fd9c-4bd6-9456-24eb1036b2b3 chegaram a Entregue com seis tarefas cada, verificadas pelo navegador a 390 e 1280 px. Passaram novamente a bateria de documentos, seis planilhas sem processos zumbis, o cliente separado de REST e MCP, as negativas de escopo e de organização e a comparação do histórico de 317 eventos com 139 itens. As etapas 56–80 somam 25 validações locais ou históricas registradas. A autorização do usuário substituiu envio e CI remota por commits e testes locais. Nenhum acesso remoto foi feito nesta revisão.
