# 7 · Primeiro projeto

Você vai escrever um requisito, dividir em tarefas, mover no quadro e gerar o cronograma.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232 ([instalação](../manuais/01-instalacao-simulacao.md)).
- Use nomes novos a cada repetição. Os exemplos trazem o final `01`: troque por outro número.
- Perfil Lia (Autoria).

## Passos

1. Abra **Processos e projetos → Projetos e planejamento**.
2. Em **Novo plano → Criar plano**, use nome `Primeiro projeto 01`, início `01/02/2027` e limite em andamento `1`.
3. Em **Backlog e roadmap → Salvar item**, mantenha o número `0`, escolha tipo Requisito, título `Avisar entrega` e critério `Aviso em até um minuto`.
4. Em **Dividir requisito em tarefas**, informe o requisito `1` e cole:

   ```text
   Criar aviso | 3 | Rui
   Testar aviso | 2 | Carla | 1
   Publicar guia | 1 | Lia | 1
   ```

5. No quadro, clique em **Mover 2 · Criar aviso para Em andamento**.
6. Tente mover também `Testar aviso`. O quadro recusa, porque o limite é 1.
7. Em **Linha de base e Microsoft Project**, use **Gravar linha de base** com o motivo `Início do projeto`.
8. Use **Exportar plano** com formato XML.

## Prova

O quadro mostra `1 de 1 · no limite`. O cronograma destaca o caminho crítico. O arquivo XML baixado contém `Avisar entrega`.

## Se não der certo

Se o item não aparecer, confira se o plano aberto é o seu em **Planos → Abrir plano**.

## Limpeza

Mova `Criar aviso` para Concluído e apague o XML baixado. O plano fica no histórico: não há exclusão.

Continue no [guia 33](../manuais/33-produto-planejamento.md).
