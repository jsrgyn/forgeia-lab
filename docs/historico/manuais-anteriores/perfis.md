# Perfis e permissões

Para o administrador, que decide quem vê e quem mexe em quê, e para quem recebeu um aviso de falta de acesso.

## Duas perguntas diferentes

- **O que a pessoa abre?** Quem responde é o **perfil**.
- **Em que etapa a pessoa decide?** Quem responde é a **função no processo**: Produto, Autoria, Engenharia, QA ou Operações.

Uma não substitui a outra. Aprovar uma entrega exige um perfil com **Aprovar entrega**, a função **Operações** e não ter escrito o que está em decisão.

## Perfis prontos

| Perfil | Alcance | Pode | Não pode |
|---|---|---|---|
| Administrador | toda a instância | usuários, perfis, fábricas, parâmetros e todos os cadastros | aprovar o que fez |
| Operador | a fábrica | demandas, execuções, filas e ferramentas liberadas | usuários e parâmetros |
| Suporte | a fábrica | atendimento, registros técnicos e encaminhamento | corrigir sozinho ou aprovar entrega |
| Responsável por escritório | escritórios escolhidos | setores, atividades e decisões deles | outros escritórios |
| Responsável por setor | setores escolhidos | agentes, atividades e decisões deles | outros setores |
| Responsável por agentes | agentes escolhidos | ativar, pausar e avaliar esses agentes | outros agentes |
| Curador de conhecimento | a fábrica | documentos, bases, memória e skills | publicar o que escreveu |
| Usuário | a fábrica | abrir pedidos, acompanhar os seus e avaliar | cadastros |
| Monitor da fábrica | a fábrica | ver painéis, agentes e filas | gravar |
| Monitor do escritório | escritórios escolhidos | o mesmo, só no alcance | gravar |
| Auditor | a fábrica | ler registros e exportar a trilha | gravar |

O Administrador só abre os dados de uma fábrica da qual participa.

## Conferir um perfil

1. No topo, clique em **Perfis**. O botão só aparece para administradores.
2. Escolha o perfil na lista. Cada linha da matriz é um recurso; cada coluna, uma ação. As ações que gravam trazem a palavra "grava".
3. Clique em **Ver como este perfil** para ler as páginas e os módulos que ele abre. É só uma prévia: você continua com a sua identidade.

## Criar um perfil próprio

1. Escolha o perfil pronto mais parecido e clique em **Copiar e ajustar**.
2. Dê um nome e clique em **Criar cópia**. Ninguém muda de acesso ainda.
3. Marque e desmarque as ações. Toda ação leva junto a leitura.
4. Clique em **Salvar perfil**.

Os prontos não mudam. O alcance de um perfil próprio só muda enquanto ninguém o usa. Para tirar um perfil da lista, troque o de quem o usa e clique em **Arquivar**. O histórico continua.

Se aparecer "Outra pessoa mudou este perfil", atualize a página e confira antes de salvar.

## Dar perfis a uma pessoa

1. No topo, abra **Usuários**, a ficha da pessoa e a aba **Acesso**.
2. Clique em **Mudar acesso** e marque os perfis de cada fábrica. Quando um deles pede alcance, marque os escritórios, setores ou agentes logo abaixo.
3. Clique em **Salvar acesso**.

A mudança vale na próxima ação da pessoa, sem novo login. Vários perfis se somam, e cada um mantém o próprio alcance. Uma regra **Negar** vence tudo, menos o administrador.

Ninguém muda o próprio acesso. O dono da instância não perde a administração.

## O que o alcance esconde

Quem responde pelo setor A não vê o setor B em nenhum lugar: lista, contagem, busca, exportação, eventos ao vivo, API e MCP.

- **Demanda:** nasce no setor de quem a abriu, se a pessoa tem alcance limitado. Nos outros casos, nasce no projeto padrão. Em **Estrutura**, use **Alocar demanda** para levá-la ao setor certo.
- **Agente:** em **Agentes**, use **Mudar de setor**. Sem setor, só quem vê a fábrica inteira o enxerga. O orquestrador da fábrica inteira pode ser escolhido como chefia por quem cuida de um setor.
- **Execução:** aparece para quem cuida da demanda ou do agente que a executa.

## Quando falta acesso

| Aviso | O que fazer |
|---|---|
| Seu perfil não abre … | Peça o acesso a uma das pessoas citadas no aviso |
| Seu perfil só consulta … | Você pode ler. Para gravar, peça outro perfil |
| Aprovar entrega exige a função Operações | Peça a quem tem essa função |
| Falta uma pessoa com a função … | A equipe é pequena para a regra. Cadastre outra pessoa ou ajuste a função de alguém. Quem escreveu continua sem poder decidir |

## Exportar a trilha

Em **Governança → Trilha de registros**, escolha o período, a pessoa ou o módulo e clique em **Exportar CSV**. O arquivo diz quem fez o quê, onde e quando. O conteúdo de cada registro fica no módulo de origem. Cada arquivo traz até 20 mil registros.
