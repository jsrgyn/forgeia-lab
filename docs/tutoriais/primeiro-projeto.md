# Primeiro projeto

Você vai escrever um requisito, dividir em tarefas, mover no quadro e gerar o cronograma.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232. Se precisar, siga a [instalação](../../SUBIR-SIMULADO.md).
- Os exemplos terminam em `01`. Troque o número a cada repetição.
- Pessoa: Lia, da Autoria.

## Passos

1. Abra **Processos e projetos → Projetos e planejamento**.
2. Em **Novo plano → Criar plano**, use nome `Primeiro projeto 01`, início `01/02/2027` e **Limite em andamento** `1`.
3. Em **Backlog e roadmap → Salvar item**, mantenha o número `0`. Escolha tipo Requisito, título `Avisar entrega` e critério `Aviso em até um minuto`.
4. Em **Dividir requisito em tarefas**, informe o requisito `1` e cole:

   ```text
   Criar aviso | 3 | Rui
   Testar aviso | 2 | Carla | 1
   Publicar guia | 1 | Lia | 1
   ```

   Cada linha traz título, dias, responsável e as linhas anteriores de que depende.
5. Em **Quadro Kanban**, mova `Criar aviso` para Em andamento.
6. Tente mover também `Testar aviso`. O quadro recusa, porque o limite é um.
7. Em **Linha de base e Microsoft Project**, use **Gravar linha de base** com o motivo `Início do projeto`.
8. Use **Exportar plano** com o formato XML.

## Resultado esperado

- O quadro mostra que a coluna está no limite.
- O cronograma mostra o término previsto e a linha de base.
- O arquivo XML contém `Avisar entrega`. Ele atende ao Project para desktop. O formato MPP não é gerado nem lido.

## Se não der certo

Se o item não aparecer, confira se o plano aberto é o seu, em **Planos → Abrir plano**.

## Limpeza

Mova `Criar aviso` para Concluído e apague o XML baixado. O plano fica no histórico. Não há exclusão.

A tela completa está em [Projetos e planejamento](../manuais/processos/projetos.md).
