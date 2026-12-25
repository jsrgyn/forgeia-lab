# 89 · Suporte N1 a N3

- Estado: validada localmente em 2026-12-24T22:30:58-03:00. Envio pendente.
- Menu: Administração → Central de atendimento; personas em Biblioteca de personas, pacote Atendimento.

## Entregue

- Quatorze personas de suporte, incluindo gestores de incidente, problema e conhecimento e especialista GLPI.
- `apps/api/support89.py`: filas N1, N2 e N3 com titular, substituto, expediente e ausência; classificação e prioridade; histórico único; notas internas e públicas.
- Transferência de um nível por vez, com diagnóstico registrado antes de escalar.
- Correção proposta pelo N3 e autorizada por outra pessoa. O ForgeIA não executa correção.
- Ferramentas GLPI separadas por operação. A leitura exige persona e concessão; `aplicar:correção` não pode ser concedida.

## Verificação

```sh
sh tests/suite.sh support89 personas88 tela89.mjs telas-evo.mjs
```

Observado: chamado fictício passou por N1, N2 e N3 com todo o histórico. Pular nível e escalar sem diagnóstico foram recusados. Agente sem concessão recusado, com concessão leu, e a tentativa de correção não teve efeito. Quem propôs não autorizou. A solicitante não viu a nota interna e outra organização não viu o chamado. Ausência trocou o responsável.

## Limites

Não há conexão com GLPI nesta etapa; ela entra na 101. Prazos e feriados entram na 102. A classificação usa palavras-chave.

## Reversão

Reverter o commit. Os chamados fictícios permanecem no histórico.
