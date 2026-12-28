# Administrador

Você cuida de usuários, perfis, fábricas, parâmetros e de todos os cadastros. O perfil Administrador vale para a instância inteira.

Outras pessoas não abrem **Cadastros da fábrica → Usuários** nem **Cadastros da fábrica → Perfis e permissões**.

## O que você vê

Os cadastros da instância e as fábricas de que você participa. Os dados de outras fábricas não aparecem.

Algumas telas pedem também uma função no processo. [Execuções](../processos/execucoes.md) e [Cópia e recuperação](../sistema/copia.md) pedem Operações. O editor de [Documentos](../conhecimento/documentos.md) pede Autoria, Produto, Engenharia ou QA.

## O que você não pode

- Aprovar o que você mesmo fez.
- Mudar o próprio acesso, se suspender ou se inativar.
- Suspender ou rebaixar o [dono](dono.md).
- Decidir por uma função que não é a sua. O perfil abre a tela. A função no processo diz quem decide.

## Perfil, função e responsabilidade

São três coisas separadas.

| Item | O que define | Exemplo |
|---|---|---|
| Perfil | As telas que a pessoa abre e o que faz nelas | Operador |
| Função no processo | O que a pessoa escreve ou aprova | QA |
| Responsável | Quem responde por um setor, agente ou base | Responsável pelo setor |

Os perfis de uma pessoa somam. Uma negação vence qualquer liberação.

## Rotina

| Quando | O que fazer | Onde |
|---|---|---|
| Todo dia | Ver o que espera por você | [Painel](../inicio/painel.md) |
| Todo dia | Resolver o que impede o trabalho | [Roteiro de implantação](../inicio/roteiro.md), aba **Prontidão** |
| Quando alguém entra | Cadastrar e entregar a senha provisória | [Usuários](../cadastros/usuarios.md) |
| Quando alguém sai | Suspender e indicar substituto | [Usuários](../cadastros/usuarios.md) |
| Todo mês | Revisar perfis e exceções | [Perfis e permissões](../cadastros/perfis.md) |

## Tarefas

### Cadastrar uma pessoa

1. Abra **Cadastros da fábrica → Usuários** e clique em **Novo usuário**.
2. Preencha **Nome completo**, **E-mail** e **Login**.
3. Escolha **Função no processo** e os perfis.
4. Se o perfil pedir alcance, marque os escritórios, setores ou agentes.
5. Clique em **Criar usuário**.
6. Copie a senha provisória e entregue à pessoa por um meio seguro. Ela aparece uma vez e vale 72 horas.
7. Clique em **Já entreguei**.

A pessoa escolhe a senha definitiva na primeira entrada.

### Ajudar quem perdeu a senha

Na ficha da pessoa, clique em **Redefinir senha** e depois em **Gerar senha provisória**. A senha do dono é exceção: só o dono recupera.

### Afastar uma pessoa

1. Na ficha, clique em **Suspender**.
2. Informe o motivo e, se houver, quem substitui.
3. Clique em **Suspender acesso**. A sessão cai na hora.
4. Em **Responsabilidades**, use **Passar a outra pessoa** no que ela cuidava.

Use **Reativar** para devolver o acesso.

### Outras tarefas

- Criar escritórios e setores: [Fábrica, escritórios e setores](../cadastros/estrutura.md).
- Criar agentes: [Agentes](../cadastros/agentes.md).
- Ver o que vem pronto: [Padrões da plataforma](../sistema/padroes.md).
- Conferir quem fez o quê: [Trilha de registros](../governanca/trilha.md).

## Cuidados

- Cadastre pessoas nas cinco funções: Produto, Autoria, Engenharia, QA e Operações. Sem elas, uma demanda não chega ao fim.
- Dê o menor perfil que resolve. Você pode somar outro depois.
- Se a pessoa não encontra uma tela, confira o perfil. Se não encontra um botão de decisão, confira a função.
