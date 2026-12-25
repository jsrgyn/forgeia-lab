# 97 · Segurança, segredos e privacidade

- Estado: validada localmente em 2026-12-24T23:12:07-03:00. Envio pendente.
- Menu: Administração → Segurança e privacidade.

## Entregue

- `apps/api/sec97.py`: análise de achados, exceções com prazo, SBOM CycloneDX, assinatura, contas de serviço, referências de segredo e certificados.
- Registro de tratamento de dados pessoais e aprovação de fornecedor, finalidade, classe e prazo.
- `egress`: ponto único de saída de dados. Minimiza o conteúdo e recusa destino não aprovado.
- `apps/api/google83.py`: a chamada real ao provedor passa por esse ponto.
- `apps/api/evo.py`: recusa campos que troquem o ambiente, o tipo ou o projeto de um registro.

## Verificação

```sh
sh tests/suite.sh sec97 google83
```

Observado: assinatura inválida, exceção vencida, conta revogada e relatório indisponível bloquearam. O destino não aprovado e a autorização expirada também. Os marcadores fictícios de dados pessoais e de saúde não apareceram em traces, erros, filas nem relatórios.

## Correção durante a etapa

O campo `env` da concessão era sobrescrito pelo ambiente do laboratório. Agora se chama `where`. Uma concessão antiga sem esse campo aparece como "não informado" e não autoriza nada.

## Limites

- As chaves de assinatura são de teste. O segredo é guardado só como referência, nunca como valor.
- A detecção de dados pessoais usa padrões e termos. Ela reduz o risco, mas não substitui a revisão humana.

## Reversão

Reverta o commit. A chamada ao provedor volta a depender apenas dos controles da etapa 83.
