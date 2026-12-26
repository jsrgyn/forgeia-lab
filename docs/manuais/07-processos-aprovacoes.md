# 07 · Processos e aprovações

Como modelar um processo (eventos, fluxo, fila, prioridade, delegação e devolução) e como uma demanda percorre a fábrica de ponta a ponta: revisão de código, reprovação no QA, correção, aprovação, pacote semanal e retorno (rollback) simulado. No fim, a **Agência de Marketing** como segundo negócio configurável. Base: [MANUAL §5](../MANUAL.md#5-demandas-e-aprovações), [§6](../MANUAL.md#6-processos-designer), [§15](../MANUAL.md#15-nova-unidade-segundo-negócio-e-portabilidade), [transicoes.md](../transicoes.md) e [decisoes.md](../decisoes.md).

Antes: [04](04-primeira-administracao.md) · [05](05-equipe-virtual.md) · [06](06-ia-conhecimento.md).

## Situação

| Função | Situação | Evidência / observação |
|---|---|---|
| Demanda de ponta a ponta na fila (Demandas) | **Real e testado** | Matriz de [transicoes.md](../transicoes.md); ensaio 54 exercitou a sequência por módulos, não como transação única ([etapa 54](../ciclo-3/etapa-54.md)) |
| Revisão de código por outra pessoa | **Real** | Servidor recusa aprovação pelo autor da versão |
| Reprovação no QA, correção e reteste por SHA | **Real e testado em 4232** | `tests/tela50.mjs`, [etapa 50](../ciclo-3/etapa-50.md) |
| Pacote semanal (seleção e congelamento) | **Simulado** | "Publicada em laboratório"; nenhuma implantação real nem calendário externo |
| Rollback simulado | **Simulado, testado na pilha ciclo** | `sh fixtures/lab28 ensaio` ([etapa 28](../refatoracao/etapa-28.md)); em 4232 não confirmado |
| Designer: evento, fluxo, fila, prioridade, devolução | **Real e testado** | `tests/tela23.mjs` (pilha ciclo 4175) |
| Delegação | **Real** | Estrutura (equipe → equipe) e Coordenação (**Delegar**) |
| Agência de Marketing | **Real e testado** | `tests/tela30.mjs` (4175) e `tests/ensaio54.py` (4232, transação desfeita) |

## Papéis da fila (por organização)

| Função | Aurora | Boreal | Ações típicas |
|---|---|---|---|
| Autoria | Lia | Eva | Cadastrar, Especificar, Planejar, Programar, Integrar, Documentar, Editar, Retomar |
| Produto | Ana | Bia | Aprovar especificação, Devolver, Rejeitar, Cancelar |
| Engenharia | Rui | Bruno | Aprovar plano e revisão de código, Devolver, Rejeitar |
| QA | Carla | Ivo | Aprovar QA, Validar, Aprovar validação final, Devolver |
| Operações | Davi | Teo | Congelar, Aprovar implantação, Falhar, Ativar seleção |

Só aparecem os botões da sua função no estado atual. Ninguém aprova a própria versão.

---

## Função 1 · Demanda de ponta a ponta

- **Pré-requisitos:** simulação em http://127.0.0.1:4232; acessos conferidos ([04](04-primeira-administracao.md)).
- **Caminho:** **Demandas** (lista e detalhe). **Minhas atividades** mostra só o que espera você.
- **Campos ao cadastrar/editar:** **Código** (`D` + 2 a 6 dígitos, já sugerido), **Problema**, **Objetivo**, **Quem usa**, **Passo a passo**, **Regras** (opcional; sem regra a demanda fica `Bloqueada`), **Referências**, **Prioridade** (`Alta`, `Média`, `Baixa`), **Responsável** (descritivo, não dá permissão), **Depende de** (opcional, ex.: `D01, D02`). Em toda decisão: **Motivo** e **Evidência**.
- **Exemplo:** Código `D105`, Problema `Busca de clientes não filtra inativos`, Objetivo `Filtrar por situação`, Quem usa `Atendimento`, Passo a passo `Clientes > Buscar`, Regras `Ativo, Inativo e Todos`, Referências `DNA módulo Clientes`, Prioridade `Média`, Responsável `Lia`.

| # | Pessoa | Estado de origem | Botão | Destino |
|---|---|---|---|---|
| 1 | Lia | — | **Nova demanda** → **Criar demanda** | Análise |
| 2 | Lia | Análise | **Especificar** | Especificação em revisão |
| 3 | Ana | Especificação em revisão | **Aprovar** | Viabilidade |
| 4 | Lia | Viabilidade | **Planejar** | Plano em revisão |
| 5 | Rui | Plano em revisão | **Aprovar** | Desenvolvimento |
| 6 | Lia | Desenvolvimento | **Programar** | Revisão de código |
| 7 | Rui | Revisão de código | **Aprovar** (Função 2) | Integração |
| 8 | Lia | Integração | **Integrar** | QA |
| 9 | Carla | QA | **Aprovar** (ou Função 3) | Documentação |
| 10 | Lia | Documentação | **Documentar** | Elegível |
| 11 | Davi | Elegível | **Congelar** (Função 4) | Versão congelada |
| 12 | Carla | Versão congelada | **Validar** | Validação final |
| 13 | Carla | Validação final | **Aprovar** | Autorização de implantação |
| 14 | Davi | Autorização de implantação | **Aprovar** | Publicada em laboratório |

Em cada passo: troque a pessoa no seletor, abra a demanda, clique o botão, preencha **Motivo** e **Evidência**, leia o que a decisão muda e clique em **Confirmar · …**.

Durante o fluxo, a aba **Trabalhos dos agentes → Solicitar · Analista/Programador/QA…** gera sugestões dos agentes ([05](05-equipe-virtual.md#função-4--distribuição-automática-e-fila)); elas nunca movem a demanda.

- **Verificar:** título `D105 · problema`, versão e situação; abas **Andamento** e **Comparar versões**.
- **Logs/auditoria:** aba **Andamento** (versão examinada, motivo, prova e decisões que perderam a validade); **Fábrica ao vivo → aba Eventos** (eventos em tempo real); **Painel** (quadro por setor).
- **Desfazer:** **Devolver** (correção), **Rejeitar** ou **Cancelar** (encerram). Não há exclusão.

## Função 2 · Revisão de código

- **Perfil:** Engenharia (Rui), diferente de quem programou.
1. Rui abre a demanda em `Revisão de código` e lê **Commits e implementação** e **Testes**. Diffs do programador simulado ficam em **Engenharia → Código e tecnologias → aba Agente de código** (somente leitura).
2. Aprovado: **Aprovar** com Evidência `Revisão independente sem pendências`.
3. Com problema: **Devolver** com Motivo `Faltou teste para Inativo`. A demanda vai a `Devolvida` e as aprovações posteriores ao ponto de retorno perdem validade.

## Função 3 · Reprovação no QA, correção e reaprovação

**Na fila:**
1. Carla, em `QA`: **Devolver** com Motivo `Filtro Todos omite C002`.
2. Lia: **Retomar** (Evidência `Correção no SHA …`) ou **Editar** a ficha. A demanda volta a `Análise` e o fluxo recomeça do passo 2 da Função 1, com nova versão.

**Com evidências por SHA** (**Qualidade → Qualidade e evidências → aba Casos e provas**, [etapa 50](../ciclo-3/etapa-50.md)):
1. Carla: **Nome do caso**, **Requisito (demanda)** `D105`, **Tipo** `API` → **Salvar caso**.
2. Carla: **Arquivo** (resultado de `sh qa50 api v1`), **Formato** `Runner isolado (JSON)` → **Importar resultado**. Uma falha abre defeito `Aberto`.
3. Lia: **SHA da correção** → **Marcar corrigido**.
4. Carla: importa o resultado da versão corrigida, escolhe **Execução do reteste** → **Registrar reteste** (defeito `Fechado`).
5. Com evidência completa, Carla: **Aprovar como QA humano** em **Liberação por SHA**. Quem marcou a correção não pode aprovar.

## Função 4 · Pacote semanal

- **Perfil:** Operações (Davi); validação por QA (Carla).
- **Caminho:** **Demandas → aba Versões**.
1. Davi: em **Seleção por organização**, **Motivo da alteração** → **Ativar seleção**. A lista passa a mostrar só elegíveis para congelamento.
2. Davi: abrir cada demanda `Elegível` → **Congelar** (Evidência: identificador da versão).
3. Carla: **Validar** e **Aprovar**; Davi: **Aprovar** a implantação (janela semanal simulada).
- **Regra:** só a versão aprovada por QA entra; perdeu a janela, aguarde a próxima ([decisoes.md](../decisoes.md)).
- **Desfazer:** **Desativar seleção** (volta à lista anterior); **Devolver** em `Autorização de implantação`.

## Função 5 · Rollback simulado

- **Na fila:** Davi pode **Falhar** (vai a `Falha`); Lia **Retomar** depois da correção. Não há reversão de uma demanda já `Publicada em laboratório`; registre **Registrar defeito** em **Chamados → aba Defeitos** ou na própria demanda e abra nova demanda.
- **Release com retorno ao digest anterior:** o ensaio `sh fixtures/lab28 ensaio` (comando do operador, pilha ciclo) gera evidências de janela, QA, autorização e **Retorno ao pacote** exibidas em **Processos e projetos → Modelos de processo → aba Fábrica de software** → *Janela e suporte · ensaios isolados*. O Suporte propõe correção e não a aplica.

## Função 6 · Modelar processo no Designer

- **Perfil:** Ana para simular, publicar e ativar (**Gerenciar modelo**); qualquer Operador para iniciar e decidir (**Editar**).
- **Caminho:** **Processos**.

| Campo | Significado |
|---|---|
| Código da etapa | ID curto (`a-z 0-9 _ -`) |
| Tipo de etapa | Triagem, Distribuir, Evento, Junção, Decisão, Especificação, Viabilidade, Plano, Código, Revisão técnica, QA, Documentação, Implantação, Autorizar suporte, Correção |
| Depende de | Códigos anteriores separados por vírgula (vazio = início; duas dependências = junção) |
| Responsável / Substituto | Pessoas; portas exigem a função certa (Especificação→Produto, Plano e Revisão técnica→Engenharia, QA→QA, Implantação→Operações) |
| Liberação | `Humano`; `Líder`/`Orquestrador` só em Triagem/Distribuir de risco Baixo |
| Risco | `Baixo` / `Alto` |
| Calendário, Prazo em horas | `Úteis` ou `Corridos`; 1–720 h (padrão 24) |
| Prioridade, Prioridade mínima | 1–5; define a ordem na fila de etapas prontas |
| Quórum | 1 ou 2 (2 exige Substituto) |
| Limite de devoluções | 0–3 |
| Fila, Evento, Documentos, Memória | Rótulos da etapa (padrão `Principal`, `Entrada`, `DNA`, `Textual`) |
| ID da política / skill / ferramenta | Vínculos com [06](06-ia-conhecimento.md); a skill precisa estar Ativa |

**Exemplo:** `triagem` (Triagem, Ana, Liberação Líder, Risco Baixo) → `analise` (Evento, Lia, Depende de `triagem`) → `aceite` (Decisão, Ana, Depende de `analise`, Limite de devoluções 2).

1. Para cada etapa: preencher e **Adicionar etapa** (clique na etapa para **Salvar etapa**). **Ver lista** alterna a visão.
2. **Nome do processo** → **Simular processo** (cria `vN · Simulado` com as ondas).
3. **Publicar** → **Ativar** → **Iniciar** com **Entrega** (texto da entrega).
4. Na instância `Aberta`, o responsável de cada etapa pronta usa **Aprovar** (ou **Distribuir**), **Devolver**, **Rejeitar** ou **Escalonar** (só após o prazo), sempre com **Evidência ou motivo**.
5. O autor da instância pode **Alterar entrega** (zera votos) ou **Cancelar**.

- **Delegação:** substituto na etapa; entre equipes em Estrutura (Função `Delegação`, [04](04-primeira-administracao.md#função-3--vincular-responsáveis-líderes-e-delegação)); entre agentes em Coordenação (**Delegar**).
- **Logs/auditoria:** histórico da instância (pessoa, etapa, operação, evidência) e **Auditoria** do Designer.
- **Desfazer:** **Devolver**, **Rejeitar** ou **Cancelar**; nova versão em vez de editar a publicada.

## Função 7 · Agência de Marketing (segundo negócio)

- **Pré-requisitos:** nenhuma unidade *Agência de Marketing* ativa na organização.
- **Perfil e permissão:** **Estrutura** + **Gerenciar modelo** (Bia em Boreal; Ana em Aurora). Eva recebe 403.
- **Caminho:** **Cadastros da fábrica → Fábrica, escritórios e setores → aba Nova unidade**.
- **Campos:** **Modelo de unidade** (`Fábrica de Software` ou `Agência de Marketing`); **Arquivo JSON** ou **Configuração declarativa** (não altere: qualquer mudança dá `Configuração incompatível`).

Modelo de 5 etapas (papel → pessoa em Boreal):

| Etapa | Tipo | Papel | Liberação |
|---|---|---|---|
| Briefing | Triagem | Produto → Bia | Líder |
| Conteúdo | Evento | Autoria → Eva | Humano |
| Design | Distribuir | Engenharia → Bruno | Orquestrador |
| Revisão | Decisão | QA → Ivo | Humano |
| Aprovação final | Decisão | Produto → Bia | Humano |

1. Bia: **Modelo de unidade** `Agência de Marketing`; opcional **Exportar modelo v1** (sem pessoas, IDs ou segredos).
2. **Conferir prévia**: mostra `Agência de Marketing · 5 etapas` e o mapeamento `Produto → Bia`, `Autoria → Eva`…
3. **Importar unidade** e confirme "Criar unidade e simulação local?".
4. Verifique em **Unidades cadastradas** `Agência de Marketing · Ativa`; em **Estrutura**, a unidade com o setor `Briefing` (Produto e Engenharia como Líder; QA e Autoria como Orquestrador).
5. Em **Processos**, abra `Agência de Marketing · v1 · Simulado` → **Publicar** → **Ativar**.
6. Eva: **Iniciar** com Entrega `Post de lançamento do plano anual`. Depois, cada responsável age na sua etapa: Bia **Distribuir** (Briefing), Eva **Aprovar** (Conteúdo), Bruno **Distribuir** (Design), Ivo **Aprovar** (Revisão), Bia **Aprovar** (Aprovação final).

- **Sem Git, release ou publicação externa.** Nas etapas `Decisão` a separação vem do responsável da etapa; o bloqueio "autor ≠ aprovador" do servidor vale nas portas do software e em Documentação. Por isso, inicie a instância por quem não aprova (Eva).
- **Desfazer:** **Reverter** (confirmação "Arquivar unidade e processo?"). Exige nenhuma instância aberta e vínculos inalterados. O histórico permanece. Desligar novidades por organização: `FORGEIA_DISABLED_PROJECTS=Boreal`.
- **Logs:** Auditoria de Nova unidade, Estrutura e Designer.

## Erros comuns

| Mensagem | Causa | Correção |
|---|---|---|
| `Acesso negado` | Função errada, autor tentando aprovar, ou sem permissão | Troque para a pessoa da função; outra pessoa aprova |
| 409 de versão (`Atualize…`) | Outra pessoa decidiu antes | **Atualizar** e reveja a versão |
| Demanda vai para `Bloqueada` | Sem Regras ou com dependência não publicada | **Editar** com regras; aguarde a dependência e **Retomar** |
| `Falta porta obrigatória` / `Desvio de aprovação` | Processo com portas de software incompletas ou fora de ordem | Inclua as 8 portas na ordem |
| `Ciclo ou dependência ausente` / `Etapa inalcançável` | Depende de inexistente, ciclo, ou Prioridade < Prioridade mínima | Corrija **Depende de** e prioridades |
| `Prazo expirado` | Aprovar depois do prazo | **Escalonar** (registra o atraso); **Devolver** reinicia os prazos |
| `Entrega obsoleta` / `Porta indisponível` | Tela desatualizada ou etapa não pronta | **Atualizar módulo** |
| `Configuração incompatível` (422) | JSON alterado ou modelo desconhecido | Recarregue o modelo |
| `Unidade ativa` / `Confirme a prévia atual` (409) | Já importada / prévia antiga | Reverter antes, ou **Conferir prévia** de novo |
| `Processo em andamento` / `Vínculos modificados…` | Reverter com instância aberta ou estrutura alterada | Conclua instâncias; restaure os vínculos |

Referências: [etapa 23](../refatoracao/etapa-23.md) · [etapa 28](../refatoracao/etapa-28.md) · [etapa 30](../refatoracao/etapa-30.md) · [etapa 50](../ciclo-3/etapa-50.md) · [etapa 54](../ciclo-3/etapa-54.md).
