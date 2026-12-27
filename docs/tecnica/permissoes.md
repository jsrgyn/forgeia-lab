# Permissões

## Ordem de decisão

1. Sessão válida no banco, origem e CSRF. Senha provisória só abre a troca de senha.
2. Fábrica ativa na sessão e vínculo ativo da pessoa com ela. A política do banco esconde as demais, mesmo de quem participa de várias.
3. Perfil: o recurso está aberto e a ação está na matriz. Perfis somam; uma negação explícita vence.
4. Alcance: a consulta só devolve o que está nos escritórios, setores ou agentes da pessoa.
5. Função na etapa: autoria, revisão, Engenharia ou Operações.
6. Independência: quem criou não aprova.
7. Versão e hash do que foi aprovado.

## Matriz única

`matriz.py` guarda recursos, módulos de cada recurso, ações e perfis prontos. Perfis próprios ficam na tabela `profiles`.

| Peça | Onde |
|---|---|
| Conferência na porta | `access.gate`, chamada por `admin.manage`, `catalog.authorize` e `service40.session` |
| Conferência dentro do módulo | `access.check`, que vale para o recurso aberto na porta |
| Menu e botões | `POST /api/profiles/meu` e o campo `can` de cada lista |
| Perfil de cada pessoa | `principals.roles` e `principals.scopes`, por fábrica |
| Administrador | `people.owner` ou `people.admin`, na instância |
| Telas da instância | `usuarios.inside` abre uma fábrica por vez, com `lab.all` e `lab.only`; só vale para administrador ativo |
| Responsável atual | o próprio registro ou, quando ele guarda autoria, a tabela `stewards` |

Quem não tem ação de gravar no recurso roda em transação somente leitura. Uma gravação esquecida em um módulo falha no banco.

O alcance vai para a transação em `lab.reach*`. Políticas restritivas em `nodes`, `assignments`, `agent_nodes`, `demand_events`, `jobs`, `defects`, `live_events`, `agent_facts`, `event_outbox` e `admin_log` filtram toda leitura.

Um módulo novo precisa entrar em `matriz.py`. Uma consulta nova, em `READS` do módulo ou em `admin.CONSULTS`; fora dali, conta como gravação.

## Pessoas

| Situação | Efeito |
|---|---|
| Sem função na fábrica | age conforme o perfil, mas não decide etapa |
| Várias pessoas na mesma função | todas atuam; quem fez não aprova o próprio trabalho, mesmo que mude de função |
| Vínculo encerrado | a sessão cai e a pessoa deixa de decidir; o histórico mantém o nome dela |
| Pessoa suspensa ou inativa | não entra em nenhuma fábrica e sai das listas de escolha |
| Dono | nasce do convite único, cria fábricas e altera situação de pessoas. O banco recusa suspender ou rebaixar o dono e recusa ficar sem dono |

O login faz a única consulta sem fábrica. Ela devolve chave, situação e fábricas ativas da pessoa.

## Agente

O acesso é a interseção entre estado ativo, atribuição, kit, vínculo e autorização do recurso. Persona, nível, nota e texto recuperado nunca ampliam o acesso.

| Ação | Cria | Aprova |
|---|---|---|
| Documento editorial | autoria do projeto | revisão do projeto |
| Consulta SQL | quem tem Editar | outra pessoa da Engenharia |
| Vínculo de conhecimento | quem tem Gerenciar modelo | Operações |
| Conexão Google | quem tem Autorizar ferramenta | outra pessoa com Aprovar entrega |
| OCR | quem tem Usar conexão | outra pessoa com Aprovar entrega |

## Etapas 87–118

| Ação | Quem faz | Quem decide |
|---|---|---|
| Mudança de persona | qualquer pessoa autorizada | outra pessoa, com evidência dos especialistas |
| Pacote de software | Engenharia | QA |
| Publicar pipeline | Autoria ou Engenharia | QA |
| Plano de infraestrutura | Engenharia | Operações |
| Publicação e canário | Engenharia prepara | Operações |
| Fornecedor e termos | qualquer pessoa propõe | Produto |
| Prompt | Autoria | revisão, avaliação e depois promoção |
| Suíte de avaliação | QA | outra pessoa |
| Correção proposta pelo N3 | N3 | outra pessoa; execução fora do ForgeIA |
| Plano de impacto no ERP | Autoria | Engenharia |
| Agente externo | Engenharia ou Operações cadastra | Produto ou Operações |
| Política de autonomia | qualquer pessoa propõe | outra pessoa |
| Retomar depois da parada | — | pessoa diferente de quem parou |

### Ordem para um agente agir

1. Não há parada ativa para projeto, setor, agente, fornecedor ou ferramenta.
2. A persona tem a ferramenta concedida neste ambiente.
3. A política mais restritiva permite. Sem política, ele só observa.
4. O limite diário e o orçamento têm saldo.
5. Se houver saída de dados, o fornecedor está aprovado para a finalidade e a classe.
6. Tudo é conferido de novo na hora do efeito.

Produção, orçamento, fornecedor e acesso ao servidor nunca são de agente.

## O que a transferência não leva

Segredos, aliases, liberações, vínculos, tokens e resultados. O destino confere a assinatura antes de ler o conteúdo e recria o índice.
