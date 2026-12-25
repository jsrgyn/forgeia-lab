# 107 · Memória avançada e provas

- Estado: validada localmente em 2026-12-25T05:55:56-03:00.
- Menu: Administração → Memória e provas.

## Entregue

- `apps/api/mem107.py`: oito tipos de memória, com titular, escopo, origem, prazo, revisor e base para dado pessoal.
- Estados: proposta, aprovada, contestada, expirada, revogada e esquecida.
- Duas regras aprovadas sobre o mesmo assunto não convivem. A pessoa que revisa compara as duas e marca a substituição.
- Manuais com revisões imutáveis e leitores por equipe.
- Regime de rastreabilidade por assunto. Cada afirmação recebe uma prova com revisão, hash, seção, trecho, versão do índice e instante.
- Tabela `conteudo107` (migração 0014). O diário guarda só metadados e hash, por isso esquecer apaga o texto, o índice e as provas derivadas.
- Backup e restauração incluem a tabela nova e continuam aceitando cópias antigas.

## Verificação

```sh
sh tests/suite.sh mem107 tela107.mjs
FORGEIA_ENV=simulation sh recovery38 backup
FORGEIA_ENV=simulation sh recovery38 restore <referência>
```

Observado: a memória vencida não voltou em outra sessão nem pelo cache. A resposta dada com a revisão 1 do manual foi reconstituída depois que a revisão 2 entrou em vigor. Após retirar a leitura da equipe, nem a prova nem o trace devolveram o texto. Sem fonte, a resposta foi bloqueada e encaminhada. Uma alteração feita direto no banco apareceu como "divergente". A restauração teve 27 comparações iguais.

## Limites

- O regime estrito registra evidências. Ele não certifica conformidade com a LGPD nem com normas de saúde.
- O conflito é percebido pelo mesmo assunto, no mesmo escopo. Assuntos escritos de outra forma dependem de quem revisa.
- Um texto apagado continua nas cópias de segurança anteriores até elas vencerem.
- Sem a cópia do trecho, a prova depende de a revisão do manual ainda existir.

## Reversão

Reverta o commit do código. Mantenha a tabela, que é aditiva.
