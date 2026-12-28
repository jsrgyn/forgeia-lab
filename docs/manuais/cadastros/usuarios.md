# Usuários

Cadastra as pessoas, diz em que fábrica trabalham e o que podem fazer. Também suspende e devolve o acesso.

Menu: **Cadastros da fábrica → Usuários**. Situação: real. Na simulação não há senha.

## Quem pode

Só o administrador da instância vê e usa esta tela. Ninguém muda o próprio acesso.

## Antes de começar

- Crie a [fábrica](estrutura.md).
- Decida o [perfil](perfis.md) de cada pessoa.

## Perfil, função e responsável

| Conceito | O que decide | Onde se define |
|---|---|---|
| Perfil | Que telas a pessoa abre e que ações faz | Nesta tela |
| Função no processo | Que etapas ela aprova ou escreve | Nesta tela |
| Responsável | Por qual lugar ou agente ela responde | [Estrutura](estrutura.md) e [Agentes](agentes.md) |

Exemplo: o perfil Operador abre a demanda. Só a função QA aprova a etapa de qualidade.

## Campos

| Campo | O que escrever | Regra |
|---|---|---|
| **Nome completo** | O nome usado no trabalho | De 3 a 120 caracteres. |
| **E-mail** | O endereço da pessoa | Único. Nada é enviado. |
| **Login** | Aceite o sugerido | De 3 a 40 caracteres. Único. |
| **Função no processo** | Produto, Autoria, Engenharia, QA ou Operações | Uma por fábrica. |
| **Perfis** | Um ou mais | Até 12 por pessoa. Alguns pedem o lugar. |

## Passos

### Criar um usuário

1. Escolha **Novo usuário**.
2. Preencha nome, e-mail e login.
3. Em cada fábrica, escolha função e perfis.
4. Se o perfil for limitado, escolha escritórios, setores ou agentes.
5. Escolha **Criar usuário**.
6. Use **Copiar senha** e entregue a senha por um meio seguro.
7. Escolha **Já entreguei**.

A senha provisória aparece uma vez e vale 72 horas. A pessoa escolhe a dela na primeira entrada.

Marque **Administrador da instância** apenas para quem vai cuidar de todas as fábricas e pessoas.

### Mudar o acesso

1. Abra a pessoa e a aba **Acesso**.
2. Escolha **Mudar acesso**.
3. Ajuste fábricas, função e perfis.
4. Confira “O que pode fazer”.
5. Escolha **Salvar acesso**.

### Suspender

1. Escolha **Suspender**.
2. Escreva o motivo. **Volta prevista** é só um lembrete.
3. Escolha passar as responsabilidades a um substituto ou deixar sem responsável.
4. Confirme em **Suspender acesso**.

As sessões abertas terminam. Para uma ausência com data de volta, prefira um [afastamento](estrutura.md#afastamentos).

### Inativar ou reativar

- **Inativar** serve para quem saiu de vez. O histórico fica.
- **Reativar** devolve o acesso. As sessões antigas não voltam. O que foi passado a outra pessoa fica com ela.

### Ajudar quem não consegue entrar

| Situação | Ação |
|---|---|
| Esqueceu a senha | **Redefinir senha** |
| Errou muitas vezes | **Desbloquear** |
| Deixou a conta aberta em outro lugar | **Encerrar sessões** |

## Resultado

A lista mostra a situação: Pendente, Ativo, Suspenso ou Inativo. Pendente quer dizer que a pessoa ainda não entrou. A aba **Histórico** guarda quem mudou o quê.

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| “Ninguém muda o próprio acesso. Peça a outro administrador” | Você abriu seu cadastro. | Peça a outra pessoa. |
| “Este login já é…” | Login repetido, inclusive de inativo. | Use outro ou reative a pessoa. |
| “Escolha ao menos uma fábrica” | A pessoa ficaria sem lugar. | Inclua uma fábrica. |
| “Reative o usuário antes de mudar o acesso” | A pessoa está suspensa ou inativa. | Reative antes. |
| “Outra pessoa mudou este cadastro. Atualize e confira antes de salvar” | Houve mudança ao mesmo tempo. | Atualize e refaça. |

## Limites

- A plataforma não envia convite nem senha por e-mail.
- Não há entrada pela conta da empresa.
- O dono da instância não pode ser suspenso. Ele passa a propriedade em [Minha conta](../navegacao.md#minha-conta).
- Usuários não são apagados.

## Veja também

- [Guia do administrador](../papeis/administrador.md)
- [Entrar e cuidar da senha](../navegacao.md#entrar)
