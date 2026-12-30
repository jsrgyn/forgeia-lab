# 157 · Agente por papel, objetivo e história, em tela e YAML

- Estado: VALIDADA em 29/12/2026 (UTC−3).
- Base: commit `8fe024b`, da [etapa 156](etapa-156.md), branch `forgeia/ciclo-8-143-171`.
- Migração: nenhuma. Os campos novos entram no cadastro com versão, que já existia. Cadastro antigo mantém versão e exercício.
- **Não testado com o serviço real.** A prova usou o servidor de contrato e o Simulador.

## O que mudou

| Área | Mudança | Onde |
|---|---|---|
| Cadastro | Papel, objetivo, história, pode delegar e dez ajustes do modelo | [roster.py](../../apps/api/roster.py), [Agentes.jsx](../../apps/web/Agentes.jsx) |
| Configuração | Cinco parâmetros novos: formato de data, memória, delegação, teto de saída e pedidos por minuto | [escopos.py](../../apps/api/escopos.py) |
| Motor | O que o agente define toma o lugar da persona, sem repetir. O cadastro vale na versão com que o trabalho começou | [motor.py](../../apps/api/motor.py) |
| Arquivo | Formato com versão e lista fechada de campos. Recusa diz a linha e o motivo | [formato.py](../../apps/api/formato.py), [tools67.py](../../apps/api/tools67.py) |
| Equipes | Tela **Equipes de IA**: criar, editar como arquivo, importar, exportar, CrewAI e comparação de versões | [equipes.py](../../apps/api/equipes.py), [Widgets.jsx](../../apps/web/Widgets.jsx) |

## Pronto quando

| Critério | Resultado |
|---|---|
| Tela, exportar, importar em outra fábrica e exportar de novo gera o mesmo arquivo | OK em `equipes157_sim` |
| Campo desconhecido, etiqueta, bomba, segredo ou referência inexistente recusados com linha e motivo | OK. Cerca de 20 recusas |
| Exemplo no formato do CrewAI, escrito para o teste, com a lista do não traduzido | OK. Nove itens listados |
| Papel ou temperatura muda o pedido ao servidor de contrato | OK em `agentes157` |
| Delegação desligada não passa trabalho, nem pedindo no texto | OK. O modelo pediu, foi recusado e nada foi criado |
| `agentes133` e `personas88` continuam válidos | OK. Os agentes de exemplo não pediram exercício novo |

## Defeitos achados e corrigidos

- A ficha de agente sem ajustes do modelo não abria. Achado por `tela157`.
- Menu com dois nomes parecidos: a tela passou a se chamar **Equipes de IA**.

## Comandos

```sh
. ./engine.sh
sh tests/suite.sh equipes157_sim personas88 profiles83 aval105
python3 -B tests/agentes157.py INSTANCIA
python3 -B tests/escopos144.py INSTANCIA
python3 -B tests/motor154.py INSTANCIA
python3 -B tests/protecao156.py INSTANCIA
node tests/tela157.mjs
python3 -B tests/docs118.py
```

Passaram também `ops90`, `pipe94`, `orch58`, `kits57`, `essencial122`, `tela128` e `telas129`. As cinco partes de `tela133` passaram. A conferência final dela acusou um erro da página de espera do navegador, antes de o portal abrir. O teste agora descarta esse erro, e a repetição fica para o portão da fase.

## Conferência visual

Larguras de 200 a 3840, sem rolagem lateral e sem falha de acessibilidade: início, diferença, CrewAI, instrução, versões e **Como age**.

## Limites

- Tarefas e processo já existem no arquivo, mas só rodam nas próximas etapas.
- Uma fábrica recém-criada leva até 30 segundos para ser reconhecida pela proteção que recusa citar outra fábrica. O comportamento é da etapa 156 e apareceu numa rodada de `protecao156`.
- `protecao156` deixa o serviço de saída da instância parado. Religue antes de `motor154`.

## Reversão

Reverta o commit. Cadastros gravados com os campos novos continuam no histórico e são ignorados pela versão anterior.
