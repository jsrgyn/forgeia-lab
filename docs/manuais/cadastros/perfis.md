# Perfis e permissões

Um perfil junta ações sobre assuntos da plataforma. Esta tela mostra os perfis prontos, cria os da sua instância e trata as exceções de uma fábrica.

Menu: **Cadastros da fábrica → Perfis e permissões**. Situação: real. A permissão é conferida no servidor a cada ação.

## Quem pode

Só o administrador da instância. As demais pessoas veem o próprio acesso no menu e nas mensagens das telas.

## Perfis

### Perfis prontos

| Perfil | Para quem | Alcance |
|---|---|---|
| Administrador | Cuida de pessoas, fábricas e parâmetros. Não aprova o que fez. | Instância |
| Operador | Toca o dia a dia das demandas. | Fábrica |
| Suporte | Atende chamados e consulta registros. | Fábrica |
| Responsável por escritório | Cuida de escritórios. | Escritórios escolhidos |
| Responsável por setor | Cuida de setores. | Setores escolhidos |
| Responsável por agentes | Cuida de agentes. | Agentes escolhidos |
| Curador de conhecimento | Cuida de bases, documentos e regras. | Fábrica |
| Usuário | Só pede e acompanha os próprios pedidos. | Fábrica |
| Monitor da fábrica | Observa tudo que anda. | Fábrica |
| Monitor do escritório | Observa escritórios. | Escritórios escolhidos |
| Auditor | Lê e exporta. Não muda nada. | Fábrica |

Perfil pronto não muda. Para adaptar, copie.

### Criar um perfil

1. Abra o perfil mais parecido.
2. Escolha **Copiar e ajustar**.
3. Escreva nome e **Para que serve**.
4. Marque as ações de cada assunto. Marcar uma ação marca também Ler.
5. Escolha o alcance. Ele só muda enquanto ninguém usa o perfil.
6. Escolha **Criar cópia**.

O perfil criado aparece em **Da sua instância**.

### Ver antes de dar a alguém

1. Abra o perfil e escolha **Ver como este perfil**.
2. Percorra o menu que a pessoa veria.
3. Escolha **Fechar prévia**.

É só uma prévia. Ela não muda seu acesso nem o de ninguém.

### Ajustar ou arquivar

- **Ajustar** muda o perfil para todas as pessoas que o usam.
- **Arquivar** tira o perfil das escolhas.

### Dar o perfil a uma pessoa

Isso se faz em [Usuários](usuarios.md), na aba **Acesso**. Uma pessoa pode ter até 12 perfis. As ações se somam.

## Exceções da fábrica

Use uma exceção quando uma regra vale só aqui ou só para uma pessoa.

### Criar uma regra

1. Abra a aba **Exceções da fábrica**.
2. Em **Regras adicionais**, escolha **Nova regra**.
3. Escolha **Pessoa ou perfil**, **Ação**, **Setor** e **Classificação**.
4. Em **Efeito**, escolha Negar ou Permitir.
5. Escolha **Salvar regra**.

A regra vale na hora. Negar vence qualquer perfil. Administradores não são limitados por exceção.

### Conferir o acesso de alguém

Em **Acesso de cada pessoa**, veja o que ela pode de fato, com perfis e exceções somados.

## Resultado

Ao entrar ou atualizar a página, a pessoa vê só as telas permitidas. Uma ação negada responde com a causa.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| “Perfil pronto não muda. Copie e ajuste a cópia” | Tentativa de editar um perfil pronto. | Use **Copiar e ajustar**. |
| “O Administrador não é copiado: ele vale para a instância inteira” | Não há administrador parcial. | Copie outro perfil. |
| “Marque pelo menos uma ação” | O perfil ficaria vazio. | Marque Ler em um assunto. |
| “Já existe um perfil com este nome” | Nome repetido. | Use outro. |
| A pessoa abre a demanda, mas não aprova | Aprovar depende da função no processo. | Confira a função em [Usuários](usuarios.md). |
| A pessoa responde pelo setor, mas não o vê | Responsabilidade não é permissão. | Dê um perfil com alcance nesse setor. |

## Limites

- Esconder um item do menu não é a proteção. O servidor recusa a ação sem permissão.
- A exceção não concede a ação Acesso. Cuidar de usuários e perfis é só do administrador.

## Veja também

- [Permissões em detalhe](../../tecnica/permissoes.md)
- [Segurança e privacidade](../governanca/seguranca.md)
