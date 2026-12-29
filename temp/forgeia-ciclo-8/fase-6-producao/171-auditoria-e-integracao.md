# 171 · Auditoria final e integração na `main`

Fase 6 · Depende de: 170 · Pedidos 20 e 23

## Objetivo

Conferir, com olhos de fora, se o que foi pedido existe e funciona. Só então integrar.

## Auditoria

Faça em uma sessão nova de agente, que não escreveu o código. Ela recebe o [PEDIDO.md](../PEDIDO.md), a matriz e o repositório, sem a sua conclusão.

1. **Pedido por pedido**: leia o texto original, frase por frase, e aponte tela, regra, teste e prova. Situação: atendido, parcial, não atendido ou não testado com serviço real.
2. **Regras**: escolha 30 regras do mestre e das etapas e tente quebrá-las pela tela e pela API.
3. **Recursos mantidos**: compare o inventário atual com o da 143. Nada pode ter sumido sem destino.
4. **Lógica do conjunto**: procure duas telas para o mesmo assunto, opção sem efeito, módulo que ninguém usa e nome que confunde.
5. **Licenças**: componentes, pacotes, imagens e ícones. Confirme que nada do template pago entrou.
6. **Segredos**: examine todo o histórico da branch, e não só o último commit.
7. **Repetição**: rode de novo a rodada da 169 na última mudança de produto. Depois dela, só documentos podem mudar.

Defeito encontrado volta à etapa de origem, com teste e commit próprio, e o item é auditado outra vez.

## Integração

A autorização de 29/12/2026 vale para o repositório `jsrgyn/forgeia-lab`, depois da auditoria aprovada. Se faltar uma condição abaixo, **pare e pergunte**.

1. Relatório final e registro da auditoria já no commit da etapa, para que o commit enviado seja o último. A saída da conferência no servidor vai na mensagem ao usuário.
2. Árvore limpa, rodada final aprovada na última mudança de produto, exame de segredos limpo e nenhum problema alto ou médio aberto.
3. `git fetch` e conferência de que `origin/main` é ancestral da branch. Se houver commit novo nela, pare e apresente ao usuário.
4. Envie a branch `forgeia/ciclo-8-143-171`. Espere a integração contínua, se ela rodar, e corrija o que falhar.
5. Avance a `main` por avanço direto, sem força e sem criar `master`. Confira que o servidor e a cópia local têm o mesmo commit.
6. Não crie outra branch, versão, etiqueta ou publicação, e não implante.

## Entrega

- Relatório final em `docs/historico/ciclo-8/relatorio-final.md`: matriz, provas, defeitos, pendências, riscos e commits.
- Diga ao usuário, sem jargão: o que ficou pronto, o que foi testado de verdade e o que não foi, os comandos para ele atualizar a homologação dele **mantendo** os cadastros, com cópia antes, e as decisões pendentes. Quem executa é ele.
- Os prompts em `temp/forgeia-ciclo-8` só saem quando o usuário pedir.

## Pronto quando

- A auditoria tem uma linha para cada frase do pedido, com prova que outra pessoa pode repetir.
- Nenhum item está declarado como atendido com prova só de simulação, quando o pedido era de uso real.
- `main` local, `origin/main` e a branch apontam para o mesmo commit, com a saída dos comandos mostrada ao usuário.
- A homologação do usuário não foi alterada.

## Commit

`docs(forgeia): [171] registrar a auditoria final do ciclo 8`
