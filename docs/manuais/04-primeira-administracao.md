# 04 · Primeira administração

Primeira configuração de uma organização no ForgeIA Lab: estrutura (unidade e setores), pessoas, perfis de acesso, responsáveis e regras de permissão. No fim você testa o acesso com um operador e um aprovador diferentes. Conceitos de base: [MANUAL §2 Perfis](../MANUAL.md#2-perfis-papéis-e-permissões) e [MANUAL §3 Estrutura](../MANUAL.md#3-estrutura-unidades-setores-equipes).

Próximos manuais: [05 · Equipe virtual](05-equipe-virtual.md) · [06 · IA e conhecimento](06-ia-conhecimento.md) · [07 · Processos e aprovações](07-processos-aprovacoes.md).

## Como entrar no laboratório

1. Suba o perfil de simulação: `FORGEIA_ENV=simulation sh lab32 up`. Para conferir a saúde: `FORGEIA_ENV=simulation sh lab32 health`. Veja [etapa 54](../ciclo-3/etapa-54.md#guia-de-operação).
2. Abra http://127.0.0.1:4232.
3. No seletor **SIMULAÇÃO · PERFIL LOCAL**, escolha a pessoa (ex.: `Ana · Aurora · Produto`). Não há senha: as identidades são fictícias.
4. O menu lateral mostra as categorias que o perfil abre. Clique em uma para ver as telas dela, ou escreva o que procura em **O que você quer fazer?**, no topo.
5. As telas de cadastro têm lista, registro e aba **Histórico**; veja [Navegação](navegacao.md#listas-e-registros). As outras têm **Atualizar módulo** e, no fim, **Auditoria** com as últimas 30 alterações.

## Situação

| Função pedida | Situação | Observação |
|---|---|---|
| Criar organização | **Ausente** | A simulação traz duas fábricas de exemplo. O servidor já cria outras. O dono cria a primeira na tela de boas-vindas ([Entrada](acesso.md)) |
| Criar fábrica | **Real e testado** (alternativa) | **Cadastros da fábrica → Fábrica, escritórios e setores → aba Nova unidade** (modelo *Fábrica de Software*) ou **Fábrica de Software → Criar simulação no Designer**. Ver [07](07-processos-aprovacoes.md) |
| Fuso horário | **Ausente como configuração** | Fixo em `America/Sao_Paulo` (`apps/web/metrics.mjs`) |
| Criar usuários | **Ausente na tela** | Pessoas e vínculos ficam no banco. Pela tela só é possível bloquear, desbloquear, revogar sessão e trocar perfis |
| Perfis | **Real e testado** | [Perfis e permissões](perfis.md) |
| Grupos | **Ausente** | Mais próximo: um perfil próprio, dado a várias pessoas, e **Equipe** na Estrutura |
| Responsáveis | **Real e testado** | Campo **Responsável** em cada item da Estrutura e vínculos com vigência (`tests/tela-ciclo.mjs 13`) |
| Permissões (regras Permitir/Negar) | **Real e testado** | Regras adicionais em Pessoas e acesso |
| Setores Requisitos, Técnico, QA, Implantação, Suporte | **Real** (já semeados) | Criados automaticamente sob *Unidade padrão* (`apps/api/structure.py`) |
| Teste com operador e aprovador distintos | **Real e testado** | Lia e Davi em Aurora |

Os testes 13–30 rodaram na pilha `ciclo` (porta 4175, `sh tests/regressao30.sh`, 46/46 em 17/12/2026). O mesmo código roda em 4232 com `FORGEIA_ENSAIO=ciclo`, mas o [ensaio geral 54](../ciclo-3/etapa-54.md) não reexecutou especificamente estas telas.

## Quem pode o quê

Os perfis e o que cada um abre estão em [Perfis e permissões](perfis.md). As pessoas de exemplo da simulação têm acesso amplo, para os ensaios:

| Fábrica | Pessoa · função | Acesso |
|---|---|---|
| Aurora | Ana · Produto | Administrador |
| Aurora | Lia · Autoria, Rui · Engenharia, Carla · QA | Acesso anterior de Operador e Auditor |
| Aurora | Davi · Operações | O mesmo, mais aprovar entrega |
| Boreal | Bia; Eva, Bruno e Ivo; Teo | As mesmas regras: Bia administra e Teo aprova |

Regras fixas no servidor: **Aprovar entrega** só vale para quem tem função Operações; usuários e perfis são só do Administrador; uma negação prevalece sobre o que os perfis permitem; ninguém altera o próprio acesso; o dono da instância não é bloqueado nem rebaixado. O setor **Suporte** existe na estrutura, mas nenhuma pessoa tem Suporte como setor de acesso.

---

## Função 1 · Conferir organização e unidade

- **Pré-requisitos:** simulação no ar.
- **Perfil e permissão:** qualquer pessoa lê; editar exige **Estrutura** (Administrador: Ana em Aurora, Bia em Boreal).
- **Caminho:** **Cadastros da fábrica → Fábrica, escritórios e setores → aba Estrutura**.
- **Campos:** nenhum (consulta). A lista mostra nome, tipo, onde fica, responsável e demandas abertas.
- **Exemplo:** Ana em Aurora vê o setor `QA`, que fica em `Unidade padrão`, com Ana como responsável.

1. Escolha **Ana** no seletor.
2. Abra Cadastros da fábrica → Fábrica, escritórios e setores → aba Estrutura.
3. Em **Buscar por nome**, escreva `QA`. Os filtros separam por tipo, responsável e situação.
4. Clique no nome para abrir o registro. A aba **Vínculos** mostra quem cuida dele, o que fica abaixo e as demandas abertas.

- **Salvar/ativar:** não se aplica.
- **Verificar:** troque para Bia (Boreal) e confirme que a lista é outra (isolamento por RLS).
- **Logs/auditoria:** aba **Histórico** de cada registro.
- **Desfazer:** não se aplica.

## Função 2 · Criar setor, área ou equipe e definir responsável

- **Pré-requisitos:** Função 1.
- **Perfil e permissão:** Administrador (ação **Estrutura**).
- **Caminho:** Cadastros da fábrica → Fábrica, escritórios e setores → aba Estrutura → **Novo lugar**.
- **Campos obrigatórios:** **Tipo** (Unidade, Setor, Área, Equipe, Projeto); **Nome**; **Fica em** (exceto Unidade); **Responsável** (pessoa da organização). O que cabe em cada lugar: Setor em Unidade ou Setor; Área em Setor ou Área; Equipe em Área ou Setor; Projeto em Equipe ou Unidade.
- **Exemplo:** Tipo `Equipe`, Nome `Equipe Cadastro`, Fica em `Técnico`, Responsável `Rui`.

1. Como Ana, clique em **Novo lugar**.
2. Escolha o **Tipo** e preencha os outros campos. **Fica em** só oferece os lugares que aceitam aquele tipo.
3. Clique em **Criar**.
4. Para mudar nome ou responsável, abra o registro, ajuste os campos e clique em **Salvar alterações**.
5. Para mudar de lugar, clique em **Mudar de lugar**. A janela mostra o que vai junto antes de confirmar.
6. Para criar outro parecido, clique em **Duplicar**.

- **Salvar/ativar:** **Criar** grava na hora; não há etapa de ativação.
- **Verificar:** o registro abre com a situação `Ativo` e aparece na lista.
- **Logs/auditoria:** aba **Histórico** do registro.
- **Desfazer:** **Inativar**. Mude antes o que está abaixo dele. Se houver demandas abertas, escolha para onde elas vão, em um lugar do mesmo tipo. **Reativar** devolve o lugar às listas de escolha; as demandas que saíram não voltam.

## Função 3 · Vincular responsáveis, líderes e delegação

- **Pré-requisitos:** item criado (Função 2).
- **Perfil e permissão:** Administrador.
- **Caminho:** Cadastros da fábrica → Fábrica, escritórios e setores → aba Estrutura → (registro) → aba **Vínculos** → **Incluir vínculo**.
- **Campos:** **Papel** (`Membro`, `Líder`, `Orquestrador`, `Delegação`); **Pessoa** (humana, para Membro/Líder/Orquestrador); **Equipe que recebe** (só Delegação, entre duas Equipes); **Assunto de que cuida** (obrigatório); **Início** (data obrigatória); **Fim** (opcional, ≥ início).
- **Exemplo:** Equipe Cadastro → Papel `Líder`, Pessoa `Rui`, Assunto `Revisão de código Clientes`, Início `2027-01-04`, Fim `2027-01-29` (substituição temporária).

1. Abra o registro e a aba **Vínculos**.
2. Clique em **Incluir vínculo** e preencha os campos.
3. Clique em **Incluir**.

- **Verificar:** o vínculo aparece na aba, com a pessoa, o assunto e o período.
- **Logs/auditoria:** aba **Histórico**.
- **Desfazer:** não há botão de remoção de vínculo; use **Fim** para vigência temporária. Agentes virtuais não entram aqui: líder e orquestrador virtuais ficam em [05 · Equipe virtual](05-equipe-virtual.md).

## Função 4 · Perfis de acesso por pessoa

Siga [Usuários](usuarios.md). A ficha reúne perfis, administração da instância, suspensão, senha e sessões. A aba **Histórico** guarda quem mudou. Em **Cadastros da fábrica → Perfis e permissões → aba Exceções da fábrica** ficam o acesso efetivo de cada pessoa nesta fábrica e as regras adicionais.

## Função 5 · Regras de permissão (Permitir/Negar)

- **Pré-requisitos:** Função 4.
- **Perfil e permissão:** Administrador.
- **Caminho:** Cadastros da fábrica → Perfis e permissões → aba Exceções da fábrica → **Regras adicionais**.
- **Campos (todos obrigatórios):** **Pessoa ou perfil**; **Ação** (todas exceto Acesso); **Unidade** (`*` ou `Unidade padrão`); **Setor** (`*` ou setor das pessoas); **Classificação** (`*`, `Interna`, `Restrita`); **Efeito** (`Negar`, `Permitir`).
- **Exemplo:** Pessoa `Lia`, Ação `Usar conexão`, Unidade `*`, Setor `Técnico`, Classificação `*`, Efeito `Negar`.

1. Preencha os seis campos.
2. Clique **Salvar regra** (confirmação).

- **Verificar:** a regra aparece em texto (`Lia · Usar conexão · * · Técnico · * · Negar`) e some do **Acesso efetivo** de Lia.
- **Logs/auditoria:** Auditoria do módulo (`rule`).
- **Desfazer:** salve a mesma combinação com o efeito oposto (a regra é substituída, não apagada).

## Função 6 · Testar acessos com operador e aprovador distintos

- **Pré-requisitos:** Funções 4–5 sem bloqueios em Lia e Davi.
- **Pessoas:** Lia (Autoria) e Davi (Operações).

1. Escolha **Lia** e abra **Cadastros da fábrica**. Esperado: **Pessoas e acesso** não aparece no menu. A chamada direta é recusada (403).
2. Ainda como Lia → **Cadastros da fábrica → Fábrica, escritórios e setores → aba Estrutura**: a lista aparece, mas sem **Novo lugar** (sem ação Estrutura).
3. Como Lia → **Demandas** → **Nova demanda** fica disponível (Autoria). Veja [07](07-processos-aprovacoes.md).
4. Escolha **Davi** → abra uma demanda em `Autorização de implantação`: o botão **Aprovar** aparece para ele e não para Lia.
5. Como Ana → Pessoas e acesso: confira que o **Acesso efetivo** de Davi contém `Aprovar entrega` e o de Ana não.

- **Verificar:** a separação de funções segue [decisoes.md](../decisoes.md); a própria Ana não aprova entrega.
- **Logs/auditoria:** linha do tempo da demanda (**Linha do tempo e decisões**) e Auditoria de Pessoas e acesso.

## Erros comuns

| Mensagem ou sintoma | Causa | Correção |
|---|---|---|
| `Seu perfil não abre …` ou `Seu perfil só consulta …` | O perfil não inclui a ação | Peça a quem o aviso indica |
| `Ninguém muda o próprio acesso` | Você tentou alterar a si mesmo | Peça a outro administrador |
| `Atualize o módulo` / `Dados alterados. Atualize a tela.` (409) | Outra pessoa alterou antes | **Atualizar módulo** e repita |
| `O dono da instância não pode ser bloqueado nem rebaixado` (409) | O dono garante que sempre haja um administrador | Passe a propriedade antes, em Minha conta |
| `Chefia incompatível` / `Destino incompatível` | Tipo não aceito abaixo do superior | Siga a hierarquia da Função 2 |
| `Ciclo de chefia` | Mover um item para dentro de seu descendente | Escolha outro superior |
| `Indique escopo e vigência` | Escopo vazio ou Fim antes do Início | Preencha Escopo e datas coerentes |
| `Delegação exige duas equipes` | Delegação fora de Equipe → Equipe | Use Função Delegação entre duas Equipes |
| `Mova descendentes e encerre vínculos antes de arquivar` | Item com filhos ou vínculos vigentes | Mova filhos e aguarde o Fim dos vínculos |
| `Sessão revogada` (401) | Sessão invalidada por bloqueio ou revogação | Selecione o perfil de novo |

## Como desativar ou desfazer (resumo)

- Estrutura: **Inativar** (o histórico continua) e **Reativar**. Não há exclusão.
- Pessoa: **Bloquear** (o acesso efetivo fica vazio) e **Desbloquear** depois.
- Regra: regravar com o efeito oposto.
- Toda alteração fica no diário administrativo (`admin_log`); nada é apagado.

Referências: [etapa 13](../refatoracao/etapa-13.md) · [etapa 14](../refatoracao/etapa-14.md) · [decisoes.md](../decisoes.md) · [MANUAL §18 Solução de problemas](../MANUAL.md#18-solução-de-problemas).
