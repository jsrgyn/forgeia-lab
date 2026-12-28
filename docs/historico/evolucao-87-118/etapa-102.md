# 102 · Prazos, serviços e mudanças

- Estado: validada localmente em 2026-12-24T23:21:51-03:00. Envio pendente.
- Menu: Administração → Prazos, serviços e mudanças.

## Entregue

- `apps/api/sla102.py`: acordos com o solicitante (SLA) e entre equipes (OLA), com calendário, fuso e feriados.
- Pausa com motivo e justificativa, aviso antes do prazo, escalonamento, plantão e substituto.
- Serviços e itens de configuração com responsável, versão e relações. Mostra quem é afetado por uma mudança.
- Mudança normal, padrão e emergencial, com janela, teste, retorno, aprovação e revisão posterior.
- Satisfação somente com consentimento. A média aparece a partir de três respostas.

## Verificação

```sh
sh tests/suite.sh sla102 support89 tela101.mjs
```

Observado com relógio controlado: de sexta às 17h a terça às 9h, com feriado na segunda, contaram 2 horas úteis. A pausa não consumiu prazo e adiou o vencimento. A troca de equipe manteve o SLA e separou o OLA de cada equipe. A violação avisou uma única vez. Uma mudança no servidor mostrou os dois serviços afetados. Janelas sobrepostas sobre o mesmo serviço foram bloqueadas.

## Limites

- A conferência de prazos é acionada na tela. Não há disparo automático.
- Avisos ficam interceptados no laboratório.
- O ForgeIA não executa mudanças. Ele registra a execução manual.

## Reversão

Reverta o commit. Os chamados continuam funcionando sem prazos.
