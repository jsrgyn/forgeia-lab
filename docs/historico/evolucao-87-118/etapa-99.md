# 99 · Infraestrutura como código

- Estado: validada localmente em 2026-12-24T23:12:08-03:00. Envio pendente.
- Menu: Administração → Infraestrutura.

## Entregue

- `apps/api/iac99.py`: inventário, plano com hash, riscos, autorização, estado e desvio.
- `iac99` e `iac99.py`: comando do operador. A API não tem acesso ao Docker.
- A autorização vale para um plano, um destino e uma versão do estado, por 24 horas. Alterar o plano anula a autorização.
- Leitura do plano JSON do OpenTofu e conferência estática de manifesto Kubernetes.
- Assistente de hospedagem com Docker Compose, Kubernetes, Vercel e Cloudflare, com limites datados e custo "desconhecido" quando não há preço conferido.

## Uso

```sh
sh iac99 validate
sh iac99 inventory
sh iac99 apply ID
sh iac99 drift PILHA
sh iac99 destroy PILHA
```

## Verificação

```sh
sh tests/suite.sh iac99 host:operador99 tela99.mjs
```

Observado: a configuração real do laboratório foi validada. O plano sem autorização foi recusado. O plano autorizado criou um contêiner real, sem privilégio e sem porta. A memória alterada por fora apareceu como desvio. A pilha foi removida ao final. O destino diferente foi bloqueado.

## Limites

- OpenTofu, Ansible, Kubernetes, Helm, Pulumi e Packer não estão instalados. Aparecem como referência, sem execução.
- Aplicação externa está bloqueada. Só a pilha descartável do laboratório pode ser aplicada.

## Reversão

Execute `sh iac99 destroy PILHA` e reverta o commit.
