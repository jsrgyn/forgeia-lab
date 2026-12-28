# Documentos

Escreva, revise e publique documentos. Leia também arquivos recebidos, como planilhas, PDF e contratos de API.

Menu: **Conhecimento → Documentos**. Situação: real nos três ambientes. PDF, imagem e a aba Arquivos dependem do serviço de documentos.

## Quem pode

Gravar exige o perfil Administrador ou Curador de conhecimento. A função define o papel na aba Editorial.

| Função | Aba Editorial |
|---|---|
| Autoria, Produto | escreve e envia para revisão |
| Engenharia, QA | revisa e publica |
| Operações | não abre a aba |

Na aba Arquivos, toda leitura exige um desses dois perfis. A função não importa.

## Aba Editorial

### Escrever e publicar

1. Abra **Conhecimento → Documentos → Editorial** e escolha **Novo documento**.
2. Preencha **Identificador**, com letras minúsculas, números e hífen.
3. Preencha o título, a pasta e o tipo.
4. Escreva o texto. Se quiser, use **Inserir modelo**.
5. Escolha a **Base de conhecimento**, se os agentes devem consultar o documento. Só aparecem bases sob sua responsabilidade.
6. Escolha **Enviar para revisão**.
7. Outra pessoa, com função Engenharia ou QA, escolhe **Aprovar e publicar**.

Publicar atualiza o índice de todas as bases que já usam o documento.

| Campo | Regra |
|---|---|
| **Etiquetas** | até 8 |
| **Classificação** | Restrito e Confidencial só entram em base restrita |
| **Obrigatório em toda tarefa** | coloca o documento à frente na atividade do agente |

### Tirar de uso

- **Arquivar** guarda o documento fora das listas de uso.
- **Revogar** retira a versão publicada.
- **Bloqueio crítico** revoga e impede que qualquer pessoa abra a versão. Use quando o conteúdo é perigoso.

### Baixar

O documento publicado sai em Markdown, HTML, PDF e ZIP. Uma pasta sai em ZIP com até 8 documentos. O PDF traz texto simples, com até 80 parágrafos. Se o documento for maior, a última linha do PDF avisa o corte. Para o texto inteiro, use Markdown ou HTML.

## O editor de texto

O mesmo editor aparece em instruções de agentes, habilidades, prompts, memória e comentários. O último modo usado fica guardado no navegador.

| Modo | Uso |
|---|---|
| **Visual** | escreva como em um editor comum |
| **Markdown** | veja e mude as marcas do texto |
| **Prévia** | leia o resultado |

No modo visual, digite `/` para inserir um bloco. A barra traz títulos, listas, tarefa, citação, código, link, imagem, tabela, linha e diagrama.

| Tarefa | Como |
|---|---|
| Começar de um modelo | **Usar um modelo…** |
| Trazer um texto pronto | **Abrir arquivo .md**, até 200 KB |
| Trocar palavras | **Buscar e substituir**, no modo Markdown |
| Sair de uma tabela | **Continuar abaixo da tabela** ou Ctrl+Enter |
| Sair do campo pelo teclado | Tab. No modo Markdown, Esc e depois Tab |
| Recuperar um rascunho | **Recuperar rascunho** |

| Atalho | Ação |
|---|---|
| Ctrl+B, Ctrl+I, Ctrl+E, Ctrl+K | negrito, itálico, código, link |
| Ctrl+Alt+1, 2 ou 3 | título |
| Ctrl+Alt+8, Ctrl+Alt+7 | lista, lista numerada |
| Ctrl+Z, Ctrl+Shift+Z | desfazer, refazer |

No Mac, use Command no lugar de Ctrl. Texto colado mantém a estrutura. Estilos, scripts e imagens externas são retirados. O diagrama aceita fluxogramas Mermaid que começam com `flowchart` ou `graph`.

## Aba Arquivos

Lê uma cópia do arquivo. O original não muda. Cada arquivo pode ter até 200 KB.

1. Abra **Conhecimento → Documentos → Arquivos**.
2. Escolha o grupo do arquivo.
3. Envie o arquivo e escolha **Processar cópia**.
4. Confira o resultado.

| Grupo | O que faz |
|---|---|
| **Texto e dados** | lê CSV, TSV, JSON, YAML, TXT e MD. Gera um CSV sem fórmulas ativas |
| **PDF e imagens** | reconhece o texto (OCR) em português ou inglês. Gera PDF pesquisável |
| **XML e WSDL** | lê a estrutura e valida com XSD, se houver |
| **OpenAPI** | cria ferramentas em rascunho. Só aceita endereços de teste |
| **Arquivos antigos** | lê DOC e XLS. PPT não é lido |
| **Página de divulgação** | cria uma página e exporta em ZIP. Não publica |

### Conferir o texto lido de um PDF ou imagem

Quem processou não aprova a leitura.

1. Outra pessoa, com a ação Aprovar entrega, abre a aba Arquivos.
2. Em **Cópias e relatórios recentes**, escolhe **Conferir leitura**.
3. Compara com o original e corrige o campo **Texto para revisão humana**.
4. Escolhe **Aprovar como outra pessoa**.

Para que os agentes consultem o texto, copie-o para um documento da aba Editorial e envie para revisão.

## Resultado

O documento fica com a situação **Publicado**. Na base, a indexação fica em **No índice**.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| Somente a autoria do projeto cria rascunhos editoriais | sua função não é Autoria nem Produto | peça a função em [Usuários](../cadastros/usuarios.md) |
| Outra pessoa salvou uma versão mais nova | duas pessoas editaram | compare e escolha qual texto fica |
| Recurso externo recusado: imagens só de anexos | imagem com endereço da internet | anexe a imagem ao documento |
| Anexo ausente | o texto cita um arquivo que não está no documento | anexe ou apague a citação |
| Base RAG fora da sua gestão | você não responde pela base | peça ao responsável |
| A aba Arquivos não responde | serviço de documentos parado | veja [Operação da instalação](../../instalacao/operacao.md) |

## Limites

- Documento: até 16.000 caracteres e 4 anexos.
- Anexo: até 60 KB cada e 120 KB somados.
- Importação: até 8 arquivos `.md`, ou um ZIP com até 150 KB abertos.
- Links aceitos: `https`, `mailto`, títulos do próprio texto, documentos publicados e anexos.

## Veja também

- [Bases de conhecimento](bases.md)
- [Do Markdown à recuperação](../../tutoriais/markdown-ate-recuperacao.md)
- [Referência de operações](../referencia-operacoes.md)
