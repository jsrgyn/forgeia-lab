# 110 · Comunicação e colaboração

- Estado: validada localmente em 2026-12-25T06:06:51-03:00.
- Menu: Administração → Conversas.

## Entregue

- `apps/api/chat110.py`: salas por setor, demanda, reunião e conversa direta, com pessoas e agentes.
- Menções, anexos de texto, pedido de ajuda, transferência, alternativas com opinião, decisão formal, validação por pares e ata.
- O agente responde com o motor e as fontes já existentes. Ele lê só o que todas as pessoas da sala podem ler.
- Limite de mensagens, de chamadas, de custo e de quatro passagens entre agentes. Uma volta ao mesmo agente é interrompida.
- Texto e anexos têm prazo e podem ser apagados. O diário guarda autor, hash e requisição.
- O escritório mostra "Em conversa" para o agente do quadro, sem o texto.

## Verificação

```sh
sh tests/suite.sh chat110 tela110.mjs
```

Observado: @Ricardo analisou a consulta no MySQL 5.7 com fonte. @João só propôs depois da decisão formal de Rui, mesmo com "aprovado" escrito no chat. @Ana recebeu o aviso e validou a regressão. Uma recusa posterior voltou a bloquear a proposta. Lia, sem acesso, não viu a sala. A menção repetida acionou uma vez.

## Limites

- @Ana é a pessoa do laboratório. Ricardo e João são agentes locais, sem modelo de linguagem.
- A validação no chat não move a fila de demandas nem libera publicação.
- Os avisos ficam no portal. Nenhuma mensagem sai do laboratório.
- As mensagens carregam ao atualizar a tela. Não há recebimento instantâneo.

## Reversão

Reverta o commit. A migração 0015 só amplia os tipos aceitos na tabela e pode permanecer.
