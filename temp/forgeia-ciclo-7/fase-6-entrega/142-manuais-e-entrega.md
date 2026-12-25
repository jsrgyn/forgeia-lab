# 142 · Manuais e entrega

Fase 6 · Depende de: 141 · Pedidos 26 e 27

## Objetivo

Reescrever a documentação como a de um produto pronto: o que é, como funciona, como instalar e como usar. Quem lê não precisa saber em que etapa, ciclo ou commit algo foi feito.

## Ponto de partida

Contagem de 25/12/2026: há referência a etapa ou ciclo em 23 linhas do README, em 32 arquivos de `docs/manuais` e em 6 de `docs/tecnica`. O README está organizado por ciclos e repete a instalação em mais de um lugar. `docs/manuais/README.md` e `tests/docs118.py` também dependem dessa organização.

## Regra de escrita

- Descreva o comportamento atual, no presente e por assunto. Nada de "a etapa 81 entregou", "ciclo 4", SHA, data de validação, "novo" ou "melhorado".
- Cada assunto tem um texto só. Os outros apontam para ele.
- Diga com clareza o que é real, simulado, opcional ou indisponível. Limite é informação do produto e permanece, sem a história.
- Nomes de comando que contêm número, como `lab32` e `recovery38`, são nomes e ficam.
- Confira cada afirmação no código e na tela. Não reaproveite frase antiga sem conferir.

## Construir

1. **README**, curto: o que é a plataforma, para quem, conceito, imagem da tela com dados inventados, principais capacidades, arquitetura em um diagrama, início rápido dos três ambientes, situação e limites, segurança e índice da documentação.
2. **Manual de instalação e execução**, com uma parte independente para cada ambiente:

   | Parte | Conteúdo |
   |---|---|
   | Preparação | Requisitos, VM exclusiva, ferramentas, construção das imagens e conferência do destino |
   | Simulação | Subir, abrir, escolher pessoa de exemplo, conferir, parar e atualizar |
   | Homologação | Preparar, subir, certificado, convite, cadastro do dono, primeira fábrica, atualizar **mantendo os cadastros** e recomeçar com **`--zerar`** |
   | Produção | Pré-requisitos, capacidade, certificado, segredos, cópia, subida, primeiro acesso, aprovação, atualização e retorno. Informar o que ainda impede uso real |

   Todo passo tem comando completo, resultado esperado, como confirmar e o que fazer se falhar. Uma tabela compara os três ambientes: endereço, dados, login, convite, módulos e se aceita `--zerar`.
3. **Manter ou zerar a homologação**, em página própria e com aviso destacado: diferença entre os dois comandos, o que é apagado, o que permanece, cópia automática, confirmação, convite novo, como recuperar e perguntas comuns.
4. **Especificação do produto:** visão, conceitos e vocabulário, perfis e permissões, estrutura da fábrica, agentes, conhecimento, processos, atividades e decisões, arquivos, monitoramento, integrações, regras de negócio, requisitos não funcionais e limites.
5. **Especificação técnica:** arquitetura, serviços, tecnologias e versões, modelo de dados, isolamento, identidade e sessão, API e eventos, estados, execução dos agentes, armazenamento, segurança, observabilidade, configuração, cópia, desempenho medido, testes e decisões de arquitetura com o motivo.
6. **Guias por papel:** administrador dono, administrador, responsável por escritório, setor e agentes, operador, suporte, curador, usuário, monitor e auditor.
7. **Guias por função**, organizados pelas categorias do menu da etapa 129, com o que é, quem pode, campos, passos, resultado e erros. Reúna os manuais que tratam do mesmo assunto e retire a numeração herdada. Mantenha a referência de operações, gerada do código.
8. **Tutoriais:** do convite à primeira entrega aprovada como principal. Revise os existentes.
9. **Histórico separado.** Mova relatórios de etapas, progresso antigo e evidências para `docs/historico`, com um índice que explica que é registro interno. README e manuais não apontam para ele. Não apague. `docs/decisoes.md` e `docs/progresso.md` continuam no lugar, porque o AGENTS.md os exige. Em `docs/decisoes.md`, preserve as decisões vigentes e separe as substituídas.
10. **Ajuste os links** e as referências em código e testes aos caminhos movidos. A ajuda da tela aponta para o guia correspondente. Revise também textos da interface que citem etapa ou ciclo.
11. **Guarda automática:** um teste recusa número de etapa, ciclo, SHA e link para o histórico em README, manuais, tutoriais e especificações. Outro confere links, âncoras, comandos e nomes de tela.
12. **Relatório final** do trabalho em `docs/historico/ciclo-7/relatorio-final.md`: matriz dos pedidos, provas, defeitos, pendências, riscos e commits. É o único lugar com essa informação. Mova para lá também os registros de `docs/ciclo-7`.

## Entrega

- Não envie ao servidor, não integre na `main` e não implante. Apresente a branch, o último commit e as opções ao usuário.
- Pergunte se ele quer enviar e integrar. Só faça isso com resposta expressa e pelo processo de `docs/decisoes.md`.
- Entregue os dois caminhos para a homologação dele, manter ou zerar, com os comandos e o que conferir. Quem executa é ele.

## Pronto quando

- Seguindo só o manual, em cópia limpa do commit, os três ambientes sobem. Produção é ensaiada em instância descartável.
- Os dois caminhos da homologação foram executados como escritos, na instância descartável: um mantém os cadastros e o outro termina sem registros e com convite novo.
- A guarda automática passa e falha quando se planta uma citação de etapa.
- Todo item do menu tem guia, e todo guia aponta para tela que existe. Nenhum texto orienta a usar tela, convite ou pessoa retirada.
- Nenhum arquivo de histórico foi perdido, conferido por contagem e hash.
- O relatório final não declara concluído nada que a etapa 141 marcou como parcial ou não testado.

## Commit

`docs(forgeia): [142] reescrever README, manuais e especificações como produto único`
