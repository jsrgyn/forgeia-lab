# 2 · Cadastrar e avaliar um DBA de MySQL 5.7

Você vai criar uma especialização e medir o agente em um exercício com gabarito.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232 ([instalação](../manuais/01-instalacao-simulacao.md)).
- Use nomes novos a cada repetição. Os exemplos trazem o final `01`: troque por outro número.
- Perfil Ana.
- O MySQL não está instalado no laboratório. O exercício roda em SQLite descartável, com checagem estática das regras do 5.7.

## Passos

1. Abra **Cadastros da fábrica → Personas e especialidades → aba Personalidades**. Se a lista estiver vazia, clique em **Criar dados iniciais**.
2. Clique em **Novo perfil**: nome `DBA de teste 01`, alias `dba-teste-01`, tipo Especialização, herda de DBA Multiplataforma.
3. Em limites, escreva `Não usar CTE nem função de janela em MySQL 5.7`. Clique em **Criar rascunho** e depois em **Ativar**.
4. Abra **Avaliação e roteamento**, escolha o exercício `mysql57-otimizacao` e o agente `André DBA`.
5. Clique em **Avaliar em base descartável**.
6. Repita com `Ricardo DBA` e compare.
7. Clique em **Escolher especialista** com a opção Automática.

## Resultado esperado

André recebe nota alta. Ricardo recebe nota menor, porque a resposta usa recurso ausente no 5.7. A escolha automática mostra os critérios e quem foi excluído.

## Se não der certo

Se a ativação mostrar conflito, defina no próprio perfil o valor indicado na mensagem.

## Limpeza

Abra **Perfis** e clique em **Arquivar** no `DBA de teste 01`. As avaliações ficam no histórico.
