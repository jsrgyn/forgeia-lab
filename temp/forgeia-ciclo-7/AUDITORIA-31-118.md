# Auditoria dos prompts anteriores · etapas 31 a 118

Feita em 25/12/2026 sobre o commit 26d4b9a, antes de retirar os prompts antigos de `temp`.

## Resultado

| Pasta retirada | Etapas | Commits encontrados | Situação registrada |
|---|---|---|---|
| `forgeia-ciclo-3-git` | 31 a 55 | todas | 25 validadas |
| `forgeia-ciclo-4-git` | 56 a 80 | todas | 25 validadas |
| `forgeia-ciclo-5-git` | 81 a 86 | todas | 6 validadas, a 83 com três itens não implementados |
| `forgeia-ciclo-6-git` | 87 a 118 | todas | 32 validadas |

## Como foi conferido

- Cada número de etapa foi procurado no histórico da `main` e na pasta `docs`. Todas têm commit. Todas têm registro próprio, exceto a 55, cuja evidência é o relatório final do ciclo 3.
- O SHA-256 dos 50 prompts das etapas 31 a 80 coincide com o anotado em `docs/ciclo-3/progresso.md` e `docs/ciclo-4/progresso.md`. O texto retirado é o mesmo que foi executado.
- Os limites e as pendências declarados nos registros foram lidos por busca, não por leitura integral.
- Os testes antigos **não foram repetidos** nesta auditoria. A etapa 119 faz a regressão.

## O que não foi atendido e continua valendo

| Origem | Pendência | Destino |
|---|---|---|
| 83 | Correção automática de inclinação no OCR | Etapa 134, item 10 |
| 83 | PDF pesquisável a partir do OCR | Etapa 134, item 10 |
| 83 | Conta de serviço do Google: aceita no cadastro, sem a troca de credencial | Fora deste ciclo; exige conta de teste |
| 91 | Projetos React em "Compilação pendente" | Etapa 136 |

## Pendências externas, já declaradas nos relatórios

Não eram falha de execução: dependem de conta, contrato, infraestrutura ou decisão.

- Segundo fator e login corporativo.
- Modelo de linguagem real, voz, vídeo, Canva, Google e anúncios em serviço real.
- GLPI real e sua API versão 2.
- Compiladores de Java, C, C++, Pascal e R. Web Push, WhatsApp e SMS reais.
- Instalação em máquina nova, recuperação após perda do computador e parecer jurídico.

## Funcionou no teste e falhou no uso

O pedido que originou este ciclo mostra pontos dados como validados que não atendem quem usa a plataforma. O ciclo 7 os reabre com critérios de uso.

| Origem | Problema relatado | Etapas |
|---|---|---|
| 14 e 33 | Convite para pessoa fictícia, sem cadastro nem senha | 123 a 126 |
| 34 e 35 | Navegação confusa, blocos no fim da página | 127 a 131 |
| 47 e 84 | Editor Markdown pouco prático | 135 |
| 81 e 82 | Duas telas de conhecimento com nomes quase iguais | 129 e 134 |
| 29 e 35 | Fábrica ao vivo sem passagem de trabalho visível | 140 |
| 32 | Homologação nasce com dados de exemplo | 121 e 122 |
