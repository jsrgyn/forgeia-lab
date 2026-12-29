# Permissões

Três coisas diferentes definem o que uma pessoa pode fazer.

| Peça | Responde | Exemplo |
|---|---|---|
| Perfil | Que telas a pessoa abre e que ações ela tem | Operador |
| Função | Que etapa a pessoa decide em uma demanda ou revisão | QA |
| Responsável | Por qual item a pessoa responde | responsável por um setor |

O que cada perfil faz no dia a dia está nos [guias por papel](../manuais/README.md). O cadastro está em [Perfis e permissões](../manuais/cadastros/perfis.md) e em [Usuários](../manuais/cadastros/usuarios.md).

## Ordem de decisão

1. Sessão válida no banco, origem do pedido e cabeçalho contra falsificação. Com senha provisória, só a troca de senha funciona.
2. Fábrica ativa na sessão e vínculo ativo da pessoa com ela. O banco esconde as demais fábricas.
3. Perfil: o recurso está aberto e a ação está marcada. Perfis somam. Uma negação explícita vence.
4. Alcance: a consulta só devolve o que está nos escritórios, setores ou agentes da pessoa.
5. Função: Produto, Autoria, Engenharia, QA ou Operações.
6. Independência: quem criou não aprova.
7. Versão e hash do que está sendo decidido.

## Recursos e ações

Os recursos são: Pedidos, Demandas e execuções, Painéis, Agentes, Conhecimento, Atendimento, Ferramentas e integrações, Qualidade e entrega, Estrutura, Registros e trilhas, Parâmetros da fábrica, e Usuários e perfis.

| Tipo | Ações |
|---|---|
| Leitura | Ler, Exportar, Ver custo |
| Gravação | Editar, Executar, Usar conexão, Editar skill, Gerenciar modelo, Autorizar ferramenta, Aprovar entrega, Estrutura, Acesso |

- Aprovar entrega costuma exigir também a função Operações.
- Acesso só vale para administrador.
- Ninguém muda o próprio acesso.
- Os perfis prontos não são editados. Para mudar, copie.
- Alguns módulos pedem mais do que Ler para abrir. A lista é `OPENS`, em [matriz.py](../../apps/api/matriz.py). Recuperação e Execução durável, por exemplo, pedem Aprovar entrega e a função Operações.

## Onde cada peça é conferida

| Peça | Onde |
|---|---|
| Recursos, ações e perfis prontos | `matriz.py` |
| Perfis próprios | tabela `profiles` |
| Conferência na porta | `access.gate`, chamada por `admin.manage`, `catalog.authorize` e `service40.session` |
| Conferência dentro do módulo | `access.check`, sobre o recurso aberto na porta |
| Menu e botões | `POST /api/profiles/meu` e o campo `can` de cada lista |
| Perfil de cada pessoa | `principals.roles` e `principals.scopes`, por fábrica |
| Administrador | `people.owner` ou `people.admin`, na instância |
| Telas da instância | `usuarios.inside` abre uma fábrica por vez, só para administrador ativo |
| Responsável atual | o próprio registro ou, quando ele guarda autoria, a tabela `stewards` |

Quem não tem ação de gravação no recurso roda em transação somente leitura. Uma gravação esquecida em um módulo falha no banco.

O alcance vai para a transação em `lab.reach*`. Políticas restritivas em `nodes`, `assignments`, `agent_nodes`, `demand_events`, `jobs`, `defects`, `live_events`, `agent_facts`, `event_outbox` e `admin_log` filtram toda leitura.

Para acrescentar um módulo, inclua-o em `matriz.py`. Para acrescentar uma consulta, inclua-a em `READS` do módulo ou em `admin.CONSULTS`. Fora dali, ela conta como gravação.

## Pessoas

| Situação | Efeito |
|---|---|
| Sem função na fábrica | age conforme o perfil, mas não decide etapa |
| Várias pessoas na mesma função | todas atuam. Quem fez não aprova o próprio trabalho, mesmo que mude de função |
| Vínculo encerrado | a sessão cai e a pessoa deixa de decidir. O histórico mantém o nome dela |
| Pessoa suspensa ou inativa | não entra em nenhuma fábrica e sai das listas de escolha |
| Pessoa afastada | as responsabilidades passam para a pessoa substituta e voltam no fim do período |
| Dono | nasce do convite único. O banco recusa suspender ou rebaixar o dono e recusa ficar sem dono |

