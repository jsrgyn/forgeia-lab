# 142 · Manuais e entrega

Fase 6 · Depende de: 141

## Objetivo

Deixar os manuais iguais à plataforma nova e entregar a versão para a decisão do usuário.

## Construir

1. **README:** situação por ambiente, primeiro acesso novo, endereços, perfis e links. Retire o que deixou de valer, como o seletor em homologação e a recusa de login em produção.
2. **Guias por papel**, com passos, campos e resultado esperado: administrador dono, administrador, responsável por escritório, setor e agentes, operador, suporte, curador, usuário, monitor e auditor.
3. **Tutorial principal:** do convite à primeira entrega aprovada, seguindo o roteiro de implantação, com dados inventados.
4. **Guias de ambiente** 01, 02 e 03 reescritos: simulação com exemplos; homologação e produção vazias, convite único, recuperação da senha do dono, cópia, atualização, geração nova e retorno.
5. **Manuais existentes:** corrija menu, nome de tela e caminho a partir do registro de telas da etapa 129. Atualize a referência de operações e os tutoriais 1 a 17.
6. **Documentação técnica:** identidade, sessão, permissões, tabelas, migrações, rotas, paginação, registro de telas, dependências, eventos ao vivo, arquivos e ADRs.
7. **Ajuda na tela:** a introdução de cada cadastro aponta para o guia correspondente.
8. **Relatório final** em `docs/ciclo-7/relatorio-final.md`: matriz dos pedidos, provas, defeitos corrigidos, o que é real ou simulado, pendências, riscos e commits.
9. **Conferência:** links, âncoras, comandos, nomes de botão e tutoriais executados pela tela, com os testes de documentação existentes adaptados.

## Entrega

- Não envie ao servidor, não integre na `main` e não implante. Apresente a branch, o último commit e as opções ao usuário.
- Pergunte se ele quer enviar a branch e integrar. Só faça isso com resposta expressa e pelo processo registrado em `docs/decisoes.md`.
- Informe que atualizar a homologação dele exige cópia antes. Forneça os comandos e o que conferir depois.

## Pronto quando

- Uma cópia limpa do commit compila, sobe vazia e é operada só com o guia.
- Todos os links e nomes de tela citados existem.
- Nenhum manual orienta a usar tela, convite ou pessoa que não existe mais.
- O relatório final não declara concluído nada que a etapa 141 marcou como parcial ou não testado.

## Commit

`docs(forgeia): [142] atualizar README, manuais e relatório final do ciclo 7`
