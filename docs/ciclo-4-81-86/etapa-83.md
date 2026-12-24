# 83 · Personalidades, especializações e DBA

Estado: em execução. Incremento 83a validado localmente em 2026-12-24 (-03:00) sobre 888960a. Complemento (biblioteca de arquivos, OCR, XML/XSD/WSDL, OpenAPI, landing pages e conector Google) pendente nos incrementos 83b e 83c. Sem push (decisão de 24/12 em docs/decisoes.md).

## 83a · Núcleo

- `apps/api/profiles83.py`, área Administração → Personalidades e especializações. Eventos acrescentados em admin_log por ambiente e projeto, sem migração.
- Perfil (Personalidade ou Especialização) com nome, ID, alias, descrição, objetivo, área, função, responsabilidades, comunicação, metodologia, autonomia por nível, conhecimentos obrigatórios, competências técnicas e comportamentais, prioridades, limites, instruções Markdown, skills, ferramentas recomendadas, RAG, documentos, critérios de qualidade e de avaliação, versão, responsável e estado (Rascunho, Ativo, Inativo, Arquivado). Criar, editar (nova versão com controle otimista), clonar, exportar, importar como rascunho, herdar, combinar, ativar, inativar e arquivar. Ciclos e conflitos de herança (autonomia, limites) bloqueiam. Nomes e aliases únicos. Texto com padrão de segredo é recusado.
- Nove níveis parametrizados (complexidade, supervisão, revisão, autonomia, aprovação humana, avaliação mínima) e criação de novos. 22 profissões sugeridas e livres no cadastro. 15 comportamentos combináveis. 60 competências em nove categorias.
- Catálogo extensível de 16 fabricantes com as versões pedidas. Só PostgreSQL 17 (psycopg em data48) e SQLite 3.46 são executados; os demais são catálogo de conhecimento. Ciclo de vida apontado para a fonte oficial, sem data afirmada nesta etapa.
- Modelo "DBA Multiplataforma" com a instrução Markdown exigida, seis especializações herdadas, uma personalidade principal e 16 coleções DBA configuradas sem fontes (nenhuma fonte inventada).
- Sete agentes DBA na simulação (Ricardo, André, Fernanda, Rafael, Camila, Bruno, Helena), função DBA acrescentada ao roster, criados pelo fluxo normal de cadastro, validação e ativação. Semeadura idempotente.
- Avaliações com gabarito em bases descartáveis e provedor simulado determinístico (sem modelo): MySQL 5.7 executado em SQLite em memória mais verificação estática de CTE e função de janela; modelagem Oracle aplicada em SQLite com chaves estrangeiras; migração T-SQL → PostgreSQL executada no PostgreSQL 17 em savepoint desfeito. Registra modelo, revisão, versão do perfil, fontes, skills, ferramentas, intervenção, bytes e latência.
- Matriz agente × competência com declarado e avaliado separados, amostras, sucesso e retrabalho. Roteamento: filtra permissão (agente ativo, atribuição, autorização no alias da central de bancos) e só então classifica por nota medida, competência declarada, fila e custo. Escolha manual só entre autorizados. Critérios exibidos e registrados.
- Ficha profissional no cadastro e no escritório virtual. O perfil nunca concede acesso: o efetivo de Personas e kits não muda.

## Verificação 83a

```sh
. ./engine.sh
sh lab32 build && FORGEIA_ENV=simulation sh lab32 up
docker exec -i forgeia33-simulation-api-1 python -Bu - < tests/profiles83.py
node tests/tela83.mjs
sh tests/regression79.sh
```

Observado: semeadura repetida cria 0. Herança, conflito, ciclo, versão, segredo e clone recusados ou aceitos como esperado. Exportação sem segredo e importação em rascunho com nome e alias novos. MySQL 5.7: André 100; Ricardo 33 e Bruno 33 (declaram 5.7, mas usam CTE e função de janela). Oracle 100. SQL Server → PostgreSQL 100. Sem alias, André é escolhido. Com alias autorizado só para Bruno e Ricardo, André (nota 100) é excluído e Bruno escolhido; escolha manual de André recusada. Boreal não vê perfis de Aurora. Carla não cria perfil. Tela sem rolagem horizontal em 390×850, 850×390, 800 e 1280; ficha no escritório. Regressão 12/12, rag81, rag82, tela82.

Correção durante a validação: o campo de tipo do perfil colidia com o tipo do evento. Eventos da primeira tentativa são lidos como Especialização e a semeadura grava uma versão corrigida, sem apagar histórico.

## Limites

As respostas dos agentes vêm de provedor simulado determinístico; a nota mede esse provedor, não um modelo real. MySQL 5.7, Oracle e SQL Server não existem no laboratório: partes específicas são validação estática declarada em cada verificação. Escalas de ciclo de vida a conferir na fonte oficial. A edição Markdown do perfil usa área de texto até o editor da 84.
