# 95 · Ambientes temporários por demanda

- Estado: validada localmente em 2026-12-24T22:52:25-03:00. Envio pendente.
- Menu: Administração → Ambientes temporários.

## Entregue

- `apps/api/env95.py`: pedido, prazo, renovação, encerramento e evidências. A API não tem acesso ao Docker.
- `efemero95` e `efemero95.py`: comando do operador que cria, confere, expira e remove contêineres.
- Cada ambiente tem nome exclusivo, revisão fixa, dados sintéticos, rede própria sem saída, raiz somente leitura, 96 MB, 0,25 CPU e 32 processos.
- O endereço é publicado só em loopback e exige código de acesso. O portal guarda apenas o hash.
- Remoção somente com os rótulos desta etapa. As evidências são recolhidas antes.

## Uso

```sh
sh efemero95 sync
sh efemero95 list
```

O comando `sync` aplica os pedidos do portal, os prazos vencidos e os encerramentos. O código de acesso fica em `.local/share/33/efemeros`, legível só pelo dono.

## Verificação

```sh
sh tests/suite.sh env95 host:efemero95 tela94.mjs
```

Observado: duas revisões ativas devolveram resultados diferentes. Uma não alcançou a outra, o banco, segredos nem o socket do motor. A falha de partida não deixou contêiner ou rede. Depois de expirar a primeira, a segunda continuou respondendo. Uma rede sem os rótulos não foi removida.

## Limites

- A sincronização é acionada pelo operador. Não há agendamento no host.
- Há no máximo quatro ambientes abertos por projeto.

## Reversão

Execute `sh efemero95 sync` após encerrar os ambientes e reverta o commit.
