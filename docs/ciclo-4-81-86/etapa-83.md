# 83 · Personalidades, especializações e DBA

Estado: em execução. 83a (97f4d30) e 83b validados localmente em 2026-12-24 (-03:00). Conector Google Drive e Workspace pendente no incremento 83c. Sem push (decisão de 24/12 em docs/decisoes.md).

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

## 83b · Biblioteca de arquivos

- Dependências: Tesseract 5.5.0 com dados por, eng e osd (Apache-2.0), Leptonica 1.84.1 (BSD-2), poppler-utils 25.03 (GPL), PyYAML 6.0.2 (MIT), da distribuição Debian 13. Hashes SHA256 tirados dos índices assinados do apt e acrescentados a `apps/api/office66.lock`; `sh prepare66` baixa e confere cada pacote. Só na imagem office66 (sem rede, somente leitura, 96 processos, 512 MB). O Impress foi recusado porque arrastaria a atualização do LibreOffice validado para 26.8; PPT legado fica indisponível na matriz.
- `apps/api/office66.py`: inspeção de TXT, MD, CSV, TSV, JSON e YAML (codificação, delimitador, cabeçalho, tipos, zeros à esquerda, mapeamento de colunas, exportação com prefixo em células iniciadas por = + - @ e tabulações); OCR com texto nativo primeiro, pdftoppm a 200 dpi só nas páginas sem texto, Tesseract por+eng com confiança média por página, rotação, seleção de páginas, até 12 páginas; XML com lxml sem entidades, sem rede e sem DTD, erros com linha e coluna, validação XSD, importações só de catálogo enviado, inspeção WSDL de operações, mensagens, tipos, bindings e endereços sem chamada; OpenAPI 3.0/3.1 por safe_load com endpoints, parâmetros, corpo, respostas e esquemas; DOC e XLS para DOCX e XLSX pelo LibreOffice isolado com macros desativadas e sem atualização de vínculos.
- `apps/api/library83.py`, Administração → Biblioteca de arquivos: matriz real de capacidades; cada resultado é cópia com relatório e hash do original; OCR entra como rascunho e só outra pessoa com "Aprovar entrega" aprova; ferramentas só para operações OpenAPI selecionadas, criadas em rascunho em Personas e kits, consulta como leitura e mutação como efeito externo, destino restrito a domínios .invalid, .test ou .local e credencial apenas por referência; landing page HTML/CSS autocontida com CSP sem recursos externos, sem script, formulário e rastreamento desligados, contraste mínimo 4,5:1, versões e ZIP.
- Tela `apps/web/FileLibrary.jsx` com prévia da landing em iframe sem permissões (sandbox vazio) em 390, 800 e 1280 px e revisão do OCR lado a lado.

```sh
sh prepare66
sh lab32 build && FORGEIA_ENV=simulation sh lab32 up
(echo "DOC='$(base64 < fixtures/library83/legado.doc | tr -d '\n')'"; cat tests/library83.py) | docker exec -i forgeia33-simulation-api-1 python -Bu -
node tests/tela83b.mjs
sh tests/processos66.sh
```

Observado: CSV cp1252 com ";" detectado, zeros preservados, uma fórmula neutralizada; YAML com tag Python recusado; 200 001 bytes recusado. PDF misto: página 1 texto nativo sem OCR; página 2 digitalizada lida por OCR com confiança 93,3; imagem girada 90° lida após correção; Ana sem permissão e Davi sobre o próprio OCR recusados, Davi aprova o de Ana. XML malformado com linha 1; entidade externa não resolvida; XSD recusa quantidade 0 e aceita 3; include externo recusado; WSDL com ConsultarPrazo e binding rpc. OpenAPI válida com duas operações; 2.0 inválida; domínio real e credencial literal recusados; GET leitura e POST efeito externo em rascunho. DOC fictício (fixtures/library83/legado.doc, 9 KB) convertido em DOCX com o texto e o hash do original inalterado; arquivo não OLE recusado. Landing sem script nem URL externa, contraste 16,56:1, contraste insuficiente e link recusados, versão 2, ZIP com index.html e LEIA-ME. Teo (Boreal) não aprova OCR de Aurora. Tela: CSV protegido, prévia isolada sem requisição externa, ZIP baixado, sem rolagem horizontal em 390×850, 850×390, 800 e 1280. Regressão 12/12, documents66, extract81, rag81, profiles83 e processos66 sem zumbis.

Limites 83b: PDF pesquisável e correção automática de inclinação não implementados (rotação manual sim). Confiança é a média do Tesseract, não garantia. Ativos do Drive na landing dependem do 83c.
