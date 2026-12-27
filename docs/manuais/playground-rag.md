# Testar perguntas antes de liberar

- **Público:** quem administra ou responde pelo agente
- **Menu:** Conhecimento → Bases de conhecimento → aba Testar
- **Situação:** real no laboratório, perfil de simulação

Há dois testes. O da tela mostra **o que um agente receberia**, somando todas as bases ligadas a ele. O da base, na aba **Testar** do registro, procura só naquela base.

## Passos

1. Na aba **Testar** da tela, escolha o **Agente** e escreva a **Pergunta ou tarefa**. Se quiser, escolha um processo.
2. Clique em **Ver o que o agente receberia**.
3. Se faltou um trecho, abra a base e repita a pergunta na aba **Testar** dela. Em **Filtrar a busca**, compare **Textual**, **Vetorial** e **Híbrida**.
4. Responda **Ajudou?** A avaliação fica no histórico sem o texto da pergunta.

## Conferir

Monte de cinco a dez perguntas com o documento esperado e anote qual busca o traz primeiro.

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| A busca Textual não encontra | A pergunta usa palavras que não estão no documento. |
| A Vetorial traz trecho sem relação | Aumente a dimensão ou a relevância mínima em **Avançado**. |

## Desativar e desfazer

O teste não altera a base. Não há o que desfazer.

Veja também: [diagnóstico](diagnostico-rag.md)
