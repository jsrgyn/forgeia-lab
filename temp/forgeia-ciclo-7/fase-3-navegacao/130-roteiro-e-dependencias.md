# 130 · Roteiro de implantação e dependências

Fase 3 · Depende de: 129 · Pedido 12

## Objetivo

O administrador sempre sabe o próximo passo. Se um cadastro depende de outro, a tela diz qual falta, por que é preciso e onde criar.

## Construir

1. **Roteiro de implantação** no início de uma instância vazia e sempre disponível no menu:

   | Passo | Exige | Obrigatório |
   |---|---|---|
   | Criar a fábrica | — | sim |
   | Criar escritórios e setores | Fábrica | sim |
   | Cadastrar usuários e responsáveis | Fábrica | sim |
   | Escrever as regras da fábrica | Usuário autor e outro revisor | sim |
   | Conectar ou escolher o motor de IA | — | sim |
   | Cadastrar documentos e bases de conhecimento | Responsável | recomendado |
   | Cadastrar ferramentas e habilidades | Responsável | recomendado |
   | Cadastrar o orquestrador do setor | Setor e responsável | sim |
   | Cadastrar agentes | Setor, orquestrador e responsável | sim |
   | Montar o processo | Agentes e pessoas com função | sim |
   | Abrir a primeira demanda | Processo | sim |

2. O andamento é **calculado dos registros reais**. Não há caixa de marcar. Se um item obrigatório for inativado, o passo volta a pendente.
3. **Mapa de dependências** declarado em um só lugar, com cadastro, exigências, motivo e tela de destino. Formulários, roteiro e mensagens da API usam a mesma fonte.
4. **Antes de abrir o formulário**, confira o que falta. Exemplo: "Para cadastrar um agente você precisa de um setor. O setor define onde ele trabalha e quem responde por ele. [Criar setor]".
5. **Criar e voltar:** ao criar a dependência pelo atalho, a pessoa volta ao formulário com o que já tinha preenchido e com o novo item escolhido.
6. **Campo de escolha vazio** nunca aparece mudo: diz que não há opção, por quê e o que fazer. Diferencie "não existe", "existe inativo" e "você não tem acesso".
7. **Quem não pode criar a dependência** vê quem pode e consegue enviar um aviso interno a essa pessoa.
8. **Ao inativar**, mostre o que depende do item e exija substituição quando a regra pedir.
9. **Verificação de prontidão** da fábrica: lista o que impede o trabalho de andar, como setor sem responsável, agente sem orquestrador, função sem pessoa, base sem documento publicado ou motor indisponível.
10. **Modelos prontos** opcionais, como fábrica de software ou agência: mostram uma prévia do que será criado e criam rascunhos editáveis com o administrador como autor. Nunca criam pessoas.

## Pronto quando

- Em instância descartável vazia, um roteiro de tela vai do primeiro convite à primeira demanda aberta usando só os atalhos do roteiro.
- Cada dependência do mapa tem teste de ausência na tela e na API, com a mesma mensagem.
- O formulário retomado depois de criar a dependência mantém todos os campos.
- Inativar o único setor devolve os passos dependentes a pendente e lista os afetados.
- A verificação de prontidão aponta cada falha plantada e nenhuma a mais.

## Commit

`feat(portal): [130] guiar a implantação e explicitar dependências entre cadastros`
