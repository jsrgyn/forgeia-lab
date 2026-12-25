# 8 · Primeiro pipeline

Você vai testar um PR, aprovar o pacote e pedir um ambiente temporário.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232 ([instalação](../manuais/01-instalacao-simulacao.md)).
- Use nomes novos a cada repetição. Os exemplos trazem o final `01`: troque por outro número.
- Perfis Rui (Engenharia) e Carla (QA).

## Passos

1. Como Rui, abra **Integração e entrega contínuas → Projetos → Cadastrar projeto**. Dê o nome `Frete 01` e mantenha os arquivos de exemplo.
2. Abra **Pipelines → Novo pipeline → Criar a partir de Integração por commit e PR** e escolha `Frete 01`.
3. Troque para Carla, abra **Pipelines** e clique em **Publicar** no cartão `Frete 01`.
4. Volte para Rui. Em **Integração e entrega contínuas → Projetos → Simular commit ou PR**, escolha `Frete 01`, evento `pr` e ramificação `feature/frete`.
5. No cartão da execução, clique em **Ver detalhes e logs** e confira os testes e a cobertura.
6. Como Carla, use **Decidir promoção** com `aprovar` e o motivo `Testes e cobertura conferidos`.
7. Como Rui, abra **Ambientes temporários → Solicitar ambiente** e escolha a revisão de `Frete 01`.

## Prova

A execução passa de "Aguardando aprovação" para "Pacote aprovado". O ambiente aparece como "Solicitado".

Para ver o bloqueio, simule outro PR e quebre o arquivo `frete.py`: a execução falha e nenhum pacote é gerado.

## Ir além (opcional)

No terminal, na raiz do laboratório, `sh efemero95 sync` cria o ambiente pedido. ⚠️ O comando sobe um contêiner local. O código de acesso aparece no terminal.

## Limpeza

Clique em **Encerrar** no ambiente. Se você rodou o comando opcional, rode `sh efemero95 sync` de novo e confira com `sh efemero95 list`.

Continue no [guia 34](../manuais/34-integracao-entrega.md).
