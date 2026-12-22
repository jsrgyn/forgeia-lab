# 53 — Ambientes de compilação, execução e formatos

Base afebf9a4f188f05fd6f4c9a249b963339685da7d. Hash do roteiro no índice. registry53.py (somente biblioteca padrão) define o registro. formats53.py valida formatos. runtimes53.py na raiz e o script `lab53` executam no host, pelo motor exclusivo. apps/api/runtimes53.py e Runtimes.jsx exibem registro, declarações e relatórios. qa50.py aceita o pipeline runtimes53. server.js e admin.py ganharam a rota /api/runtimes/ restrita à área, com corpo de até 64 KiB. Fixtures em fixtures/runtimes53. Sem migração.

## Requisitos e situação

| Requisito | Situação |
|---|---|
| Imagens opcionais fixadas e compatíveis com a arquitetura | Digest fixo e conferência arm64 antes de executar. Ausentes ficam bloqueadas, nada é baixado |
| Python, R, JavaScript, TypeScript, Java, C, C++, Pascal | Python 3.12.16, Node.js 22.24.0, TypeScript por remoção de tipos do Node e SQL (PostgreSQL 17.12, SQLite 3.46.1) executados. Java, C, C++, Free Pascal e R não instalados e não verificados |
| Pascal × Delphi | Free Pascal cobre Pascal e parte do modo Delphi. Projetos Delphi com VCL, FireMonkey ou componentes comerciais não são suportados |
| Versões por projeto, comandos aprovados, dependências travadas | project.json e declaração pela Engenharia. Comandos fora de build, lint, test e run são recusados. Hash do lock conferido antes da execução |
| Cache isolado | tmpfs /cache por execução, descartado ao final |
| Formatos | XML sem DTD ou entidades, TXT com codificação estrita, CSV com neutralização de fórmulas na exportação, JSON estrito, YAML em subconjunto seguro sem tags, âncoras ou aliases, SQL por dialeto em banco descartável |
| Isolamento reforçado | `--network none`, raiz somente leitura, `--cap-drop ALL`, no-new-privileges, usuário 65534, sem socket do motor, sem segredos, sem montagem do host, arquivos por tar no stdin |
| Limites | 0,5 CPU, 256 MiB sem swap, 64 processos, 16 MiB de disco (192 MiB para o PostgreSQL), 8 s, saída de 4 KiB |
| Bloqueio sem isolamento | `lab53 check` confirma 12 condições. Qualquer falha bloqueia todas as execuções. O API rejeita relatório sem isolamento confirmado |
| Relatórios ao QA e ao agente | JUnit importado no QA como Runtimes isolados (bloqueados viram pulados). Encaminhamento ao agente Programador como contexto, sem execução |

## Uso

1. Com `. ./engine.sh`, `sh lab53 check` confere o isolamento. `sh lab53 run` executa exemplos válidos e inválidos, formatos e limites e grava .local/share/53/report-*.json. `sh lab53 run Python` executa um runtime.
2. Em 127.0.0.1 porta 4232 selecionar Rui → Administração → Runtimes e formatos. Importar o relatório, conferir o registro e encaminhar ao agente João. Declarar runtime com versão, hash do lock e comandos aprovados. Validar arquivos de até 64 KiB.
3. Como Carla, em QA e evidências, importar o campo content do relatório como JUnit com ferramenta Runtimes isolados e pipeline runtimes53.
4. Para habilitar Java, C, C++, Free Pascal ou R, um operador autorizado precisa aprovar a imagem, fixar o digest arm64 no registro e repetir `lab53 run`. Não instale compiladores no servidor principal.
5. Para desfazer, remover a declaração editando-a pela Engenharia ou voltar ao código e imagens da 52. Os relatórios ficam no diário.

## Testes

- `sh tests/runtimes53.sh` em simulação e homologação: isolamento 12/12. 31 passaram, 0 falharam, 10 bloqueados. Duração por caso entre 0,13 e 0,83 s, hash SHA-256 do pacote de entrada e limpeza do contêiner confirmados. Tempo encerrado em 3,1 s com KILL, disco sem espaço, threads recusadas, memória com KILL, rede sem resolução. Lock alterado bloqueou Python. API recusou Lia ao declarar, comando deploy e relatório sem isolamento, aceitou 31/0/10, encaminhou a João e o QA registrou 31 passou e 10 pulado.
- Tentativas: o PostgreSQL esgotou os 16 MiB do tmpfs no initdb e o exemplo inválido passava pelo motivo errado. Criado disco próprio e conferência da mensagem esperada de erro (SyntaxError ou syntax error). O relatório de 20 KiB excedia o limite de 8 KiB do proxy. Mantido o limite geral e criada rota dedicada restrita à área. Ajustes de seletores no teste de tela.
- `node tests/tela53.mjs` em 390 px: importação, registro com bloqueados, nota Delphi, YAML inseguro recusado e encaminhamento.
- Regressão: editor47.py, bi52.py, support51.py, design49.py, qa50.sh, rls.py, connectors39.py, tela47.mjs, tela52.mjs, tela50.mjs, tela34.mjs, tela32.mjs, metrics.mjs e profiles32.py.

## Restrições

TypeScript executa sem verificação de tipos. O YAML aceito é um subconjunto. Compiladores ausentes não foram testados. O isolamento é de contêiner com seccomp padrão, não de máquina virtual dedicada.
