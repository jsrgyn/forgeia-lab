# 131 · Telas restantes no padrão novo

Fase 3 · Depende de: 130 · Pedidos 6, 9, 13, 17 e 23

## Objetivo

Levar ao padrão da 128 todas as telas que ainda usam a disposição antiga, sem perder função.

## Construir

1. **Fila de migração** a partir do inventário da 119, por frequência de uso e gravidade: conhecimento, personas, orquestração, ferramentas, processos, IA, governança, integrações, atendimento, qualidade, engenharia e kits. As telas de setor, agente, conhecimento e editor serão aprofundadas na fase 4: aqui recebem só a estrutura comum.
2. **Telas do núcleo `evo`** (31 módulos): adapte o desenhista comum em `Evo.jsx` e o formato de `view` em `apps/api/evo.py`. Cada seção passa a ser lista paginada, registro ou operação. Uma mudança central vale por todos.
3. **Telas próprias** (demais módulos): migre uma a uma com as peças comuns.
4. **Em cada tela:** introdução preenchida, agrupamento de campos, ação principal, lista paginada, estados, confirmação com efeito, histórico e termo técnico explicado.
5. **Substitua dado cru** por campos legíveis. Hash, identificador e JSON ficam em "Detalhes técnicos", com botão de copiar.
6. **Revise os textos** de botão e mensagem: verbo claro, resultado esperado e nada de número de etapa, nome de arquivo ou jargão interno na interface.
7. **Retire o código antigo** que ficou sem uso, inclusive a navegação de `Admin.jsx` e os estilos globais.
8. Registre em `docs/ciclo-7/etapa-131.md` a tabela de telas com antes, depois, teste e pendência.

## Pronto quando

- A tabela cobre 100% das telas. Nenhuma lista sem limite no servidor, conferido por teste que enumera as rotas.
- Todo formulário técnico tem introdução com as cinco partes da etapa 128.
- Nenhum `window.confirm` nem JSON cru como conteúdo principal.
- Todas as telas passam nas larguras do mestre, por teclado e nos dois temas, com o banco vazio e com o banco cheio.
- Cada operação existente antes continua acessível e testada.
- Regressão completa da fase 3 na simulação e na instância descartável vazia.

## Limite de tamanho

Se a etapa não couber em uma sessão, divida por categoria em commits `[131] parte N` e mantenha a tabela como ponto de retomada. A etapa só é validada com a tabela completa.

## Commit

`refactor(portal): [131] migrar as telas restantes para o padrão de cadastro`
