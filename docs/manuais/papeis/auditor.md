# Auditor

Você confere o que aconteceu: quem fez, quando, com que motivo e com que prova. O perfil lê e exporta. Não grava.

## O que você vê

Você lê a fábrica inteira, com custo e exportação:

- demandas, atividades e arquivos;
- agentes, conhecimento, ferramentas e entrega;
- painéis, custos e relatórios;
- trilha, segurança e parâmetros.

Ficam de fora os pedidos de outras pessoas, os usuários e os perfis de acesso.

## O que você não pode

- Criar, mudar, aprovar ou apagar.
- Abrir **Cadastros da fábrica → Usuários** e **Cadastros da fábrica → Perfis e permissões**. Peça essa informação a quem administra.
- Abrir **Registros técnicos**, em Chamados. Essa aba exige a permissão de usar conexão. Peça ao [suporte](suporte.md).

Se você também produz trabalho na fábrica, use outra pessoa para auditar o que você fez.

## Rotina

| Quando | O que conferir | Onde |
|---|---|---|
| Toda semana | Ações sensíveis e recusas | [Trilha de registros](../governanca/trilha.md) |
| Toda semana | Entregas aprovadas e as provas delas | [Qualidade e evidências](../qualidade/evidencias.md) |
| Todo mês | Fornecedores, acessos e exceções | [Segurança e privacidade](../governanca/seguranca.md) |
| Todo mês | Regras em vigor e quem aprovou | [Regras da fábrica](../conhecimento/regras.md) |
| Todo mês | Gasto e limites | [Custos](../inteligencia/custos.md) |

## Tarefas

### Seguir uma entrega do começo ao fim

1. Abra **Meu trabalho → Demandas** e escolha a demanda.
2. Leia as versões, as decisões e os motivos.
3. Confira se quem escreveu e quem aprovou são pessoas diferentes.
4. Em **Qualidade → Qualidade e evidências**, veja os critérios, os casos e a decisão.
5. Em **Meu trabalho → Arquivos produzidos**, abra o arquivo e a aba **Decisões**.

A aprovação de um arquivo vale só para uma versão. Compare a versão aprovada com a versão usada.

### Conferir uma ação

1. Abra **Governança → Trilha de registros**.
2. Em **Filtrar**, escolha o período, a pessoa e o módulo.
3. Leia quem fez, o que fez e quando. O conteúdo fica no próprio módulo.
4. Para levar a lista, use **Exportar CSV**.

### Conferir uma resposta de IA

1. Abra **Acompanhar → Rastros de IA**.
2. Encontre a resposta e veja o modelo, as fontes e o custo.
3. Para um assunto regulado, abra **Conhecimento → Memória → Respostas com prova**.

O texto da pergunta e da resposta não fica no rastro. Ele traz nomes, tempos e contagens.

### Levar dados para fora

Exporte só o necessário. O arquivo exportado sai do controle da plataforma. Guarde em local protegido e apague quando terminar.

## Perguntas úteis

- Quem aprovou tinha a função certa?
- O motivo explica a decisão?
- A prova é da mesma versão que foi publicada?
- A exceção tem prazo e responsável?
- Uma pessoa que saiu ainda aparece como responsável?

## Cuidados

- Publicada em laboratório é um registro, não uma implantação real.
- Não conclua só pelo painel. Confira o registro de origem.
- Relate o que encontrou a quem responde pela área. Você não corrige pela tela.
