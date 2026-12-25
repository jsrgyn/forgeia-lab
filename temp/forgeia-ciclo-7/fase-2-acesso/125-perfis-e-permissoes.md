# 125 · Perfis e permissões

Fase 2 · Depende de: 124 · Pedido 2

## Objetivo

Cada perfil abre a plataforma com o que precisa e nada além. O administrador entende o que está concedendo antes de salvar.

## Ponto de partida

`access.py` tem seis papéis (Leitor, Auditor, Operador, Gestor, Aprovador e Administrador), onze ações, herança e regras de permitir ou negar por unidade, setor e classificação. Muitos módulos verificam também a função no processo. Aproveite esse núcleo.

## Construir

Perfis prontos, como padrão da plataforma, com alcance obrigatório quando indicado:

| Perfil | Alcance | Pode | Não pode |
|---|---|---|---|
| Administrador | Instância | Usuários, perfis, fábricas, parâmetros e todos os cadastros | Aprovar o que ele mesmo fez |
| Operador | Fábrica | Demandas, execuções, filas e ferramentas liberadas | Usuários e parâmetros |
| Suporte | Fábrica | Atendimento, registros técnicos e encaminhamento | Corrigir automaticamente, aprovar entrega |
| Responsável por escritório | Escritórios escolhidos | Setores, pessoas alocadas, atividades e decisões do escritório | Outros escritórios |
| Responsável por setor | Setores escolhidos | Agentes, atividades e decisões do setor | Outros setores |
| Responsável por agentes | Agentes escolhidos | Cadastro, ativação, pausa e avaliação desses agentes | Outros agentes |
| Curador de conhecimento | Fábrica | Documentos, bases, memória e skills | Publicar o que ele mesmo escreveu |
| Usuário | Fábrica | Abrir pedidos, acompanhar os seus e avaliar entregas a ele destinadas | Cadastros |
| Monitor da fábrica | Fábrica | Ver painéis, agentes e filas | Qualquer gravação |
| Monitor do escritório | Escritórios escolhidos | O mesmo, só no alcance | Qualquer gravação |
| Auditor | Fábrica | Ler registros e exportar trilhas | Qualquer gravação |

1. **Matriz única** no servidor: perfil, ação, tipo de recurso e alcance. A API confere; o menu e os botões derivam da mesma resposta.
2. **Vários perfis por pessoa** são somados. Uma negação explícita vence. O alcance vale para cada perfil.
3. **Função no processo continua separada.** Explique na tela a diferença: perfil abre portas, função decide etapas. Aprovar entrega continua exigindo função Operações e independência da autoria.
4. **Alcance aplicado na consulta**, e não só na tela: listas, contagens, busca, exportação, eventos ao vivo, API pública e MCP.
5. **Migração** dos papéis atuais para os novos, sem ganhar nem perder acesso efetivo na simulação.
6. **Tela de perfis:** matriz legível, somente leitura para os prontos. O administrador copia um perfil e ajusta. "Ver como este perfil" mostra menus e ações resultantes, sem assumir a identidade de ninguém.
7. **Equipe pequena:** quando falta outra pessoa para aprovar, diga qual função falta e leve ao cadastro de usuário. Não relaxe a regra.
8. **Sem acesso:** a tela diz o que falta e quem pode conceder.

## Pronto quando

- Teste gerado pela matriz exercita cada perfil contra cada operação de escrita e compara com o esperado, inclusive por chamada direta à API.
- Responsável pelo setor A não lê, conta, busca, exporta nem recebe evento do setor B.
- Monitores e auditor recebem recusa em todas as gravações.
- Mudar o perfil vale na requisição seguinte, sem novo login.
- O último administrador ativo não pode ser rebaixado nem suspenso.
- O acesso efetivo das pessoas da simulação é igual ao de antes da migração, com exceções explicadas.

## Commit

`feat(acesso): [125] criar perfis com alcance e matriz única de permissões`
