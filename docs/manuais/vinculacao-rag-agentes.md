# Vincular conhecimento a agentes

- **Público:** administração (cria) e Operações (aprova)
- **Menu:** Conhecimento → Bases de conhecimento → aba Ligar a agentes
- **Situação:** real no laboratório, perfil de simulação

## Passos

1. Como Ana, filtre o agente e abra **Adicionar vínculo**.
2. Escolha o **Escopo**, do Global à Sessão, e o **Modo**: Herdar, Desativado, Automático, Obrigatório, Condicional ou Documentos fixos.
3. Defina prioridade, orçamento em bytes, estratégia e as fontes. Marque **Citar fontes** para que a resposta aponte a origem.
4. Clique em **Enviar vínculo para revisão**.
5. Como Davi, abra o mesmo menu e clique em **Aprovar vínculo**. Quem criou não aprova.
6. Volte como Ana, escreva a **Pergunta de teste** e clique em **Testar contexto**.

O escopo mais específico define modo e parâmetros; em empate vale a prioridade. Regras obrigatórias entram antes da busca e não dependem de relevância.

## Conferir

**O que vale agora e de onde veio** mostra cada valor e o escopo que o definiu. O teste devolve impressão digital e contagem, sem expor o texto.

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| Sem vínculo aprovado | Falta a aprovação de Operações. |
| Negação superior | Um escopo mais amplo negou o acesso, e a negação sempre prevalece. |
| Conflito obrigatório | Dois vínculos fixam versões diferentes da mesma fonte. Revogue um deles. |
| Esclarecimento necessário | Uma regra obrigatória mudou ou falta. Revise o vínculo antes de repetir a atividade. |

## Desativar e desfazer

**Revogar vínculo** vale para as próximas atividades. O histórico permanece.

Veja também: [segurança](seguranca-conhecimento.md)
