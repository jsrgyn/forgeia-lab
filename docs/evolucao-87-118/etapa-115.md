# 115 · Catálogo de recursos

- Estado: validada localmente em 2026-12-25T09:08:12-03:00.
- Menu: Administração → Catálogo de recursos.

## Entregue

- `apps/api/cat115.py`: publicação, revisão, busca, comparação, pacote, prévia, importação, ativação, atualização, reversão, retirada e revogação.
- Oito tipos: processo, modelo de fábrica, agente, persona, skill, ferramenta, prompt e relatório.
- O ZIP é o mesmo da Portabilidade, com manifesto, somas e assinatura. O contrato do arquivo não mudou.

## Caminho entre organizações

1. Publique um recurso já aprovado no módulo dele. Escolha a licença.
2. Engenharia ou QA revisa. Quem publicou não aprova.
3. Produto exporta o pacote. As dependências vão junto.
4. No destino, veja a prévia e importe. Tudo entra em revisão.
5. Depois da revisão local, mapeie pessoas e conexões e ative.

## Regras

- Pessoas, identificadores locais, permissões e segredos não entram no pacote.
- Campo desconhecido é recusado, mesmo com assinatura válida. Nada do pacote é executado.
- Agente importado nasce inativo, no nível Executor e sem repositório.
- Prompt, skill, ferramenta, persona e relatório chegam como rascunho ou revisão no módulo dono.
- Processo ativado para um setor só começa por pessoa desse setor. O Designer faz essa conferência.
- Execução aberta segue na versão em que começou, mesmo após atualização, reversão ou revogação.
- A licença "Uso interno (não exportar)" bloqueia o pacote.

## Verificação

```sh
sh tests/suite.sh cat115 prompt104 bi113 aval105 tela115.mjs tela36.mjs
```

Observado: um processo de QA saiu de Aurora com ferramenta e skill e foi instalado em Boreal com pessoas e conexões de Boreal. A versão 2 foi ativada e revertida com duas execuções abertas, que terminaram. Pacotes com lixo, alteração, arquivo extra ou campo proibido foram recusados.

## Corrigido nesta etapa

O teste da 113 deixava um relatório de avaliação incompleto, e a promoção de prompts falhava ao lê-lo. A leitura agora aceita só relatório selado.

## Limites

- A revogação chega ao destino no próximo pacote importado. Não há aviso automático entre organizações.
- Ativação por setor vale para processo e skill. Os outros tipos seguem o acesso do próprio módulo.
- Modelo de fábrica só é aceito se for igual ao que já vem no ForgeIA.
- O filtro de segredos do pacote é rígido. Texto com palavras como "token" exige ajuste antes de exportar.

## Reversão

Reverta o commit. Os recursos criados nos outros módulos continuam lá.
