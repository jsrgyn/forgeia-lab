# 5 · Diagnosticar a falta de resultado

Você vai provocar três falhas e reconhecer cada uma.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232 ([instalação](../manuais/01-instalacao-simulacao.md)).
- Use nomes novos a cada repetição. Os exemplos trazem o final `01`: troque por outro número.
- Base `horta-01` ativa com a fonte Canteiro.
- Perfil Ana.

## Passos

1. **Vocabulário:** pergunte `Quando molhar as flores?`. A busca Textual não encontra, porque a fonte usa outras palavras.
2. Pergunte `Quando regar lavanda?` e compare.
3. **Provedor:** clique em **Simular indisponibilidade** e repita a pergunta. A consulta é recusada.
4. Clique em **Restabelecer provedor** e depois em **Reindexar**.
5. **Permissão:** abra **Conhecimento e RAG**, filtre um agente sem vínculo e leia o motivo mostrado.

## Resultado esperado

Você distingue três causas: falta de termo em comum, provedor parado e falta de vínculo.

## Se não der certo

Se a base não voltar, use **Reindexar** e atualize a indexação.

## Limpeza

Confirme que o provedor está disponível e a base ativa.
