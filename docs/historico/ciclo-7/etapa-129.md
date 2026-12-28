# 129 · Menu por categoria e fim das duplicidades

- Estado: validada localmente em 2026-12-26 (America/Sao_Paulo).
- Base: commit da etapa 128, branch `forgeia/ciclo-7-119-142`.

## O que mudou

| Item | Onde |
|---|---|
| 103 entradas de menu viraram 48 telas; o que trata do mesmo assunto virou aba | [telas.json](../../../apps/web/telas.json) |
| 96 endereços antigos levam à tela nova, com o registro aberto | [telas.js](../../../apps/web/telas.js) |
| Busca pelo começo da palavra, pelo nome antigo e por tarefa em linguagem comum | [telas.js](../../../apps/web/telas.js) |
| **Padrões da plataforma**: o que vem pronto e todas as telas, com filtro por natureza | [Padroes.jsx](../../../apps/web/Padroes.jsx), [perfis.py](../../../apps/api/perfis.py) |
| Prévia do perfil com os nomes do menu | [Perfis.jsx](../../../apps/web/Perfis.jsx) |
| Manuais com o caminho novo | [manuais](../manuais-anteriores/navegacao.md) |

"O que vem pronto" sai das mesmas constantes que as regras usam. Não há texto à parte para envelhecer.

## Diferenças do mapa de partida

| Tela | No mapa | Ficou | Motivo |
|---|---|---|---|
| Rastros de IA | Somente leitura | Operação | Grava objetivos, tarifas e políticas |
| Mapa de conhecimento | Somente leitura | Operação | Liga, desliga e coleta relações |
| Fábrica ao vivo | Somente leitura | Operação | Permite inativar agente e transferir tarefas |
| Escolha de modelo | — | Escolha automática | Nome parecido com Conexões e modelos, na mesma categoria |
| Usuários e perfis | Uma tela | Duas: Usuários, Perfis e permissões | São registros diferentes, com telas próprias desde as etapas 125 e 126 |
| Trilha de registros | Fora do mapa | Governança | Tela que já existia |

`Avaliação de skills` não é tela: é uma ação dentro de Ferramentas e habilidades.

## Como repetir

```sh
. ./engine.sh
node tests/telas129.mjs
node tests/tela129.mjs
python3 -B tests/docs118.py
```

## Resultado

| Critério | Resultado |
|---|---|
| Um destino por módulo e por página | 105 partes em 48 telas, nenhuma repetida, nenhum módulo do servidor sem lugar |
| Tarefas em linguagem comum | 24 de 24 entre as três primeiras respostas da busca |
| Nome parecido na mesma categoria | Nenhum; até oito telas por categoria |
| Menu do administrador em 1280×850, recolhido | Cabe sem rolar |
| Somente leitura e Padrão da plataforma | Nenhuma operação de gravar, comparado com as leituras declaradas no servidor |
| Regressão de telas na simulação | 61 roteiros antigos aprovados e `telas-evo`; um defeito de carga encontrado e corrigido (abaixo) |
| Instâncias descartáveis vazias | `usuarios126`, `tela126`, `tela127`, `menu127`, `status127`, `matriz125` e `tela125` aprovados |
| Serviço depois da correção de carga | 35 suítes aprovadas na simulação. `a2a111`, `fin112`, `structure13`, `obs103` e `portal114` esperaram trava ao rodar em paralelo e passaram sozinhas. `sec97` varria todo o diário acumulado e passava do limite de 3 s: o teste agora procura só no que ele mesmo gravou |

## Defeito encontrado na regressão

Com o banco de ensaio cheio (mais de 70 mil registros no diário), abrir Publicações segurava por alguns segundos a trava única da organização, e as outras telas da mesma fábrica recebiam erro interno. Mudanças:

- Listas, fichas e a entrada na conta dividem a trava entre si. Só a gravação fica sozinha.
- Os módulos do núcleo comum trazem do banco só a última versão de cada registro: 2,4 s passaram a 0,5 s em Publicações.
- Banco ocupado responde 503 com uma frase, e a tela nunca mostra texto de programa.

## Limites

- Roteiro de implantação entra na etapa 130. Arquivos para avaliar entra na etapa 138.
- Dentro das abas, os módulos ainda têm o desenho antigo até a etapa 131.

- Observabilidade de IA, com 18 mil requisições de ensaio, ainda leva de 2 a 3 s para abrir. A página no servidor entra na etapa 131.

## Reversão

`git revert` do commit desta etapa. Os endereços antigos continuam no commit anterior. Não há mudança de dados.
