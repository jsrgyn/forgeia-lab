# Permissões

## Ordem de decisão

1. Sessão válida, origem e CSRF.
2. Projeto da pessoa. A política do banco esconde as demais organizações.
3. Ação exigida, como Ler, Editar ou Exportar. Uma negação explícita vence.
4. Papel na etapa: autoria, revisão, Engenharia ou Operações.
5. Independência: quem criou não aprova.
6. Versão e hash do que foi aprovado.

## Agente

O acesso é a interseção entre estado ativo, atribuição, kit, vínculo e autorização do recurso. Persona, nível, nota e texto recuperado nunca ampliam o acesso.

| Ação | Cria | Aprova |
|---|---|---|
| Documento editorial | autoria do projeto | revisão do projeto |
| Consulta SQL | quem tem Editar | outra pessoa da Engenharia |
| Vínculo de conhecimento | quem tem Gerenciar modelo | Operações |
| Conexão Google | quem tem Autorizar ferramenta | outra pessoa com Aprovar entrega |
| OCR | quem tem Usar conexão | outra pessoa com Aprovar entrega |

## O que a transferência não leva

Segredos, aliases, liberações, vínculos, tokens e resultados. O destino confere a assinatura antes de ler o conteúdo e recria o índice.
