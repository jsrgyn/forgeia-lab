# Testar perguntas antes de liberar

- **Público:** quem administra ou responde pelo agente
- **Menu:** Conhecimento → Bases de conhecimento → aba Bases e coleções → Teste de recuperação
- **Situação:** real no laboratório, perfil de simulação

## Passos

1. Escolha **Agente da consulta** e **Coleção da consulta**.
2. Faça a mesma pergunta nas estratégias **Textual**, **Vetorial** e **Híbrida**.
3. Use o **Filtro** por seção quando a base tiver assuntos distintos. **Incluir trechos da mesma seção** amplia o contexto.
4. Marque **Útil** ou **Insuficiente**. A avaliação entra na auditoria sem o texto da pergunta.

## Conferir

Monte de cinco a dez perguntas com a fonte esperada e anote qual estratégia a traz primeiro.

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| A estratégia Textual não encontra | A pergunta usa palavras que não estão na fonte. |
| A Vetorial traz trecho sem relação | Pode haver colisão entre termos. Aumente a dimensão ou a relevância mínima. |

## Desativar e desfazer

O teste não altera a base. Não há o que desfazer.

Veja também: [diagnóstico](diagnostico-rag.md)
