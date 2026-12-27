# Decisões de arquitetura (ADRs)

Decisões que valem para o produto. As anteriores estão em [decisões do laboratório](../decisoes.md) e em [Arquitetura](arquitetura.md#decisões). Para registrar as do seu projeto, use **Engenharia e tecnologias → Propor decisão**.

| Nº | Decisão | Motivo | Consequência | Como voltar |
|---|---|---|---|---|
| 1 | Guardar tudo como eventos em `admin_log` | Auditoria e volta sem apagar | O diário só cresce; a leitura monta o estado atual | Projetar para tabelas próprias |
| 2 | Uma gravação por vez em cada organização | Ordem única e conflito visível | Duas pessoas juntas podem receber 409 | Dividir a trava por módulo |
| 3 | Texto que precisa ser apagado fica em `conteudo107`, fora do diário | Atender pedido de eliminação | O diário guarda só o hash | Tabela pode permanecer |
| 4 | API sem acesso ao motor de contêineres | Uma falha no portal não vira controle do servidor | O operador roda comandos | Não recomendado |
| 5 | Uma porta única de saída (`sec97.egress`) | Nenhum conector decide sozinho | Todo adaptador novo precisa passar por ela | — |
| 6 | Fornecedor conferido a cada chamada | Revogação vale na hora | Uma leitura a mais por chamada | — |
| 7 | Motor local extrativo para provar os controles | Resultado repetível, sem custo e sem baixar pesos | Não mede a qualidade de um modelo real | Trocar o motor em `motor103.py` |
| 8 | Aprovação presa ao hash de prompt, modelo, busca e suíte | Mudança pequena também muda o resultado | Mais avaliações | — |
| 9 | PostgreSQL também para o grafo | Volume pequeno, uma base a menos para manter | Mapa com 300 nós, 500 por arquivo | Exportar para banco de grafos |
| 10 | Pipeline em YAML próprio, lido em contêiner isolado | Conferir regras que o arquivo não pode pular | Não é o formato do GitHub ou GitLab | Conector por contrato |
| 11 | Tela descrita pelo servidor | Uma tela nova sem código no navegador | Aparência uniforme; casos especiais viram componente | — |
| 12 | Parada e retomada por pessoas diferentes | Evitar religar por pressa | Precisa de duas pessoas de plantão | — |
| 13 | Integração na `main` por avanço direto | Pedido do responsável; `master` não existe | Os commits por etapa ficam preservados | Reverter commits, sem reescrever histórico |
| 14 | Identidade local: usuário da instância com chave imutável, senha guardada só como resumo e sessão no banco | Homologação e produção precisam de entrada própria, e o histórico grava a chave em eventos que não mudam | A instância responde pela guarda das senhas; segundo fator e login corporativo ficam pendentes. Descartado: esperar um provedor externo, porque ninguém entraria até lá | Ligar um provedor OIDC ao mesmo cadastro, pela chave do usuário |
| 15 | Fábrica criada pela interface, com chave técnica gerada e nome livre | Rotas, políticas de RLS e eventos usam a chave; o nome precisa poder mudar | Toda tela troca chave por nome ao exibir. Descartado: usar o nome como chave, porque acento, espaço e troca de nome quebrariam rotas e eventos | A chave permanece; basta não oferecer a criação na tela |
| 16 | Rotas do portal no navegador, com o servidor devolvendo a mesma página para caminhos conhecidos | Voltar, atualizar e compartilhar um endereço | O proxy mantém uma lista de caminhos aceitos. Descartado: biblioteca de rotas, por exigir pacote novo para pouco ganho | Abrir sempre `/` e manter o menu em memória |
| 17 | Um padrão único de cadastro: lista paginada, detalhe, formulário por campos e situação ativa ou inativa | Hoje cada módulo tem tela própria, em ordem de criação | Telas especiais viram exceção declarada. Descartado: um gerador externo de telas administrativas, que não conhece RLS, versão nem separação entre autoria e aprovação | As telas antigas continuam no servidor até a troca de cada uma |
| 18 | Conteúdo dos arquivos produzidos em `file_blobs`, no PostgreSQL, uma vez por hash e organização | A cópia, a restauração e o alcance por RLS já cobrem a base. Medido no laboratório: gravar 10 MB em 0,04 s, ler em 0,10 s e listar entre 5.000 arquivos em 0,03 s | O banco cresce: 10 MB por arquivo e 300 MB por fábrica, com o uso na tela. Descartado: pasta no disco, que ficaria fora do RLS e exigiria outra cópia; e serviço de objetos, que seria mais um componente para operar | Mover o conteúdo pelo hash; o registro em `files` não muda |
| 19 | Um registro de fatos por agente, `agent_facts`, com ordem própria. O banco capta as mudanças da fila na mesma transação; o executor e o orquestrador dizem as fases de dentro | Monitor, alertas e fábrica ao vivo leem a mesma fonte, e a situação sempre aponta para o fato que a originou. Medido: 10.000 execuções resumidas em menos de 1 s | A tabela cresce sete a nove linhas por execução e a consulta alcança 90 dias. Descartado: montar a história a cada leitura a partir de `jobs`, `admin_log` e `demand_events`, que não guardam as fases e ficam lentas com volume | Parar de gravar os gatilhos; `jobs` e o diário continuam completos |
