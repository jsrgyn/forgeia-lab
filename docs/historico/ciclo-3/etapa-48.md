# 48 — Bancos e aliases

Base 2be57a70bb425355563ee99aaf61d5ebe8a63395. Hash no índice. profiles32.py chama data48.py ao preparar o Compose. databases48.py, admin.py, Admin.jsx e Databases.jsx disponibilizam perfis com parâmetros restritos. Nenhuma alteração no esquema do ForgeIA.

## Uso e limites

1. Seguir a preparação da 43. Executar `sh lab32 build`, `FORGEIA_ENV=simulation sh lab32 up` e `FORGEIA_ENV=simulation sh lab32 portal`. A inicialização cria fontes fictícias por ambiente em .local/share/33, com diretório privado, arquivo SQLite montado somente leitura e serviço data48 na rede interna sem porta publicada. O PostgreSQL de amostra usa tmpfs e é recriado ao reiniciar. Não inserir dados de trabalho. Certificado de laboratório de 30 dias. Expiração bloqueia novas conexões. Não reduzir a verificação.
2. Em 127.0.0.1 porta 4232 acessar como Ana → Administração → Bancos de dados. Selecionar motor e conferir parâmetros fixos. Usar alias amostra, prazo de 1 a 3 segundos, marcar padrão se necessário e autorizar individualmente agentes ativos sob responsabilidade do perfil. Salvar. Exige Usar conexão e Autorizar ferramenta. Um padrão por setor, ambiente e organização. Nome repetido ou ambiguidade falha.
3. Testar conexão confere destino, login e TLS quando aplicáveis, versão, SELECT 1 e privilégios. Não exibe linhas. Ver metadados mostra tabela e colunas. Consultar amostra usa parâmetros inteiros, paginação por ID, máximo de 20 linhas e máscara. Custo limitado por consulta fixa em chave primária, uma conexão concorrente, tempo de instrução PostgreSQL de 1 s e limite de execução SQLite. O agente solicita alias e identificação autorizada via operação query, sem obter segredo. Revogar encerra a resolução. Não há ferramenta de escrita habilitada. Exigiria ferramenta separada, política explícita e aprovação.
4. Para reverter revogar perfis, interromper somente o serviço descartável do ambiente e voltar ao código e imagens da 47. Preservar volumes e diretórios privados.

## Matriz de compatibilidade

- [SQLite](https://www.sqlite.org/uri.html) 3.46.1, [domínio público](https://www.sqlite.org/copyright.html), mode=ro e query_only, sem rede. [PostgreSQL](https://www.postgresql.org/docs/17/libpq-ssl.html) 17.12 com [psycopg](https://www.psycopg.org/psycopg3/docs/basic/install.html) 3.3.10 LGPL-3.0, verify-full, [pg_stat_ssl](https://www.postgresql.org/docs/17/monitoring-stats.html), leitor restrito e verificação do ambiente. São os dois drivers executados.
- Somente contratos de configuração, com destino .invalid e consulta mínima construída sem execução. [MySQL Connector/J](https://dev.mysql.com/doc/connector-j/en/connector-j-versions.html) 8.0.33 para 5.7 legado isolado e 9.3.0 para MySQL 8, GPL-2.0 com exceção. Outras versões 5.x não habilitadas. [MariaDB Connector/J](https://github.com/mariadb-corporation/mariadb-connector-j) 3.5.3 LGPL-2.1, [Oracle Thin](https://pypi.org/project/oracledb/3.1.0/) 3.1.0 UPL ou Apache-2.0 para Oracle 12.1+, [Microsoft JDBC](https://github.com/microsoft/mssql-jdbc/releases/tag/v12.10.0) 12.10.0 MIT. Não distribuídos. Exigir aprovação da distribuição, licença, versão do servidor, TLS e permissões antes de instalar e homologar.

## Resultados

Com `. ./engine.sh` executar `docker exec -i forgeia33-simulation-api-1 python - < tests/databases48.py` e repetir com staging e production exclusivamente nos contêineres locais. A propriedade ssl_in_use não existia no driver. Corrigida para consultar a própria sessão. Os três perfis passaram em leitura real nos dois motores, validação do identificador do destino, escrita negada, limites, erro de hostname TLS, conta inexistente e contratos dos demais drivers. Referências distintas para dados nos dois perfis TLS. Simulação confirmou padrão, herança, recusa de outro setor, ambiguidade e revogação do perfil. `node tests/tela48.mjs` confirmou cadastro, teste, consulta mascarada e revogação em 390 px.

Regressão aprovada com metrics.mjs, rls.py, connectors39.py, tela34.mjs, tela32.mjs e profiles32.py em sete dimensões e três bancos separados do núcleo.
