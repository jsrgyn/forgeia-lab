# 13 · Casos para Ragas e Promptfoo

Você vai avaliar uma suíte e levar os casos para outras ferramentas.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232 ([instalação](../manuais/01-instalacao-simulacao.md)).
- Use nomes novos a cada repetição. Os exemplos trazem o final `01`: troque por outro número.
- Perfil Carla (QA).
- Ragas e Promptfoo **não** estão instalados aqui. O ForgeIA gera e lê os arquivos.

## Passos

1. Abra **Avaliações de IA → Execuções → Executar suíte**. Escolha uma suíte e mantenha o resto.
2. No cartão da execução, clique em **Exportar para Ragas**.
3. Em **Casos de ouro**, clique em **Exportar para Promptfoo**.

## Prova

O arquivo do Ragas tem `user_input`, `response`, `retrieved_contexts` e `reference` em cada caso. O do Promptfoo tem `prompts` e `tests`.

## Usar fora do laboratório

Faça em outra máquina ou contêiner, só com casos inventados.

**Promptfoo.** Segundo a [página de CI/CD](https://www.promptfoo.dev/docs/integrations/ci-cd/), o comando grava um JSON:

```sh
npx promptfoo@latest eval -c arquivo-exportado.json -o results.json --fail-on-error
```

⚠️ O comando baixa o pacote da internet. Ele pode chamar um provedor pago, conforme a configuração. Não foi executado neste laboratório. Depois, Carla usa **Avaliações de IA → Integrações → Importar resultado do Promptfoo**.

**Ragas.** Carregue o arquivo seguindo a [documentação oficial](https://docs.ragas.io/en/stable/). As métricas do Ragas costumam usar um modelo como juiz, o que tem custo e envia conteúdo a um fornecedor. Prefira um modelo local.

O resultado importado é informativo. Ele não libera promoção.

## Limpeza

Apague os arquivos baixados.
