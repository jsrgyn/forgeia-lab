# Clientes · revisão local

Na raiz do laboratório, com o motor exclusivo ativo, use `sh fixtures/lab07 ensaio`. Cada chamada cria outro diretório em `fixtures/execucoes` e interpreta os papéis simulados apenas no teste. O resultado esperado inclui dois casos negativos em D02 v2. O programa termina com sucesso somente se o bloqueio funcionar. A execução não altera as demandas da API.

## Exercício manual no terminal do VS Code

Execute os comandos separadamente. Pessoas e decisões pertencem à simulação Aurora / Clientes. Cada decisão gera um JSON numerado com motivo, pessoa, versão, hora UTC e seleção semanal. Para inspecionar o histórico, use `sh fixtures/lab07 "$id"`. Use aspas nos motivos. O texto nunca é avaliado como comando pelo fluxo.

```zsh
id=$(sh fixtures/lab07 iniciar)
p="fixtures/execucoes/$id"
sh fixtures/lab07 "$id" D01 autorizar Ana 'Aceite do filtro por situação e nome'
sh fixtures/lab07 "$id" D01 planejar Lia 'Preservar busca e autorização'
cat "$p/D01-v1/plano.md"
```

Rui deve conferir as três opções em `clientes/exemplos` e o comportamento de `clientes/base/clientes.py`. Para aprovar, substitua HASH pelo SHA-256 do plano examinado.

```zsh
sh fixtures/lab07 "$id" D01 aprovar Rui 'HASH Configuração suficiente para os critérios'
sh fixtures/lab07 "$id" D01 programar Lia 'Configurar o Help'
cat "$p/D01-v1/PR.patch"
git -C "$p/clientes" show --stat demanda/D01-v1
```

Confira o diff e use o SHA completo do commit examinado em vez de SHA. Para recusar, troque revisar por devolver, indique o motivo e interrompa o roteiro. A retomada exige outra autorização e cria uma nova versão.

```zsh
sh fixtures/lab07 "$id" D01 revisar Rui 'SHA Mudança limitada à configuração'
sh fixtures/lab07 "$id" D01 integrar Lia 'Integrar revisão aceita'
sh fixtures/lab07 "$id" D01 testar Carla 'Validar critérios independentes'
cat "$p/D01-v1/QA.txt"
```

Somente após conferir o relatório aprovado, Carla pode incluir o SHA na seleção simulada.

```zsh
sh fixtures/lab07 "$id" D01 decidir Carla 'SHA Conferi os oito casos'
```

Repita com D02 e a pasta D02-v1 para exportar somente ativos. Para o ensaio negativo seguinte, use `sh fixtures/lab07 "$id" D02 autorizar Ana 'Ensaio negativo do CSV' falha`. Siga os passos para D02-v2 até testar. O modo fica fixado na autorização. Confira defeito.md. Uma nova integração suspende a seleção anterior antes do QA. O defeito impede novo aceite. A revisão seguinte parte do SHA em homologacao e precisa passar por todos os passos novamente. A seleção aponta para os SHAs aceitos, nunca para a ponta da branch.

O Git é local, sem remoto. Cada versão usa uma worktree e uma branch próprias. Os hooks e papéis protegem o fluxo normal, sem autenticação forte ou defesa contra alteração administrativa dos arquivos pelo dono do laboratório. O oráculo fica fora da árvore editável, com hash fixado. A cópia de teste contém três módulos conferidos e o oráculo. Não há montagem do projeto, arquivos pessoais, credenciais ou socket do motor. O executor usa a imagem Python local fixada, sem pull. Se um erro de infraestrutura interromper o QA, não há aceite automático.
