# 73 · Dados

Base f589cad9590a30c8bcd3adfc17384444397c05f5 conferida por fetch na branch forgeia/ciclo-4-56-80. Arquivos alterados além dos índices e deste relatório: admin, Admin, data73, DataKit e teste data73.

## Operação, evidências e roteiro para a etapa 80

No perfil local, Administração → Kit de Dados. Lia prepara e avalia, Ana cria o agente. Em Personas e kits, Lia submete, Ana aprova e Davi ativa. Ana atribui o kit à persona e a persona ao agente. Sem integração externa ativa.

Vera usa amostra-sintetica e perfil-sintetico com analise73. Ana cadastra o alias PostgreSQL dados73 em Bancos e dados para seu setor e informa semente, tamanho e distribuição. SQL parametrizado consulta o JSON sintético em transação somente leitura pela fonte 52 e conexão 48. O esquema admite apenas inteiros, valor nulo e grupo A ou B. Sem importação de dados pessoais. A saída JSON relaciona cada indicador ao identificador da consulta e ao hash da amostra.

Semente 42 repetida nas duas distribuições gerou igualdade integral. Semente 43 mudou os hashes. Normal b513c8a5 e uniforme 200f7f4a com 121 linhas brutas, uma duplicada e um nulo, SQL e Python iguais. Identificadores 17 e 82 detectados. Diferenças de médias 4,476 e 5,356, p bilateral 0,001 no teste de permutação sem anomalias. Coluna extra e alias ausente recusados, Boreal sem relatórios. Regressão docker exec -i forgeia33-simulation-api-1 python -B - < tests/bi52.py aprovada. Painel conferido em 390 e 1280 px, valores e vínculos de origem legíveis na captura móvel. Para desfazer, suspender o kit e revogar o alias dedicado.

## Reprodução na raiz

Com a VM exclusiva ativa, executar sh lab32 build e FORGEIA_ENV=simulation sh lab32 up. Manter FORGEIA_ENV=simulation sh lab32 portal em outro terminal para http://127.0.0.1:4232. Usar dados fictícios.

```sh
. ./engine.sh
cat tests/area_kit.py tests/data73.py | docker exec -i forgeia33-simulation-api-1 python -B -u - 'Kit de Dados'
node tests/tela-area.mjs 73 'Dados' '' 'Médias sem anomalias'
```

## Reversão

Reverter o commit desta etapa em revisão própria, reconstruir as imagens e repetir a subida do perfil. Não remover volumes nem registros do diário. As verificações são locais, sem produção e sem CI obrigatória detectada.
