# 98 · Artefatos e versões

- Estado: validada localmente em 2026-12-24T23:12:08-03:00. Envio pendente.
- Menu: Administração → Artefatos e versões.

## Entregue

- `apps/api/art98.py`: registro local imutável, com versão, digest, origem, assinatura e canal.
- Promoção entre laboratório, homologação e produção sem gerar novo pacote.
- Catálogo de DLL e instalador por leitura de metadados. Nenhum binário é executado.

## Verificação

```sh
sh tests/suite.sh art98
```

Observado: publicar outro conteúdo na mesma versão foi recusado. Digest divergente bloqueou o uso. O pacote promovido manteve o digest.

## Limites

- O registro é interno. Não há publicação em registro externo.
- A assinatura digital embutida em DLL ou instalador não é validada.

## Reversão

Reverta o commit. Os pacotes gravados permanecem.
