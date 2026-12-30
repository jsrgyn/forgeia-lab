# Subir a homologação, passo a passo

Ambiente para montar a sua fábrica e testar com a equipe. Nasce vazio: nenhuma fábrica, pessoa, agente ou demanda. A primeira pessoa entra com um convite único e vira a dona da instância. As outras são cadastradas por ela.

Use só dados inventados.

Já tem uma homologação no ar? Vá para [atualizar mantendo os cadastros](#atualizar-mantendo-os-cadastros) ou [recomeçar do zero](#recomeçar-do-zero).

## Antes de começar

| Situação | O que fazer |
|---|---|
| Primeira vez neste computador | Faça a [preparação](docs/instalacao/preparacao.md) inteira. Ela instala as ferramentas e constrói as imagens |
| O computador foi reiniciado | Ligue a máquina virtual com o comando abaixo |
| Já está tudo ligado | Só confira o destino |

```sh
cd /Volumes/Dados/johnathansilvaresende/projetos/my/forgeia-lab
sh start-vm
(. ./engine.sh && docker info --format '{{.Name}}')
```

Resultado esperado: `colima-forgeia-lab` na última linha. Com outro nome, pare.

## 1. Preparar

Só na primeira vez:

```sh
cd /Volumes/Dados/johnathansilvaresende/projetos/my/forgeia-lab
export FORGEIA_ENV=staging
sh lab32 prepare
sh recovery38 init
```

`prepare` cria a pasta, as chaves e o certificado. `recovery38 init` cria a chave das cópias de segurança.

Resultado esperado: os dois terminam sem mensagem de erro.
Se aparecer `FileExistsError` ou `Material já provisionado`: já foi feito. Siga adiante.

## 2. Subir

```sh
sh lab32 validate && sh lab32 up && sh lab32 health
```

Resultado esperado: `db`, `api`, `worker` e `web` como `healthy`. O serviço `migrate` termina com código 0 e não aparece na lista.

Se aparecer `Serviço de documentos fora do ar` ou `Serviço de ferramentas técnicas fora do ar`: são opcionais. O restante funciona. A mensagem diz se falta imagem ou memória.

## 3. Abrir o portal

Em um segundo terminal, que permanece aberto:

```sh
cd /Volumes/Dados/johnathansilvaresende/projetos/my/forgeia-lab
FORGEIA_ENV=staging sh lab32 portal
```

Para confirmar, em um terceiro terminal:

```sh
cd /Volumes/Dados/johnathansilvaresende/projetos/my/forgeia-lab
d=.local/share/33/staging
if test -f "$d/certificate"; then d="$d/$(cat "$d/certificate")"; fi
curl --noproxy '*' --cacert "$d/tls_cert" https://127.0.0.1:4233/api/readiness
```

Resultado esperado: `{"ready":true}`.

## 4. Aceitar o certificado

O certificado é local. O navegador avisa que não o reconhece. Confira se o endereço é `https://127.0.0.1:4233` e aceite a exceção.

Ele vale 7 dias. Para renovar:

```sh
FORGEIA_ENV=staging sh lab32 rotate-tls && FORGEIA_ENV=staging sh lab32 up
```

## 5. Gerar o convite

```sh
FORGEIA_ENV=staging sh lab32 convite
```

Resultado esperado: o endereço `https://127.0.0.1:4233/primeiro-acesso` e o convite, que aparece uma única vez.

| Situação | O que acontece |
|---|---|
| Perdeu ou venceu | Rode o comando outra vez. O anterior deixa de valer |
| Prazo | 24 horas, um único uso. Dez erros o encerram |
| Já existe dono | `Esta base já tem dono`. Não há outro convite. Entre com a conta do dono |

## 6. Cadastrar o dono

1. Abra o endereço mostrado e cole o convite.
2. Preencha nome, e-mail, login e senha. A senha tem de 12 a 128 caracteres.
3. Você entra na hora.

Regras de senha, sessão e recuperação: [navegação e conta](docs/manuais/navegacao.md).

## 7. Criar a primeira fábrica

A tela de boas-vindas pede o nome da fábrica, o primeiro módulo e a sua função no processo. Ramo e fuso ficam na ficha da fábrica. Depois, o [roteiro de implantação](docs/manuais/inicio/roteiro.md) mostra o próximo passo até a primeira entrega.

Para seguir um exemplo do início ao fim, faça o tutorial [do convite à primeira entrega aprovada](docs/tutoriais/do-convite-a-primeira-entrega.md).

## Atualizar mantendo os cadastros

Antes, confira a versão que está na pasta: `git status --short` não mostra nada e `git log -1` mostra a versão que você quer subir. Só suba uma versão aprovada nos testes.

```sh
cd /Volumes/Dados/johnathansilvaresende/projetos/my/forgeia-lab
export FORGEIA_ENV=staging
sh recovery38 backup
sh lab32 build
sh lab32 validate && sh lab32 up && sh lab32 health
```

Se aparecer `A imagem do banco ainda não existe nesta versão`, rode uma vez, com internet: `sh lab32 build --rede`.

1. Anote o `ref` que `backup` mostra e confira a cópia: `sh recovery38 test REF`.
2. Depois do `up`, feche o portal com Ctrl+C e abra de novo.
3. Entre com a sua conta. Usuários, fábricas e demandas continuam lá. Se a versão antiga não pedia senha, veja [criar a senha depois de atualizar](#criar-a-senha-depois-de-atualizar).

⚠️ `up` atualiza o esquema do banco e não há comando que o volte. Para recuperar o estado anterior, use a cópia: [restaurar](docs/instalacao/operacao.md#restaurar).

Sem outra versão para construir, pule `sh lab32 build`.

### Criar a senha depois de atualizar

Só para quem vem de uma versão sem senha. As contas continuam, mas ninguém entra até criar uma. Quem era Administrador vira dono, e o convite é recusado com `Esta base já tem dono`.

1. Com o portal aberto, gere o código em outro terminal:

   ```sh
   cd /Volumes/Dados/johnathansilvaresende/projetos/my/forgeia-lab
   FORGEIA_ENV=staging sh lab32 recuperar
   ```

   Se houver mais de um dono, o comando mostra os logins. Repita com um deles no fim: `sh lab32 recuperar ana`.
2. Abra https://127.0.0.1:4233/recuperar, cole o código e defina a senha. O código vale 1 hora e serve uma vez.
3. Entre e defina uma senha provisória para cada uma das outras pessoas em [Usuários](docs/manuais/cadastros/usuarios.md).

## Recomeçar do zero

```sh
FORGEIA_ENV=staging sh lab32 up --zerar
```

⚠️ Apaga todos os registros da homologação. Leia antes [manter ou zerar](docs/instalacao/manter-ou-zerar.md).

## Parar

Ctrl+C no portal e `FORGEIA_ENV=staging sh lab32 stop`. Os dados permanecem.

## Conferência depois de subir

| Teste | Resultado esperado |
|---|---|
| `sh lab32 health` | Serviços `healthy` |
| Abrir https://127.0.0.1:4233/status | Todos os serviços em ordem |
| Usar o mesmo convite pela segunda vez | Recusado |
| Criar uma demanda e tentar aprovar com a mesma conta | Recusado: quem escreve não aprova |
| `sh recovery38 backup` e `sh recovery38 test REF` | Cópia feita e conferida |

## Se algo falhar

| Mensagem | O que fazer |
|---|---|
| `Perfil não preparado` | Faça o passo 1 |
| `só roda em um terminal interativo` | Digite o comando no terminal, sem redirecionar a saída |
| `Convite inválido ou vencido` | Confira se colou inteiro ou gere outro |
| `A zeragem deste perfil não terminou` | Repita `sh lab32 up --zerar` |
| `A plataforma está ocupada agora` | Muitas consultas pesadas ao mesmo tempo. Nada foi gravado. Espere alguns segundos e repita |
| `Destino divergente` | Pare. O banco não é o deste ambiente. Não troque volumes à mão |

Outros sintomas: [diagnóstico](docs/instalacao/operacao.md#diagnóstico).
