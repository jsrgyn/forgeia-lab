# 96 · Qualidade e rastreabilidade

- Estado: validada localmente em 2026-12-24T23:12:07-03:00. Envio pendente.
- Menu: Administração → Central de qualidade.

## Entregue

- `apps/api/qual96.py`: requisito, critério, caso, execução, evidência, defeito, reteste e decisão humana.
- Situações separadas: passou, falhou, pulado, instável e sem teste. Severidade e prioridade são campos distintos.
- Cobertura de requisitos e de código sempre com o denominador.
- Importação dos formatos aceitos por `parse`, com XML sem entidades externas.
- Teste real de interface no navegador isolado, de API por HTTP no contêiner da revisão e de carga curta.
- `apps/api/backlog.py`: a fila só aprova QA quando há decisão vigente para a revisão e o pacote exatos.

## Verificação

```sh
sh tests/suite.sh qual96 maturidade87
```

Observado: a falha gerou defeito, a correção gerou novo SHA, o reteste passou e só então houve aprovação. A evidência do SHA antigo não liberou o novo. Uma demanda sem cobertura aparece como "sem teste". Falha sem caso registrado também bloqueia.

## Limites

- Ferramentas externas de teste entram por arquivo de resultado. Nenhuma conta externa foi usada.
- A carga é curta e local. Não representa capacidade de produção.

## Reversão

Reverta o commit. Os eventos gravados permanecem no histórico.
