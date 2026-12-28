# Personas e especialidades

Uma persona descreve como o agente trabalha e escreve. Uma especialidade descreve o que ele conhece. Nenhuma das duas dá acesso a dados ou ferramentas.

Menu: **Cadastros da fábrica → Personas e especialidades**. Situação: o cadastro é real. Os exercícios das personas prontas usam regras locais, sem modelo de IA. A avaliação de um agente em base descartável existe só na simulação.

## Quem pode

| Perfil ou permissão | O que faz |
|---|---|
| Quem lê Agentes | Vê as três abas |
| Quem tem Gerenciar modelo | Instala, cria, ativa e atribui |
| Quem tem Autorizar ferramenta | Usa **Conceder ferramenta** |
| Função QA, diferente de quem propôs | Aprova mudanças e gabaritos |
| Quem tem Autorizar ferramenta ou Aprovar entrega | Aprova itens da aba **Pacotes** |

## Antes de começar

Em uma fábrica vazia, abra a aba **Personalidades** e escolha **Criar dados iniciais**. As outras partes dependem disso.

## Qual aba usar

| Quero | Aba |
|---|---|
| Aproveitar especialistas prontos | **Personas prontas** |
| Escrever ou adaptar um perfil | **Personalidades** |
| Dar ferramentas e limites a uma persona | **Pacotes** |

## Personas prontas

### Instalar um pacote

1. Vá a **Instalar pacotes**.
2. Escolha **Instalar pacote** e a área. Exemplos: Qualidade, Atendimento, Engenharia.
3. Confirme. Repetir não duplica.
4. Ative os perfis desejados na aba **Personalidades**.

### Testar uma persona

Use **Executar exercício**. A nota compara os achados com um gabarito guardado. **Propor gabarito** muda o esperado, e outra pessoa de QA usa **Aprovar gabarito**.

### Revisar uma mudança por impacto

1. Use **Registrar mudança** e marque o impacto, como banco ou tela.
2. A tela indica os especialistas necessários.
3. Uma pessoa de QA usa **Registrar evidência** para cada um.
4. Depois, usa **Aprovar mudança**.

Enviar outra revisão apaga as evidências anteriores.

### Atribuir a um agente

1. Use **Atribuir personas**.
2. Se precisar de ferramenta, use **Conceder ferramenta** com agente e ambiente.
3. Confira com **Verificar acesso**.

## Personalidades

### Criar um perfil

1. Escolha **Novo perfil**.
2. Escolha o tipo: Personalidade ou Especialização.
3. Preencha nome, **Alias**, **Responsável humano** e **Instruções**.
4. Se for variação de outro, use **Herda de**. Resolva os conflitos que a tela apontar.
5. Escolha **Criar rascunho**.
6. Abra o perfil e escolha **Ativar**.

Mudanças se fazem em **Editar perfil** e **Salvar nova versão**. Os trabalhos já iniciados mantêm a versão com que começaram.

### Escolher quem faz

**Escolher especialista** compara os candidatos e explica a escolha. Você pode decidir por conta própria.

### Levar perfis a outro lugar

Use **Exportar todos os perfis**. No destino, use **Importar perfis**. Eles entram como rascunho.

## Pacotes

Um pacote liga área, persona, habilidade, ferramenta e kit. O kit é o conjunto de ferramentas que uma persona pode usar, com limite de chamadas e de tempo.

### Montar um kit

1. Use **Novo item** para criar área, persona, ferramenta e kit.
2. Em cada um, use **Enviar para revisão**.
3. Outra pessoa usa **Aprovar** e depois **Ativar**.
4. Use **Atribuir persona ao agente**.
5. Use **Atribuir kit à persona**. Escolha o escopo e o modo Conceder ou Negar.
6. Confira em **Permissões efetivas**.

**Simular uma chamada** mostra se ela seria aceita. Nada é executado. **Suspender** tem volta. **Revogar** não tem.

## Resultado

A persona ativa aparece no passo **O que sabe** do cadastro de [agentes](agentes.md).

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| “Crie antes os dados iniciais em Personalidades e especializações” | A fábrica está vazia. | Abra a aba **Personalidades** e crie os dados. |
| “Alias em uso” | O apelido se repete. | Use outro. |
| “Remova segredos do perfil” | O texto parece ter senha ou chave. | Retire o segredo. |
| “Ciclo de herança” | Um perfil herda dele mesmo. | Corrija **Herda de**. |
| “Ferramenta fora do kit da persona” | O kit não tem a ferramenta. | Inclua e aprove. |
| “Sem persona ativa” | O agente não tem persona em uso. | Atribua uma persona ativa. |

## Limites

- Uma chamada de kit aceita de 1 a 600 usos por minuto e de 1 a 120 segundos.
- Especialidade em um banco não instala o banco. A avaliação usa só PostgreSQL e SQLite.
- Personalidade muda tom e método. Ela não muda permissão.

## Veja também

- [Ferramentas e habilidades](ferramentas.md)
- [Bancos de dados](../../tecnica/bancos.md)
