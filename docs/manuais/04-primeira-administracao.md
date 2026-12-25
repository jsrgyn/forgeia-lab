# 04 · Primeira administração

Primeira configuração de uma organização no ForgeIA Lab: estrutura (unidade e setores), pessoas, perfis de acesso, responsáveis e regras de permissão. No fim você testa o acesso com um operador e um aprovador diferentes. Conceitos de base: [MANUAL §2 Perfis](../MANUAL.md#2-perfis-papéis-e-permissões) e [MANUAL §3 Estrutura](../MANUAL.md#3-estrutura-unidades-setores-equipes).

Próximos manuais: [05 · Equipe virtual](05-equipe-virtual.md) · [06 · IA e conhecimento](06-ia-conhecimento.md) · [07 · Processos e aprovações](07-processos-aprovacoes.md).

## Como entrar no laboratório

1. Suba o perfil de simulação: `FORGEIA_ENV=simulation sh lab32 up`. Para conferir a saúde: `FORGEIA_ENV=simulation sh lab32 health`. Veja [etapa 54](../ciclo-3/etapa-54.md#guia-de-operação).
2. Abra http://127.0.0.1:4232.
3. No seletor **SIMULAÇÃO · PERFIL LOCAL**, escolha a pessoa (ex.: `Ana · Aurora · Produto`). Não há senha: as identidades são fictícias.
4. O menu do portal mostra **Visão geral, Demandas, Minha fila, Agentes, Conhecimento, Versões, Suporte, Processos, Operação, Administração**.
5. Em **Administração**, os módulos aparecem como botões. Todo módulo tem **Atualizar módulo** e, no rodapé, **Auditoria** (últimas 30 alterações do módulo).

## Situação

| Função pedida | Situação | Observação |
|---|---|---|
| Criar organização | **Ausente** | A simulação traz duas fábricas de exemplo. O servidor já cria outras pela operação interna `create_factory` ([people.py](../../apps/api/people.py)); ainda não há tela |
| Criar fábrica | **Real e testado** (alternativa) | Administração → **Nova unidade** (modelo *Fábrica de Software*) ou **Fábrica de Software → Criar simulação no Designer**. Ver [07](07-processos-aprovacoes.md) |
| Fuso horário | **Ausente como configuração** | Fixo em `America/Sao_Paulo` (`apps/web/metrics.mjs`) |
| Criar usuários | **Ausente na tela** | Pessoas e vínculos ficam no banco. Pela tela só é possível bloquear, desbloquear, revogar sessão, gerar convite e trocar papel |
| Perfis (papéis de acesso) | **Real e testado** | `tests/ciclo14.py`, `tests/tela14.mjs` (pilha ciclo, porta 4175) |
| Grupos | **Ausente** | Mais próximo: papel (Leitor, Operador…) como sujeito de regra, e **Equipe** na Estrutura |
| Responsáveis | **Real e testado** | Campo **Responsável** em cada item da Estrutura e vínculos com vigência (`tests/tela-ciclo.mjs 13`) |
| Permissões (regras Permitir/Negar) | **Real e testado** | Matriz de acesso em Pessoas e acesso |
| Setores Requisitos, Técnico, QA, Implantação, Suporte | **Real** (já semeados) | Criados automaticamente sob *Unidade padrão* (`apps/api/structure.py`) |
| Teste com operador e aprovador distintos | **Real e testado** | Lia (Operador) e Davi (Aprovador) em Aurora |

Os testes 13–30 rodaram na pilha `ciclo` (porta 4175, `sh tests/regressao30.sh`, 46/46 em 17/12/2026). O mesmo código roda em 4232 com `FORGEIA_ENSAIO=ciclo`, mas o [ensaio geral 54](../ciclo-3/etapa-54.md) não reexecutou especificamente estas telas.

## Quem pode o quê (semente do laboratório)

Perfis e ações vêm de `apps/api/access.py`:

| Perfil | Ações próprias | Herda de |
|---|---|---|
| Leitor | Ler | — |
| Auditor | Exportar, Ver custo | Leitor |
| Operador | Editar, Executar, Usar conexão | Leitor |
| Gestor | Editar skill, Gerenciar modelo, Autorizar ferramenta | Operador |
| Aprovador | Aprovar entrega | Leitor |
| Administrador | Acesso, Estrutura | Leitor |

| Organização | Pessoa · função | Setor de acesso | Perfis iniciais |
|---|---|---|---|
| Aurora | Ana · Produto | Requisitos | Operador, Auditor, Administrador, Gestor |
| Aurora | Lia · Autoria | Técnico | Operador, Auditor |
| Aurora | Rui · Engenharia | Técnico | Operador, Auditor |
| Aurora | Carla · QA | QA | Operador, Auditor |
| Aurora | Davi · Operações | Implantação | Operador, Auditor, Aprovador |
| Boreal | Bia, Eva, Bruno, Ivo, Teo | mesmas regras | Bia é a administradora; Teo é o aprovador |

Regras fixas no servidor: **Aprovar entrega** só vale para quem tem função Operações; **Acesso** só para Administrador; Exportar, Acesso e Aprovar entrega exigem classificação **Restrita**; uma negação prevalece sobre permissões herdadas; ninguém altera o próprio acesso; o último administrador não pode ser removido (409 `Último administrador`). O setor **Suporte** existe na estrutura, mas nenhuma pessoa tem Suporte como setor de acesso.

---

## Função 1 · Conferir organização e unidade

- **Pré-requisitos:** simulação no ar.
- **Perfil e permissão:** qualquer pessoa lê; editar exige **Estrutura** (Administrador: Ana em Aurora, Bia em Boreal).
- **Caminho:** Administração → **Estrutura**.
- **Campos:** nenhum (consulta). A árvore mostra `Unidade · Unidade padrão` com os setores `Requisitos`, `Técnico`, `QA`, `Implantação`, `Suporte` e o `Projeto · Aurora`.
- **Exemplo:** Ana em Aurora vê `Setor · QA  Ana`.

1. Escolha **Ana** no seletor.
2. Abra Administração → Estrutura.
3. Use **Buscar estrutura** com `QA` para localizar o setor.
4. Clique no item para ver **Pendências diretas** e os vínculos.

- **Salvar/ativar:** não se aplica.
- **Verificar:** troque para Bia (Boreal) e confirme que a árvore é outra (isolamento por RLS).
- **Logs/auditoria:** rodapé **Auditoria** do módulo.
- **Desfazer:** não se aplica.

## Função 2 · Criar setor, área ou equipe e definir responsável

- **Pré-requisitos:** Função 1.
- **Perfil e permissão:** Administrador (ação **Estrutura**).
- **Caminho:** Administração → Estrutura → **Novo item**.
- **Campos obrigatórios:** **Tipo** (Unidade, Setor, Área, Equipe, Projeto); **Nome**; **Responsável** (pessoa da organização); **Superior** (exceto Unidade). Hierarquia aceita: Setor abaixo de Unidade/Setor; Área abaixo de Setor/Área; Equipe abaixo de Área/Setor; Projeto abaixo de Equipe/Unidade.
- **Exemplo:** Tipo `Equipe`, Nome `Equipe Cadastro`, Responsável `Rui`, Superior `Setor · Técnico`.

1. Como Ana, abra **Novo item**.
2. Escolha o **Tipo**, preencha **Nome**, **Responsável** e **Superior**.
3. Clique **Criar**.
4. Para mudar nome ou responsável depois: selecione o item, ajuste **Nome atual** / **Responsável atual** e clique **Salvar alterações**.
5. Para mudar de lugar: **Prévia de impacto** (mostra descendentes, pendências e vínculos) e depois **Mover** com **Novo superior**.

- **Salvar/ativar:** **Criar** grava imediatamente; não há etapa de ativação.
- **Verificar:** o item aparece na árvore com o responsável ao lado.
- **Logs/auditoria:** **Auditoria** do módulo Estrutura (`create`, `edit`, `move`).
- **Desfazer:** **Arquivar** (confirmação). Exige que não haja descendentes nem vínculos vigentes; com pendências, informe **Destino da transferência** do mesmo tipo.

## Função 3 · Vincular responsáveis, líderes e delegação

- **Pré-requisitos:** item criado (Função 2).
- **Perfil e permissão:** Administrador.
- **Caminho:** Administração → Estrutura → (item) → **Associação ou delegação**.
- **Campos:** **Função** (`Membro`, `Líder`, `Orquestrador`, `Delegação`); **Pessoa** (humana, para Membro/Líder/Orquestrador); **Equipe para delegação** (só Delegação, entre duas Equipes); **Escopo** (texto obrigatório); **Início** (data obrigatória); **Fim** (opcional, ≥ início).
- **Exemplo:** Equipe Cadastro → Função `Líder`, Pessoa `Rui`, Escopo `Revisão de código Clientes`, Início `2027-01-04`, Fim `2027-01-29` (substituição temporária).

1. Selecione o item na árvore.
2. Abra **Associação ou delegação** e preencha os campos.
3. Clique **Vincular**.

- **Verificar:** a linha `Líder · Rui · Revisão de código Clientes · 2027-01-04 até 2027-01-29` aparece no item.
- **Logs/auditoria:** Auditoria do módulo (`link`).
- **Desfazer:** não há botão de remoção de vínculo; use **Fim** para vigência temporária. Agentes virtuais não entram aqui: líder e orquestrador virtuais ficam em [05 · Equipe virtual](05-equipe-virtual.md).

## Função 4 · Perfis de acesso por pessoa

- **Pré-requisitos:** nenhum.
- **Perfil e permissão:** Administrador (ação **Acesso**, classificação Restrita).
- **Caminho:** Administração → **Pessoas e acesso**.
- **Campos:** **Papel** (um dos seis perfis).
- **Exemplo:** dar a Rui somente leitura durante uma auditoria: Papel `Leitor`.

1. Como Ana, abra a linha `Rui · Operador, Auditor · Ativo`.
2. Confira **Acesso efetivo**.
3. Em **Papel**, escolha `Leitor` e clique **Substituir papéis** (confirmação).
4. Use **Revogar sessões** se a pessoa estiver conectada.

- **Atenção:** **Substituir papéis** troca *todos* os papéis por um só. Não é possível devolver dois papéis (ex.: Operador + Auditor) pela tela.
- **Outros botões:** **Bloquear** / **Desbloquear**; **Revogar sessões**; **Gerar convite de uso único (10 min)** (o código aparece uma vez na mensagem e é usado no campo **Convite local** do seletor; não copie para documentos).
- **Verificar:** o resumo da pessoa mostra o novo papel e o novo **Acesso efetivo**.
- **Logs/auditoria:** Auditoria do módulo (`role`, `block`, `unblock`, `revoke`, `invite`).
- **Desfazer:** **Substituir papéis** de novo para `Operador` e acrescente uma regra `Permitir` para `Exportar`/`Ver custo` (Função 5) se precisar repor as ações de Auditor.

## Função 5 · Regras de permissão (Permitir/Negar)

- **Pré-requisitos:** Função 4.
- **Perfil e permissão:** Administrador.
- **Caminho:** Administração → Pessoas e acesso → **Matriz de acesso**.
- **Campos (todos obrigatórios):** **Pessoa ou papel**; **Ação** (todas exceto Acesso); **Unidade** (`*` ou `Unidade padrão`); **Setor** (`*` ou setor das pessoas); **Classificação** (`*`, `Interna`, `Restrita`); **Efeito** (`Negar`, `Permitir`).
- **Exemplo:** Pessoa `Lia`, Ação `Usar conexão`, Unidade `*`, Setor `Técnico`, Classificação `*`, Efeito `Negar`.

1. Preencha os seis campos.
2. Clique **Salvar regra** (confirmação).

- **Verificar:** a regra aparece em texto (`Lia · Usar conexão · * · Técnico · * · Negar`) e some do **Acesso efetivo** de Lia.
- **Logs/auditoria:** Auditoria do módulo (`rule`).
- **Desfazer:** salve a mesma combinação com o efeito oposto (a regra é substituída, não apagada).

## Função 6 · Testar acessos com operador e aprovador distintos

- **Pré-requisitos:** Funções 4–5 sem bloqueios em Lia e Davi.
- **Perfis:** Lia (Operador, Autoria) e Davi (Operador + Aprovador, Operações).

1. Escolha **Lia** → Administração → **Pessoas e acesso**. Esperado: mensagem `Acesso negado` (403).
2. Ainda como Lia → Administração → **Estrutura**: a árvore aparece, mas sem **Novo item** (sem ação Estrutura).
3. Como Lia → **Demandas** → **Nova demanda** fica disponível (Autoria). Veja [07](07-processos-aprovacoes.md).
4. Escolha **Davi** → abra uma demanda em `Autorização de implantação`: o botão **Aprovar** aparece para ele e não para Lia.
5. Como Ana → Pessoas e acesso: confira que o **Acesso efetivo** de Davi contém `Aprovar entrega` e o de Ana não.

- **Verificar:** a separação de funções segue [decisoes.md](../decisoes.md); a própria Ana não aprova entrega.
- **Logs/auditoria:** linha do tempo da demanda (**Linha do tempo e decisões**) e Auditoria de Pessoas e acesso.

## Erros comuns

| Mensagem ou sintoma | Causa | Correção |
|---|---|---|
| `Acesso negado` | Pessoa sem a ação exigida, ou tentando alterar a si mesma | Use Ana/Bia; peça a outro administrador para mudar seu acesso |
| `Atualize o módulo` / `Dados alterados. Atualize a tela.` (409) | Outra pessoa alterou antes | **Atualizar módulo** e repita |
| `Último administrador` (409) | A mudança deixaria a organização sem administrador | Mantenha ao menos um Administrador ativo |
| `Chefia incompatível` / `Destino incompatível` | Tipo não aceito abaixo do superior | Siga a hierarquia da Função 2 |
| `Ciclo de chefia` | Mover um item para dentro de seu descendente | Escolha outro superior |
| `Indique escopo e vigência` | Escopo vazio ou Fim antes do Início | Preencha Escopo e datas coerentes |
| `Delegação exige duas equipes` | Delegação fora de Equipe → Equipe | Use Função Delegação entre duas Equipes |
| `Mova descendentes e encerre vínculos antes de arquivar` | Item com filhos ou vínculos vigentes | Mova filhos e aguarde o Fim dos vínculos |
| `Sessão revogada` (401) | Sessão invalidada por bloqueio, troca de papel ou revogação | Selecione o perfil de novo |

## Como desativar ou desfazer (resumo)

- Estrutura: **Arquivar** (histórico preservado). Não há exclusão.
- Pessoa: **Bloquear** (o acesso efetivo fica vazio) e **Desbloquear** depois.
- Regra: regravar com o efeito oposto.
- Toda alteração fica no diário administrativo (`admin_log`); nada é apagado.

Referências: [etapa 13](../refatoracao/etapa-13.md) · [etapa 14](../refatoracao/etapa-14.md) · [decisoes.md](../decisoes.md) · [MANUAL §18 Solução de problemas](../MANUAL.md#18-solução-de-problemas).
