# Entrada, contas e dono da instância

## Para quem é

Para quem instala a plataforma e para quem vai usá-la. Cada instalação é uma **instância**: simulação, homologação ou produção.

| Instância | Como se entra |
|---|---|
| Simulação | Escolhendo uma pessoa de exemplo. Não há senha nem convite |
| Homologação e produção | Com conta própria, criada na plataforma. Não há pessoas de exemplo |

## Criar o dono da instância

O dono é a primeira pessoa da instância. Ele administra usuários, perfis e fábricas.

1. Com o perfil no ar e o portal aberto, rode no terminal:

   ```sh
   FORGEIA_ENV=staging sh lab32 convite
   ```

   Para produção, use `FORGEIA_ENV=production`. Em instância descartável, `sh instancia convite NOME`.
2. O comando mostra o endereço e o convite **uma única vez**. Não grave em arquivo.
3. Abra o endereço terminado em `/primeiro-acesso`, cole o convite e preencha nome, e-mail, login e senha.
4. Você entra direto. A tela de boas-vindas oferece criar a primeira fábrica. Depois, siga o [Roteiro de implantação](roteiro-implantacao.md).

Regras do convite:

- Vale 24 horas e uma única vez. Dez erros também o encerram.
- Se perder ou vencer, rode o comando outra vez. O anterior deixa de valer na hora.
- Depois que o dono existe, a instância não gera outro convite. Reiniciar ou restaurar uma cópia não muda isso. Só uma base nova, criada por `sh lab32 up --zerar` na homologação, volta a aceitar.
- Convite errado, vencido, trocado ou já usado mostra a mesma mensagem, de propósito.

## Senha

- De 12 a 128 caracteres. Espaços e acentos valem. Símbolo não é obrigatório.
- Uma frase curta funciona bem. Senha comum, sequência ou igual ao nome, login ou e-mail é recusada.
- A plataforma guarda só um resumo, que não permite recuperar a senha.

## Entrar e sair

- Abra o endereço da instância. Sem sessão, qualquer página leva à entrada e volta ao destino depois.
- Use login ou e-mail. Maiúsculas não fazem diferença.
- Login inexistente e senha errada mostram a mesma mensagem.
- Quem participa de várias fábricas troca pelo campo **Fábrica**, no topo.
- **Sair** encerra a sessão no servidor.

A sessão termina depois de 30 minutos sem uso ou de 12 horas no total. O dono muda esses valores em **Minha conta → Regras de entrada da instância**. Atualização automática de tela não conta como uso. Se a sessão terminar no meio do trabalho, a entrada abre por cima e o texto digitado continua na tela.

Depois de cinco senhas erradas, a espera começa em 5 segundos e dobra até 5 minutos. Só a conta tentada espera. O navegador em que você já entrou tem contagem própria, então erros feitos em outro lugar não travam você.

## Senha provisória

Quem recebe uma senha provisória escolhe outra antes de abrir qualquer tela. A provisória vence no prazo informado por quem a criou.

## Minha conta

Clique no seu nome, no topo.

| Seção | O que faz |
|---|---|
| Seus dados | Mostra nome, login e e-mail. Quem corrige é um administrador |
| Senha | Troca com a senha atual. As outras sessões são encerradas |
| Sessões abertas | Mostra navegador, abertura e último uso. Encerra uma ou todas as outras |
| Seu uso | O que é registrado sobre você, com os números. Só você e os administradores veem |
| Regras de entrada da instância | Só para o dono: minutos sem uso e horas no total |
| Propriedade da instância | Só para o dono: passa a propriedade a outro administrador ativo |

## Esqueci a senha

A plataforma não envia mensagens. Peça a um administrador uma senha provisória, criada em [Usuários](usuarios.md).

Se você é o dono e não há outro administrador, quem instalou roda no terminal:

```sh
FORGEIA_ENV=staging sh lab32 recuperar
```

O comando mostra um código que vale 1 hora e uma única vez. Use-o em `/recuperar`. Ele define a senha nova, encerra as sessões abertas e fica registrado. Não cria usuário. Numa base com mais de um dono, acrescente o login: `sh lab32 recuperar LOGIN`.

## Começar a homologação do zero

Subir uma versão nova mantém a base. Uma homologação antiga, com pessoas de exemplo, já tem dono e não mostra o primeiro acesso. Para começar vazia:

1. `sh lab32 build`
2. `FORGEIA_ENV=staging sh lab32 up --zerar`, com a confirmação digitada. O comando copia e testa a base anterior antes de apagar.
3. `FORGEIA_ENV=staging sh lab32 portal`, em um terminal que fica aberto.
4. `FORGEIA_ENV=staging sh lab32 convite`, em outro terminal.
5. Abra https://127.0.0.1:4233/primeiro-acesso e crie o dono.

## Dono protegido

O dono não pode ser suspenso, rebaixado nem excluído. Ele pode passar a propriedade a outro administrador ativo, informando a própria senha. A troca fica registrada.

## O que ainda não existe

Segundo fator e login corporativo. Até lá, a senha é a única prova de identidade: use uma longa e não a repita em outro serviço.

## Se algo não funcionar

| Sintoma | O que fazer |
|---|---|
| `só roda em um terminal interativo` | Digite o comando no terminal, sem redirecionar a saída |
| `Esta base já tem dono` | A instância já foi iniciada. Entre com a conta do dono |
| `Convite inválido ou vencido` | Confira se colou inteiro ou gere outro |
| `Muitas tentativas` | Espere os segundos indicados |
| `Esta tela está em outra fábrica` | Você trocou de fábrica em outra aba. Atualize a página |
| `A senha provisória venceu` | Peça outra a um administrador |
| `Muitos pedidos em pouco tempo` | Espere um minuto. O limite é de cada sessão |
