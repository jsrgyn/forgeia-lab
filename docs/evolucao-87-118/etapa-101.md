# 101 · Incidentes, problemas e GLPI

- Estado: validada localmente em 2026-12-24T23:21:51-03:00. Envio pendente.
- Menu: Administração → Incidentes e problemas.

## Entregue

- `apps/api/glpi101.py`: conexão por ambiente, teste sem escrita, mapeamento e dez ferramentas separadas.
- `apps/api/glpisim101.py`: servidor local de contrato da API legada do GLPI 10, só em loopback e só na simulação.
- Leitura incremental e evento assinado. O evento só avisa qual chamado mudou; o conteúdo é lido pela API.
- Caixa de saída com novas tentativas. Cada envio leva uma marca para não repetir o que já foi gravado.
- Recorrência, duplicado, correlação de logs, cinco porquês, erro conhecido, prevenção, post-mortem e artigo com revisão humana.
- Vínculo do problema com a demanda de correção e com a versão corrigida.

## Verificação

```sh
sh tests/suite.sh glpi101 support89 tela101.mjs
```

Observado: o mesmo incidente recebido por evento e por leitura gerou um só chamado. Uma resposta perdida depois da gravação não duplicou nota nem chamado. O solicitante viu a nota pública e não viu nenhuma privada. Nota do GLPI sem marcação de visibilidade foi tratada como privada. A proposta de correção não mudou o estado. A reabertura preservou todo o histórico.

## Limites

- Nenhum GLPI real foi acessado. Endereço externo exige credencial no cofre e fornecedor aprovado na etapa 97.
- O nome do cabeçalho de assinatura dos webhooks do GLPI 11 não foi confirmado na documentação. Confirme antes de ligar um servidor real.
- A API v2 do GLPI 11, com OAuth2, não foi implementada. A API legada continua disponível no 11.

## Reversão

Desative a conexão e reverta o commit. Chamados e histórico permanecem.
