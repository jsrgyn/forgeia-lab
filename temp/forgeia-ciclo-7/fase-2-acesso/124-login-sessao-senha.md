# 124 · Login, sessão e senha

Fase 2 · Depende de: 123 · Pedidos 3 e 4

## Objetivo

Toda pessoa entra por uma tela de login própria, com login ou e-mail e senha, e chega à plataforma já com o seu acesso.

## Ponto de partida

- Sessões em um dicionário na memória, perdidas a cada reinício. Validade de 15 minutos com TLS, sem renovação.
- `operations33.py` recusa login em produção e limita a 30 tentativas por minuto na instância inteira. Todos chegam pela mesma ponte, então o endereço de rede não distingue pessoas.
- A sessão está presa a uma fábrica. Sem fábrica, hoje não há sessão.

## Construir

1. **Rota `/entrar`** com login ou e-mail, senha, exibir senha e mensagem única de falha. Sem sessão, qualquer rota da plataforma leva a ela e volta ao destino depois. O destino de volta só aceita caminho interno.
2. **Na simulação**, a mesma rota mostra o seletor de pessoas de exemplo, identificado como tal. Ele não existe nos outros perfis, nem na API.
3. **Sessão no banco**, guardada pelo resumo do identificador. Expira por inatividade em 30 minutos e no total em 12 horas, com valores configuráveis por instância. O identificador muda no login e na troca de senha. Mantenha cookie `HttpOnly`, `Secure`, `SameSite=Strict`, CSRF e verificação de origem.
4. **Sessão sem fábrica:** o dono recém-criado entra e só pode criar a primeira fábrica e gerir usuários. Quem tem várias fábricas escolhe e troca pelo topo da tela; a troca revalida o acesso.
5. **Proteção contra tentativa repetida** por conta e global, com espera crescente. Conta inexistente e senha errada têm a mesma resposta e tempo parecido. O bloqueio temporário não pode ser usado para travar o dono indefinidamente.
6. **Senha provisória:** no primeiro login de uma conta criada por administrador, a pessoa troca a senha antes de qualquer outra coisa.
7. **Minha conta** em `/minha-conta`: dados, troca de senha com a atual, sessões abertas e encerrar as outras.
8. **Esqueci a senha:** não há envio de e-mail real. A tela orienta a procurar um administrador, que redefine com senha provisória. Para o dono sem outro administrador, um comando no terminal cria um código de recuperação de uso único. Ele redefine a senha, encerra as sessões, fica registrado e não é convite.
9. **Sair** encerra no servidor. Sessão expirada leva ao login sem perder texto digitado em rascunho.
10. **Aviso de segurança honesto:** registre como pendência o segundo fator e o login corporativo.
11. **Passagem da homologação.** Com a etapa validada na instância descartável, entregue ao usuário a sequência para ele executar: construir, `sh lab32 up --zerar`, abrir o portal e gerar o convite. Explique que, sem `--zerar`, a base atual com os exemplos é mantida e não terá o primeiro acesso. Não execute, não gere nem use o convite dele.

## Pronto quando

- Entrar por login e por e-mail, com diferença de maiúsculas, funciona. Sair, expirar, suspender e trocar senha encerram o acesso na requisição seguinte.
- A sessão sobrevive ao reinício da API.
- Sessão roubada do banco não serve para entrar, porque só há resumo.
- Destino externo no retorno do login é recusado.
- Rajada de senhas erradas é contida sem impedir outra pessoa de entrar.
- A mesma sequência, executada na instância descartável com dados de exemplo antigos, termina em `/primeiro-acesso` com a base vazia. A homologação do usuário não foi alterada.
- As suítes que dependem do seletor continuam passando na simulação.

## Commit

`feat(acesso): [124] criar login, sessão persistente e troca de senha`
