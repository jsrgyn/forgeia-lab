# Arquivos, OCR, contratos REST e SOAP e landing pages

- **Público:** autoria, integrações e revisão
- **Menu:** Conhecimento → Documentos → aba Arquivos
- **Situação:** real no laboratório. A leitura roda em serviço isolado, sem rede, e nunca altera o original

Abra **Matriz de capacidades** para ver o que cada formato permite. O limite é 200 KB por arquivo.

## Ler uma planilha ou texto

1. Na aba de textos e dados, escolha o tipo e o arquivo e clique em **Processar cópia**.
2. Confira codificação, delimitador, tipos e avisos. Zeros à esquerda são mantidos.
3. Clique em **Baixar CSV protegido**. Células iniciadas por `=`, `+`, `-` ou `@` recebem prefixo para não virarem fórmula.

PPT antigo não é aceito. DOC e XLS são convertidos em cópias DOCX e XLSX, sem macros.

## Ler PDF digitalizado ou imagem (OCR)

1. Abra **PDF e imagens**, escolha idiomas e rotação e clique em **Processar cópia**. São aceitas até 12 páginas.
   - **Corrigir a inclinação da página** endireita foto ou digitalização torta, até 12 graus.
   - A opção de PDF pesquisável devolve o arquivo com o texto por baixo da imagem, até 2 MB. O texto é o da leitura automática, sem as suas correções.
2. Compare o texto com o original, principalmente nas páginas marcadas com **revisar**. A confiança é uma estimativa do Tesseract, não garantia.
3. Outra pessoa, com permissão de aprovar entrega (Davi), confirma em **Aprovar como outra pessoa**.
4. Leve o texto aprovado para a [Biblioteca editorial](editor-markdown.md) e publique. Só então ele pode ser citado pelo RAG.

## Contrato REST (OpenAPI)

1. Escolha OpenAPI 3.0 ou 3.1. A versão 2.0 é recusada.
2. Revise operações, parâmetros e respostas.
3. Em **Criar ferramentas em rascunho**, marque só as operações necessárias. Consulta vira leitura e alteração vira efeito externo.
4. Aprove e ative em [Personas e kits](17-personas.md). No laboratório os destinos aceitos terminam em `.invalid`, `.test` ou `.local`, e a credencial é sempre uma referência do cofre.

## Contrato SOAP (XML, XSD e WSDL)

1. Abra **XML e WSDL**, escolha o arquivo e, se houver, o XSD.
2. Leia operações, mensagens, tipos e endereços. Nenhum endereço é chamado.
3. Em erro de validação, use a linha e a coluna indicadas. Entidade externa e inclusão remota são recusadas.

O laboratório documenta o contrato SOAP, mas não executa chamadas SOAP.

## Landing page

1. Na aba **Landing page**, preencha briefing, título, seções e cores e clique em **Gerar nova versão**.
2. Confira a prévia isolada. O contraste mínimo é 4,5:1.
3. Clique em **Exportar ZIP**. A página não tem script, formulário nem recurso externo. A publicação é feita fora do ForgeIA.

## Formulário de exemplo

A criação de formulários existe só no conector Google. Ela foi testada contra servidor simulado e cria o formulário sem publicar. Veja [Google Workspace](google-workspace.md).

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| Conteúdo acima do limite aceito por esta tela | Divida o arquivo. O limite é 200 KB |
| Leitura vazia no OCR | Corrija a rotação e confira os idiomas |
| Ferramenta não aparece para o agente | Ela nasce em rascunho. Falta aprovar, ativar e incluir em um kit |

## Desativar e desfazer

Cada resultado é uma cópia com hash do original. Para interromper uma ferramenta, desative-a em Personas e kits. Para uma landing page, gere outra versão.
