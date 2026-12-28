# Casos para Ragas e Promptfoo

Você vai avaliar uma suíte e exportar os casos para outras ferramentas.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232. Se precisar, siga a [instalação](../../SUBIR-SIMULADO.md).
- Os exemplos terminam em `01`. Troque o número a cada repetição.
- Pessoa: Carla, de QA.
- Ragas e Promptfoo não estão instalados. O ForgeIA só gera e lê os arquivos.

## Passos

1. Abra **Qualidade → Avaliação de IA**. Em **Execuções → Executar suíte**, escolha uma suíte e mantenha o resto.
2. No cartão da execução, clique em **Exportar para Ragas**.
3. Em **Casos de ouro**, clique em **Exportar para Promptfoo**.

## Resultado esperado

| Arquivo | Conteúdo |
|---|---|
| `ragas.json` | `user_input`, `response`, `retrieved_contexts` e `reference` em cada caso |
| `promptfooconfig.json` | `prompts` e `tests` |

## Usar fora do laboratório

Faça em outra máquina ou contêiner, só com casos inventados. Nada desta parte foi executado neste laboratório.

### Promptfoo

O comando abaixo segue a [página de CI/CD](https://www.promptfoo.dev/docs/integrations/ci-cd/) e grava um JSON:

```sh
npx promptfoo@latest eval -c promptfooconfig.json -o results.json --fail-on-error
```

Atenção: ele baixa o pacote da internet e pode chamar um provedor pago, conforme a configuração. O arquivo exportado não define provedor. Você escolhe.

Depois, na mesma tela, Carla abre a seção **Integrações** e usa **Importar resultado do Promptfoo**.

### Ragas

Carregue o arquivo conforme a [documentação oficial](https://docs.ragas.io/en/stable/). Parte das métricas usa um modelo como juiz. Isso pode ter custo e enviar conteúdo a um fornecedor. Prefira um modelo local.

O resultado importado é informativo. Ele não libera uma promoção.

## Limpeza

Apague os arquivos baixados.

A tela completa está em [Avaliação de IA](../manuais/qualidade/avaliacao-ia.md).
