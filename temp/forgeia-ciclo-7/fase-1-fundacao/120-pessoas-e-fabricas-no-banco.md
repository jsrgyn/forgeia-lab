# 120 · Pessoas e fábricas saem do código

Fase 1 · Depende de: 119 · Pedidos 1 e 18

## Objetivo

O servidor passa a descobrir pessoas, funções e fábricas no banco. É a mudança que permite cadastrar usuários e começar do zero. A simulação deve continuar igual para quem a usa.

## Ponto de partida

- `ROLES` em `apps/api/backlog.py` é consultado por dezenas de módulos, às vezes na carga do arquivo, como em `env95.py` e `units.py`.
- `catalog.profiles` liga cada pessoa a uma única fábrica. `queue_members`, `members` e `principals` guardam a mesma pessoa em três lugares.
- `actor`, `person` e `owner_name` são textos gravados em eventos imutáveis. Eles não podem ser renomeados.
- `library.secret` só aceita Aurora e Boreal e lê um arquivo de chave por fábrica.
- O proxy (`server.js`) só aceita nome de fábrica com letras, por expressão regular.
- O módulo "Clientes" está fixo em `ledger` e em `jobs.pinned`, que exige seis documentos aprovados antes de qualquer execução.

## Construir

1. **Tabela de usuários da instância**, sem dependência de fábrica: chave imutável, nome completo, e-mail, login, situação, dono sim ou não, datas. A chave é o valor gravado em `actor` e `person`; o nome é só exibição. Na simulação, as chaves atuais ("Ana", "Lia") são mantidas.
2. **Vínculo do usuário com a fábrica**, com função no processo opcional e perfis de acesso. Um usuário pode pertencer a mais de uma fábrica. Em cada fábrica ele tem no máximo uma função, e várias pessoas podem ter a mesma.
3. **Um ponto único de consulta** para pessoa, função e membros da fábrica. Troque todos os usos de `ROLES` e `profiles` por ele, inclusive os que hoje rodam na carga do módulo. Dentro de uma requisição, leia uma vez por transação.
4. **Fábrica com chave técnica e nome.** A chave é gerada, só com letras e imutável, para respeitar rotas e políticas. O nome é livre e alterável.
5. **Operação interna para criar fábrica**: projeto, organização, módulo inicial, vínculo de quem criou e chave de cofre. A chave da fábrica deriva de uma chave mestra da instância, montada como segredo. As duas fábricas atuais continuam lendo as chaves existentes.
6. **Módulo e contexto.** Tire "Clientes" das regras: a fábrica tem módulo padrão próprio. Uma fábrica sem regras cadastradas recebe a orientação do que falta, e não "Contexto incompleto".
7. **Políticas de RLS** revisadas para o novo vínculo. A leitura de usuários no login é a única consulta sem fábrica e devolve só o necessário para autenticar.
8. **Guarda permanente:** um teste falha se surgir nome de pessoa ou de fábrica fora da pasta de sementes da simulação.

## Cuidados

- A migração preenche as tabelas novas a partir das atuais, sem alterar evento nem hash.
- Regra como "primeira pessoa com função Operações" precisa ter escolha explícita quando houver várias.
- Quem é bloqueado ou perde o vínculo deixa de decidir, mas o histórico continua mostrando quem decidiu.

## Pronto quando

- O teste de guarda passa e `ROLES` fixo não existe mais.
- Uma fábrica de nome acentuado e com espaço é criada por teste e passa por demanda, evento, cofre e worker.
- Duas pessoas com a mesma função na mesma fábrica funcionam, e quem fez não aprova o próprio trabalho.
- Um usuário de duas fábricas só vê a que está ativa. RLS recusa leitura e escrita cruzadas na mesma conexão.
- A regressão da etapa 119 tem o mesmo resultado, e os hashes dos eventos antigos não mudaram.
- Cópia e restauração cobrem as tabelas novas e aceitam a cópia anterior.

## Commit

`refactor(acesso): [120] mover pessoas, funções e fábricas do código para o banco`
