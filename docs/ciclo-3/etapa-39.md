# 39 · Central de integrações e kit local

Base 2c56508d79d6b107b369fd27fe99a42c99b56dd1 reconfirmada após desligamento. Os 25 hashes do roteiro coincidiram. A VM exclusiva apresentou ha.sock recusado. Após conferir o processo limactl do laboratório com descritores revogados e disco sem uso visível, parada normal sem efeito, INT e TERM e saída do processo, sh start-vm recuperou a instância. Sem recriação de discos. O primeiro docker exec antecedeu a prontidão da API. Repetido com serviço saudável.

## Instalação e uso

1. Com motor e contexto exclusivos, executar sh lab32 build e, em cada terminal com FORGEIA_ENV definido como na 33, sh lab32 up e sh lab32 portal. Na simulação escolher Ana em Aurora → Administração → Central de integrações.
2. Expandir Manifesto JSON Schema. Escolher Modelo OpenAPI. Preencher alias projetos-local, conta equipe-local, setor Requisitos e cota 30. Conferir JSON e Instalar desativada. Nenhum segredo é aceito no formulário. O destino é definido pelo servidor.
3. Em listProjects escolher Testar conexão, conferir resultado e Publicar leitura. Consultar por alias deve retornar Aurora. addProject permanece bloqueada. O teste consome cota. O indicador de saúde é a última verificação local, sem monitoramento externo. Conferir histórico em Auditoria.
4. Rotacionar e suspender invalida a habilitação e exige novo teste. Revogar remove a referência ativa. Para voltar o software usar as imagens da 38, preservando o histórico de configuração.

## Kit e limites por operação

- apps/api/connectors.py contém Manifest, examples, operations e local. A instância vincula definição, alias, conta lógica, referência interna derivada do cofre, setor e operações individuais. Os dois perfis habilitados aceitam apenas identificadores internos local:simulation e local:staging. Sem URLs fornecidas pelo usuário, resolução DNS externa, redirecionamento ou scripts. O perfil production recusa o módulo. Plugins executáveis não são carregados. Apenas descrições declarativas. apps/api/portable.py inclui descrições e aliases inativos sem referências privadas.
- [OpenAPI 3.1.1](https://spec.openapis.org/oas/v3.1.1.html) aceita o subconjunto de paths do exemplo, GET /projects com operationId e respostas declaradas. POST não é publicável. HTTP real em loopback com chave fictícia. [GraphQL](https://graphql.org/learn/queries/) aceita consulta nomeada de projects com title, enviada ao receptor local com [OAuth 2.0 client credentials](https://www.rfc-editor.org/rfc/rfc6749) simulado. [AsyncAPI 3.0](https://www.asyncapi.com/docs/reference/specification/v3.0.0) resolve referência local de canal e receive em memória, com credencial de serviço sintética. Sem broker. Nenhum provedor externo verificado.
- Para ampliar, adicionar exemplo e validação explícita no protocolo, operação e contrato de resposta, manter isolamento do transporte e testar o caminho de recusa. Uma atualização precisa elevar a versão sem alterar a principal, protocolo, nome, autenticação ou operações existentes. A instalação volta desativada. Não existe instalação arbitrária de código.

## Evidências

Na raiz executar `(. ./engine.sh && docker exec -i forgeia33-simulation-api-1 python - < tests/connectors39.py && node tests/tela39.mjs)`. Passaram três protocolos em transação revertida, rejeição de manifesto inválido, destino alheio, alteração incompatível, escrita, leitura antes da publicação, outro setor, cota, rotação e revogação. Chromium 390 px confirmou instalação, leitura e revogação do alias teste-mxy004rc. Cada repetição cria um novo alias revogado.

Regressão após retomada com node tests/tela36.mjs, node tests/tela34.mjs, node tests/tela32.mjs no ambiente de env.sh, tests/rls.py dentro da API e `python3 -B tests/portable36.py .local/ciclo/fluxo-1797901292049.zip .local/ciclo/fabrica-1797901292956.zip`. Sete dimensões, 14 capturas, três perfis, RLS e conflito obrigatório passaram. Assinaturas verificadas para 33 e 60 objetos.
