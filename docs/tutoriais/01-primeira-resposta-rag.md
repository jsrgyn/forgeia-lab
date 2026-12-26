# 1 · Primeira resposta com fonte

Você vai criar uma base, incluir um texto e receber um trecho com a fonte.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232 ([instalação](../manuais/01-instalacao-simulacao.md)).
- Use nomes novos a cada repetição. Os exemplos trazem o final `01`: troque por outro número.
- Perfil Ana.

## Passos

1. Abra **Conhecimento → Bases de conhecimento → aba Bases e coleções** e expanda **Assistente de configuração**.
2. Informe nome `Horta de teste`, alias `horta-01`, agente `Rui agente` e mantenha os demais valores. Clique em **Criar e testar base**.
3. Clique em **Atualizar indexação** até a base aparecer como **Ativa**.
4. Em **Fontes, documentos e biblioteca SQL**, use título `Canteiro`, formato MD e o texto `# Rega` seguido de `Regar lavanda nas manhãs.` em outra linha.
5. Marque a autorização, clique em **Indexar fonte** e atualize a indexação.
6. Em **Teste de recuperação**, escolha Rui agente, pergunte `Quando regar lavanda?` e clique em **Buscar trechos**.

## Resultado esperado

O primeiro trecho vem da fonte `Canteiro`, versão 1, seção Rega.

## Se não der certo

Confira o [diagnóstico](../manuais/diagnostico-rag.md) a partir do passo 1.

## Limpeza

Remova a fonte Canteiro e clique em **Desativar base**.
