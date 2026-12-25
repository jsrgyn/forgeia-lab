# 119 · Linha de base, cópias e decisões

Fase 1 · Depende de: nada · Prepara todos os pedidos

## Objetivo

Garantir que a refatoração possa ser desfeita e medida. Nenhuma tela muda nesta etapa.

## Construir

1. **Pasta de registro.** Crie `docs/ciclo-7/progresso.md`, com a tabela das etapas 119 a 142, estado, data, commit e evidência.
2. **Cópia dos ambientes.** Faça `sh recovery38 backup` e `sh recovery38 test REF` para simulação e homologação. Anote as referências e o estado do volume `forgeia33-staging_pgdata`, incluindo quantas fábricas, pessoas e eventos existem. Não anote conteúdo.
3. **Decisões.** Registre em `docs/decisoes.md` as cinco decisões e os limites da seção 4 do mestre, com data, e aponte quais decisões anteriores elas substituem.
4. **Regressão inicial.** Rode as suítes de serviço, RLS e telas na simulação. Guarde a lista do que já falha hoje, com a causa, para não confundir com regressão.
5. **Inventário do acoplamento.** Gere, por comando reproduzível, a lista de arquivos que dependem de pessoa fixa, fábrica fixa, `ROLES`, `profiles` e perfil de ambiente. Classifique cada ocorrência: semente de exemplo, regra de negócio, valor padrão ou teste.
6. **Inventário das telas.** Para cada um dos 87 módulos e das telas fora do menu (Skills, Memórias, Designer, Biblioteca editorial, Fábrica ao vivo): operações, quem pode, se lista, cria, altera ou inativa, em que perfis funciona, volume de dados e roteiro de teste. A tabela alimenta as etapas 122, 129 e 131.
7. **ADR.** Escreva em `docs/tecnica/adrs.md` as decisões de identidade local, fábrica criada pela interface, rotas do portal e padrão de cadastro. Diga a alternativa descartada e como voltar.

## Pronto quando

- As duas cópias foram restauradas em destino isolado com inventário igual.
- A lista de falhas anteriores existe e cada uma tem causa ou está marcada como não explicada.
- Os inventários saem de um comando que outra pessoa consegue repetir.
- `git diff` mostra só documentação e, se necessário, scripts de inventário em `tests/`.

## Commit

`docs(forgeia): [119] registrar linha de base, cópias e decisões do ciclo 7`
