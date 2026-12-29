# 149 · Todas as telas no layout novo

Fase 2 · Depende de: 148 · Pedidos 1, 7 e 20

## Objetivo

Nenhuma tela fica com a aparência antiga, e nenhum recurso se perde na mudança.

## Ponto de partida

- `telas.json` registra 51 telas com suas partes. O inventário da etapa 143 lista operações e rotas.
- Muitos módulos técnicos são descritos pelo servidor (ADR 11) e desenhados por um formulário comum. Melhorar esse desenho melhora dezenas de telas de uma vez.

## Construir

1. **Comece pelo desenho comum** dos módulos descritos pelo servidor. Depois, as telas próprias, da mais usada para a menos usada.
2. **Formulário longo** vira passos com resumo e rascunho. Campo avançado fica recolhido. O padrão recomendado vem preenchido e explicado.
3. **Linguagem**: revise título, rótulo, ajuda e erro. Uma pessoa sem conhecimento técnico entende o que preencher. Identificador e JSON ficam em "Detalhe técnico".
4. **Uma tela, uma ação principal.** Ação que apaga, gasta ou envia para fora diz o efeito antes.
5. **Limpeza**: retire o CSS e as peças que ninguém usa mais. Um teste acusa classe sem uso e estilo antigo.
6. **Fábrica ao vivo, monitor, editor e desenho de processo** mantêm o que fazem. Mude só moldura, cor e letra, e repita os testes de fluidez.

## Pronto quando

- Cada tela e parte tem captura nas larguras do mestre e passa no teste de leitura da 148.
- O inventário de operações é igual ao da 143, sem nenhuma inalcançável.
- Todos os roteiros de tela passam. Roteiro reescrito continua comprovando o que comprovava.
- Não resta estilo antigo ativo. O tamanho total de CSS e JavaScript, antes e depois, está registrado.
- Tempo de abertura das dez telas mais usadas não piorou.

## Commit

`feat(portal): [149] levar todas as telas ao layout novo`