A instância mantém ao menos um administrador ativo.

## Quem propõe e quem decide

Em toda linha, a pessoa que propõe não decide. As funções citadas são as do processo.

| Assunto | Propõe ou prepara | Decide |
|---|---|---|
| Demanda | conforme a [lista de transições](transicoes.md) | conforme a lista |
| Documento editorial | Produto ou Autoria | Engenharia ou QA |
| Consulta SQL | quem tem Editar | Engenharia, QA ou Operações |
| Ferramenta ou habilidade | autoria | Engenharia |
| Vínculo de conhecimento | responsável pela base ou pelo agente, com Gerenciar modelo | quem tem Aprovar entrega, ou Engenharia e QA com Gerenciar modelo |
| Leitura de texto em imagem | quem tem Usar conexão | quem tem Aprovar entrega |
| Conexão Google | quem tem Autorizar ferramenta | quem tem Aprovar entrega |
| Memória | quem registra | outra pessoa |
| Decisão de arquitetura do projeto | quem propõe | Engenharia |
| Persona | quem tem Editar | QA, depois da evidência |
| Prompt | autoria | aprovação por Engenharia, QA ou Produto; promoção por Operações, Produto ou Engenharia |
| Suíte de avaliação | QA | Produto ou Engenharia |
| Pacote de software | integração contínua | QA ou Operações |
| Pipeline | quem tem Editar | Engenharia ou QA |
| Plano de infraestrutura | quem tem Editar | quem tem Aprovar entrega, com a função Operações |
| Publicação | quem tem Executar | quem tem Aprovar entrega; Operações avança, pausa e volta |
| Arquivo produzido | o agente ou quem enviou | responsável pelo setor ou agente, Operações com Aprovar entrega, ou a pessoa chamada para revisar |
| Correção proposta pelo suporte | suporte | Operações ou Produto; a execução é manual e fora da plataforma |
| Mudança de serviço | Operações ou Engenharia | Operações |
| Plano de impacto no ERP | autoria | Engenharia decide; Engenharia ou QA aceita |
| Fornecedor e termos | quem tem Editar | Produto |
| Exceção de segurança | quem pede | QA ou Produto |
| Agente de fora | Engenharia ou Operações | Produto ou Operações |
| Política de autonomia | Produto, Operações ou Engenharia | Produto ou Operações |
| Exceção de autonomia | Produto, Operações, Engenharia ou QA | Produto ou Operações |
| Parada de emergência | Operações ou Produto param na hora | Operações ou Produto retomam, por outra pessoa |
| Versão do catálogo | quem publica | Engenharia ou QA |
| Relatório | quem escreve | QA revisa; Produto ou Operações publica |

O suporte registra, investiga e encaminha. Ele não aplica correção automática.

## O que um agente pode fazer

O acesso do agente é a interseção entre situação ativa, lugar na estrutura, ferramentas, vínculos e autorização de cada recurso. Persona, nível, nota e texto recuperado nunca ampliam o acesso.

Antes de cada ação, nesta ordem:

1. Não há parada ativa para a fábrica, o setor, o agente, o fornecedor ou a ferramenta.
2. O item é do setor do agente, da fábrica inteira ou foi compartilhado com o setor dele, dentro do prazo.
3. A ferramenta está concedida neste ambiente e permitida pela configuração da fábrica, do setor e da equipe.
4. A política mais restritiva permite. Sem política, ele só observa.
5. O limite diário e o orçamento têm saldo.
6. Se houver saída de dados, o fornecedor está aprovado para a finalidade e a classe.
7. Tudo é conferido outra vez na hora do efeito.

Risco alto e dado sensível sempre exigem uma pessoa. Produção, orçamento, fornecedor e acesso ao servidor nunca são de agente.

## O que a transferência não leva

Segredos, apelidos de conexão, liberações, vínculos, credenciais e resultados ficam na fábrica de origem. O destino confere a assinatura antes de ler o conteúdo e refaz o índice. O passo a passo está em [Transferir conhecimento](../manuais/conhecimento/transferencia.md).
