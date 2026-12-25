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
4. Você entra direto. A tela de boas-vindas oferece criar a primeira fábrica.

Regras do convite:

- Vale 24 horas e uma única vez. Dez erros também o encerram.
- Se perder ou vencer, rode o comando outra vez. O anterior deixa de valer na hora.
- Depois que o dono existe, a instância não gera outro convite. Reiniciar ou restaurar uma cópia não muda isso. Só uma base nova, criada por `sh lab32 up --zerar` na homologação, volta a aceitar.
- Convite errado, vencido, trocado ou já usado mostra a mesma mensagem, de propósito.

## Senha

- De 12 a 128 caracteres. Espaços e acentos valem. Símbolo não é obrigatório.
- Uma frase curta funciona bem. Senha comum, sequência ou igual ao nome, login ou e-mail é recusada.
- A plataforma guarda só um resumo, que não permite recuperar a senha.

## Dono protegido

O dono não pode ser suspenso, rebaixado nem excluído. Ele pode passar a propriedade a outro administrador ativo, informando a própria senha. A troca fica registrada.

## Se algo não funcionar

| Sintoma | O que fazer |
|---|---|
| `só roda em um terminal interativo` | Digite o comando no terminal, sem redirecionar a saída |
| `Esta base já tem dono` | A instância já foi iniciada. Entre com a conta do dono |
| `Convite inválido ou vencido` | Confira se colou inteiro ou gere outro |
| `Limite temporário` | Espere um minuto |
