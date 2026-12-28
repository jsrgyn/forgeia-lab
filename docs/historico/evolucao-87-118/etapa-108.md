# 108 · Grafo de conhecimento

- Estado: validada localmente em 2026-12-25T06:00:02-03:00.
- Menu: Administração → Grafo de conhecimento.

## Entregue

- `apps/api/graph108.py`: 20 tipos de nó e 13 relações, com direção, origem, revisão, validade e confiança.
- Relação observada e inferida ficam separadas. Uma inferida nunca tem confiança 1.
- Atualização incremental por origem. Só o que mudou é gravado, e o que a origem deixou de declarar é retirado.
- Leitura de requisitos, casos de teste, ADRs, consultas, manuais e commits já existentes no projeto.
- Mapa navegável por mouse e teclado, com busca, filtros e lista equivalente.
- A leitura é conferida em cada passo. Um nó oculto não aparece e não serve de ponte entre dois visíveis.
- Usa o PostgreSQL atual. Nenhum banco de grafos foi acrescentado.

## Verificação

```sh
sh tests/suite.sh graph108 tela108.mjs
```

Observado: em um catálogo fictício de clientes, a rota da entidade até o teste teve cinco passos observados. A rota até o manual teve um passo inferido. O ciclo entre classe e método foi achado e não travou a busca. Após retirar o endpoint, a rota até o teste sumiu e voltou quando ele foi reincluído. Reenviar o mesmo arquivo não gravou nada.

## Limites

- Até 500 nós e 2.000 relações por origem. O mapa desenha os 300 nós mais ligados e 12 por coluna. As consultas usam todos os nós visíveis.
- Classes, métodos e telas entram por arquivo. Não há leitura automática de código nesta etapa.

## Reversão

Reverta o commit. Os registros no diário permanecem sem uso.
