# Cadastrar e avaliar um DBA de MySQL 5.7

Você vai criar uma especialização e medir dois agentes em um exercício de resposta conhecida.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232. Se precisar, siga a [instalação](../../SUBIR-SIMULADO.md).
- Os exemplos terminam em `01`. Troque o número a cada repetição.
- Pessoa: Ana.
- O MySQL não está instalado. O exercício roda em uma base SQLite descartável, com conferência do texto contra as regras do 5.7.
- A avaliação em base descartável existe só na simulação.

## Passos

1. Abra **Cadastros da fábrica → Personas e especialidades → Personalidades**. Se a lista estiver vazia, clique em **Criar dados iniciais**.
2. Abra **Novo perfil**. Use nome `DBA de teste 01`, alias `dba-teste-01` e tipo Especialização. Em **Herda de**, marque DBA Multiplataforma.
3. Nos limites, escreva `Não usar CTE nem função de janela em MySQL 5.7`.
4. Clique em **Criar rascunho** e depois em **Ativar**.
5. Abra **Avaliação e escolha**.
6. Em **Exercício**, escolha **Otimizar último pedido por cliente em MySQL 5.7**. Em **Agente avaliado**, escolha `André DBA`.
7. Clique em **Avaliar em base descartável**.
8. Repita com `Ricardo DBA` e compare as notas.
9. Em **Escolher eu mesmo**, deixe **Escolha automática** e clique em **Escolher especialista**.

## Resultado esperado

- André recebe a nota maior. A resposta de Ricardo usa um recurso que o 5.7 não tem.
- A escolha automática mostra quem foi escolhido, o que pesou e quem ficou de fora.

O perfil criado nos primeiros passos não muda a nota desses dois agentes. Ele mostra como uma especialização é cadastrada.

## Se não der certo

Se a ativação mostrar conflito, defina no próprio perfil o valor indicado na mensagem.

## Limpeza

Volte a **Perfis** e clique em **Arquivar** no `DBA de teste 01`. As avaliações ficam no histórico.

A tela completa está em [Personas e especialidades](../manuais/cadastros/personas.md).
