# Primeiro pipeline

Você vai testar um pedido de mudança (PR), aprovar o pacote e pedir um ambiente temporário.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232. Se precisar, siga a [instalação](../../SUBIR-SIMULADO.md).
- Os exemplos terminam em `01`. Troque o número a cada repetição.
- Pessoas: Rui, da Engenharia, e Carla, de QA.
- O commit e o PR são simulados. Nenhum repositório externo é acessado.

## Passos

1. Como Rui, abra **Engenharia → Integração e entrega → Integração**. Em **Projetos → Cadastrar projeto**, use o nome `Frete 01` e mantenha os arquivos de exemplo.
2. Abra **Engenharia → Integração e entrega → Pipelines**. Em **Novo pipeline**, escolha o modelo `Integração por commit e PR` e o projeto `Frete 01`.
3. Troque para Carla, abra a mesma aba e clique em **Publicar** no cartão `Frete 01`.
4. Volte para Rui. Em **Integração → Projetos → Simular commit ou PR**, escolha `Frete 01`, evento `pr` e ramificação `feature/frete`.
5. No cartão da execução, clique em **Ver detalhes e logs** e confira os testes e a cobertura.
6. Como Carla, use **Decidir promoção** com `aprovar` e o motivo `Testes e cobertura conferidos`.
7. Como Rui, abra **Engenharia → Integração e entrega → Ambientes**. Em **Solicitar ambiente**, escolha a revisão de `Frete 01`.

## Resultado esperado

- A execução passa de "Aguardando aprovação" para "Pacote aprovado".
- O ambiente aparece como "Solicitado".

Para ver o bloqueio, simule outro PR com o arquivo `frete.py` quebrado. A execução falha e nenhum pacote é gerado.

## Criar o ambiente de verdade (opcional)

O pedido fica na fila até alguém aplicar pelo terminal. Na raiz do laboratório, rode:

```sh
sh efemero95 sync
```

O comando sobe um contêiner local. O código de acesso aparece no terminal.

## Limpeza

Clique em **Encerrar** no ambiente. Se você rodou o comando opcional, rode de novo e confira que nada ficou:

```sh
sh efemero95 sync
sh efemero95 list
```

A tela completa está em [Integração e entrega](../manuais/engenharia/entrega.md).
