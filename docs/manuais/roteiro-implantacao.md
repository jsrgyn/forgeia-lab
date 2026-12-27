# Roteiro de implantação

Para quem cuida da fábrica. O roteiro diz o próximo passo, do primeiro acesso até a primeira demanda, e continua valendo depois: se algo essencial for inativado, o passo volta a pendente.

**Onde:** Início → Roteiro de implantação. Enquanto falta algo, o **Início** também mostra o próximo passo.

## Os passos

| Passo | Precisa antes | Obrigatório |
|---|---|---|
| Criar a fábrica | — | sim |
| Criar escritórios e setores | Fábrica | sim |
| Cadastrar usuários e responsáveis | Fábrica | sim |
| Escrever as regras da fábrica | Uma pessoa que escreve e outra que aprova | sim |
| Conectar ou escolher o motor de IA | — | sim |
| Cadastrar documentos e bases de conhecimento | Responsável | recomendado |
| Cadastrar ferramentas e habilidades | Responsável | recomendado |
| Cadastrar o orquestrador do setor | Setor e responsável | sim |
| Cadastrar agentes | Setor, orquestrador e responsável | sim |
| Montar o processo | Agentes e pessoas com função | sim |
| Abrir a primeira demanda | Processo | sim |

O andamento é calculado dos cadastros. Não há nada para marcar à mão. A fábrica nova já nasce com um escritório e cinco setores.

| Situação | O que quer dizer |
|---|---|
| Feito | O registro existe e está ativo |
| Pendente | Você já pode fazer |
| Falta algo antes | Outro passo precisa vir primeiro. A tela diz qual e por quê |

## Criar e voltar

Se um cadastro depende de outro, a tela avisa antes de abrir o formulário. Exemplo: "Para cadastrar um agente você precisa de um setor. O setor define onde ele trabalha e quem responde por ele."

1. Use o botão ao lado do aviso, como **Criar setor**.
2. Preencha e salve.
3. Você volta ao formulário com o que já tinha digitado e com o novo item escolhido. **Voltar sem criar** também mantém o que foi digitado.

O retorno fica guardado por até duas horas, só na aba do navegador em que você está.

| A tela diz | O que fazer |
|---|---|
| Só o que falta | Criar |
| "Existe um setor inativo: reative-o ou crie outro." | Abrir o setor e usar **Reativar** |
| "Já existe nesta fábrica, mas fora do seu alcance." | Pedir acesso a quem cuida dos perfis |

**Se você não pode criar**, a tela mostra quem pode. **Avisar** manda um recado dentro da plataforma: ele aparece no Início da pessoa, com o botão do cadastro. É possível avisar a mesma pessoa uma vez por dia sobre o mesmo item.

## Antes de inativar

Ao inativar um lugar, um agente ou um processo, a janela lista o que depende dele e os passos do roteiro que voltam a pendente. Trabalho em andamento precisa de um substituto.

## Prontidão

A aba **Prontidão** responde "por que o trabalho não anda?". Cada problema tem o motivo e o caminho para resolver:

- fábrica inativa ou sem responsável;
- setor sem responsável ativo, ou nenhum setor ativo;
- afastamento que não pôde passar as responsabilidades;
- agente sem orquestrador, sem responsável ou com cadastro incompleto, ou nenhum agente ativo;
- função sem pessoa;
- regras por escrever ou por aprovar;
- base de conhecimento sem documento publicado;
- motor de IA que não atende a função de um agente;
- nenhum processo ativo, ou etapa sem pessoa que decida.

O motor local por regras atende só as funções Analista e Conhecimento. Com ele, a prontidão mostra as outras funções como paradas até você conectar um modelo.

## Modelos prontos

A aba **Modelos prontos** cria de uma vez a estrutura de uma fábrica de software ou de uma agência de marketing.

1. Use **Ver o que será criado**.
2. Confirme em **Criar rascunhos**.
3. Ative os agentes, complete as etapas sem pessoa e publique o processo.

Tudo nasce em seu nome, com os agentes e o processo em rascunho. O que já existe com o mesmo nome não muda. Pessoas nunca são criadas.

## Quem usa

Vê o roteiro quem tem leitura em **Estrutura**. Os botões aparecem só para o que a pessoa pode criar. Chamados, e-mails e pedidos de sistemas entram mesmo sem processo ativo, para nada se perder.
