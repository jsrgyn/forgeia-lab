# 100 · Publicação gradual

- Estado: validada localmente em 2026-12-24T23:12:08-03:00. Envio pendente.
- Menu: Administração → Publicações.

## Entregue

- `apps/api/dep100.py`: publicação direta, canário e blue-green, com seleção semanal, plano fixo, autorização e retorno.
- Chaves de recurso com dono, percentual e validade.
- Mudança de IA em sombra e canário, ligada à regressão da etapa 93.
- A variante depende da sessão. Aumentar o percentual só acrescenta sessões ao candidato.

## Verificação

```sh
sh tests/suite.sh dep100 host:operador99
```

Observado com dois contêineres reais: 25% das sessões foram para a versão candidata, que falhou em 37,8% dos pedidos. A publicação foi interrompida, todo o tráfego voltou ao digest anterior e os dados da versão estável ficaram iguais.

Observado na simulação: menos de 50 amostras não liberam expansão. Demanda reprovada não entra na seleção semanal. Alterar o plano anula a autorização. A sombra não produziu efeito externo. O canário de IA com qualidade 0,6 contra 0,95 foi revertido.

## Limites

- No ensaio real, o cliente de teste distribui os pedidos. Não há balanceador de produção.
- Migração de banco sem caminho de volta exige plano de recuperação e não é revertida pelo canário.

## Reversão

Use Reverter na publicação e reverta o commit.
