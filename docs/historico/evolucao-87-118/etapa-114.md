# 114 · Portal do solicitante

- Estado: validada localmente em 2026-12-25T08:56:59-03:00.
- Menu: Administração → Portal do solicitante.

## Entregue

- `apps/api/portal114.py`: solicitação de serviço, problema ou demanda; anexos; dúvidas; novidades; confirmação; reabertura; avaliação.
- Usa os chamados da 89, os prazos da 102, os artigos da 101 e o vínculo com o GLPI. Não há segundo cadastro de chamado.
- Busca só em artigo aprovado. A causa interna não aparece para quem pede.

## Regras

- Cada pessoa vê apenas as próprias solicitações. Chamado alheio responde como inexistente.
- Nota e anexo da equipe são internos. A pergunta da equipe é pública para quem pediu.
- Anexos: txt, csv, log, md, png e pdf, até 400 KB, com conferência do conteúdo e prazo de 180 dias.
- Enviar duas vezes o mesmo formulário não abre outra solicitação.
- O convite de pesquisa sai uma vez por solicitação, mesmo depois de reabrir.

## Verificação

```sh
sh tests/suite.sh portal114 sla102 support89 tela114.mjs
```

Observado: Lia pediu, anexou, respondeu à dúvida, confirmou, avaliou e reabriu. Carla não viu a solicitação, os anexos nem a conversa. Boreal também não.

## Limites

- Os avisos ficam no portal. Nenhum e-mail ou mensagem sai do laboratório.
- Os anexos não passam por antivírus.
- A pergunta da equipe não pausa o SLA. A pausa continua na etapa 102, com motivo.

## Reversão

Reverta o commit. Os chamados continuam na Central de atendimento.
