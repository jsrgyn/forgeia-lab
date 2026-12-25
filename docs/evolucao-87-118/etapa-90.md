# 90 · Segurança, DevOps, SRE e infraestrutura

- Estado: validada localmente em 2026-12-24T22:33:19-03:00. Envio pendente.
- Menu: Administração → Segurança e operação; personas no pacote de mesmo nome.

## Entregue

- Dezoito personas, incluindo observabilidade de IA, LLMOps, FinOps de IA e privacidade.
- `apps/api/ops90.py`: seis tipos de evento com persona que propõe, persona que revisa, papel que autoriza e pontos obrigatórios do plano.
- Propor, revisar e autorizar exigem três pessoas. O plano é identificado por hash e a execução é manual.
- Tabela de capacidades. Aprovar fornecedor, alterar orçamento, acessar o host e implantar em produção nunca são de agente.

## Verificação

```sh
sh tests/suite.sh ops90 personas88 telas-evo.mjs
```

Observado: certificado e degradação foram para quatro especialistas diferentes e autorizadores diferentes. Plano incompleto, revisão própria e hash divergente foram recusados. Agente com perfil Docker e todas as concessões possíveis não obteve host nem implantação. Leitura de metadados não abriu investigação de fonte. Só Produto aprova fornecedor.

## Limites

O módulo registra planos e resultados; não troca certificados nem reinicia serviços. Alertas automáticos entram na 103.

## Reversão

Reverter o commit. Os eventos permanecem no histórico.
