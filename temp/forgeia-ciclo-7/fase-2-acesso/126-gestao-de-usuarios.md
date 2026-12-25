# 126 · Gestão de usuários

Fase 2 · Depende de: 125 · Pedidos 2, 3 e 14

## Objetivo

O administrador cadastra pessoas, concede perfis, suspende acesso e enxerga o uso da plataforma em uma tela só.

## Construir

1. **Lista de usuários** com busca, filtro por situação, perfil e fábrica, e paginação no servidor. Colunas: nome, login, perfis, situação, último acesso e última atividade.
2. **Novo usuário:** nome completo, e-mail, login sugerido a partir do nome, fábricas, perfis, alcance e função no processo. A plataforma gera uma senha provisória, exibida uma vez, com validade de 72 horas. Não há convite.
3. **Ficha do usuário** com abas:
   - **Dados** e **Acesso**, com o acesso efetivo em linguagem comum;
   - **Uso:** último login, última atividade, sessões abertas, acessos por dia nos últimos 30 dias, ações por módulo e falhas de login;
   - **Responsabilidades:** setores, agentes, documentos, bases, skills e atividades em que é responsável;
   - **Histórico** de mudanças no cadastro, com quem fez e quando.
4. **Suspender** com motivo e, se quiser, data de retorno. Encerra as sessões na hora. Antes de confirmar, mostre as responsabilidades abertas e peça um substituto ou a decisão de deixá-las sem responsável, com alerta. Decisões já registradas não mudam.
5. **Reativar**, **redefinir senha** e **encerrar sessões**, cada um com confirmação e registro.
6. **Inativar** em vez de excluir. O nome continua no histórico, e a pessoa some das listas de escolha.
7. **Medição de uso** simples e barata: registre login, saída, falha e a última atividade com intervalo mínimo de um minuto. Volume é número de acessos e de ações, não rastreamento de tela. Defina retenção de 90 dias para acessos e avise a pessoa em Minha conta sobre o que é registrado.
8. **Privacidade:** e-mail e dados de uso só para administrador e para a própria pessoa. Outros perfis veem nome e função.
9. **Campo de escolha de usuário** reutilizável, com busca e só com pessoas ativas e no alcance. Será usado como responsável nas próximas etapas.

## Pronto quando

- Administrador cria cinco pessoas com perfis diferentes. Cada uma entra, troca a senha e vê apenas o seu menu.
- Suspender com a pessoa conectada bloqueia a próxima requisição. Reativar não reabre sessão antiga.
- Ninguém altera o próprio perfil nem suspende a si mesmo.
- Login e e-mail repetidos são recusados, inclusive com diferença de maiúsculas e em cadastro simultâneo.
- Os números de uso batem com a contagem direta no banco.
- Lista com 500 usuários de teste responde em até um segundo e pagina corretamente.
- Regressão da fase 2 completa, com cópia e restauração incluindo as tabelas de acesso.

## Commit

`feat(acesso): [126] criar gestão de usuários com suspensão e indicadores de uso`
