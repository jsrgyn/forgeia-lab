# 133 · Agente como profissional

Fase 4 · Depende de: 132 e 134 · Pedidos 18 e 19

## Objetivo

Cadastrar um agente como quem contrata um profissional: nome, profissão, setor, habilidades, ferramentas, chefe e responsável humano. A plataforma dá a identidade única.

## Ponto de partida

- `roster.py` tem nome, função, nível, responsável, superior, turno, capacidade, habilidades em texto livre, uma ferramenta, limites e documentos. Recusa dois agentes com o mesmo nome.
- Personas, competências, kits, bases e prompts ficam em outros módulos: `profiles83.py`, `personas88.py`, `kits57.py`, `bindings82.py` e `prompt104.py`. Hoje é preciso visitar todos.
- A identidade usada em filas e auditoria é o `id` do agente.

## Construir

1. **Identidade.** O nome é o do mundo real e pode se repetir. A plataforma gera um identificador único e imutável, com forma curta legível, como `AG-7F3K9Q`. Onde houver nomes iguais, mostre nome, profissão, setor e código. Registros e escolhas usam o identificador, nunca o nome.
2. **Cadastro em passos**, com rascunho salvo:

   | Passo | Conteúdo |
   |---|---|
   | Quem é | Nome, avatar, profissão, nível e apresentação curta |
   | Onde trabalha | Fábrica, escritório, setor, equipe, turno e capacidade |
   | A quem responde | Chefe (orquestrador) e responsável humano |
   | O que sabe | Persona, especialidades, habilidades e bases de conhecimento |
   | O que usa | Ferramentas, com a permissão de cada uma, e motor de IA |
   | Como age | Responsabilidades, instruções em Markdown, limites, autonomia e o que exige aprovação |
   | Conferência | Resumo, o que falta e acesso efetivo |

3. **Profissão** vem de catálogo da plataforma, extensível pelo administrador. Ela sugere persona, habilidades e ferramentas; nada é concedido sem confirmação. Separe a profissão do tipo de execução usado pelo worker, com a ligação visível.
4. **Escolhas reais** no lugar de texto livre: habilidades, ferramentas, bases e documentos são registros publicados. Migre o texto atual sem perdê-lo.
5. **Dependência ausente** segue a etapa 130: sem setor, ferramenta ou orquestrador, a tela explica e oferece criar.
6. **Orquestrador** é um agente com nível de chefia. Mostre o organograma. Recuse ciclo e chefe de nível inferior. O primeiro orquestrador do setor pode responder só ao humano.
7. **Situação do agente:** Rascunho, Em avaliação, Ativo, Pausado, Encerrando e Inativo. A ativação exige cadastro completo, exercício aprovado e decisão de uma pessoa autorizada. Mantenha drenagem e transferência.
8. **Versão do cadastro:** mudar instrução, ferramenta ou persona cria versão. A atividade em curso termina com a versão que começou.
9. **Ficha do agente** reúne o que hoje está espalhado e leva ao monitor da etapa 139. As telas de origem continuam sendo a fonte de cada registro.
10. **Duplicar** um agente como rascunho, sem herdar segredo, histórico nem aprovação.

## Pronto quando

- Dois agentes chamados João, em setores diferentes, trabalham ao mesmo tempo. Filas, eventos, conversas, custo e transferência nunca os confundem.
- Um agente é cadastrado do zero até ativo pela tela em instância vazia, sem abrir outro módulo além dos atalhos.
- Agente sem setor, chefe ou responsável não é ativado, e a mensagem diz o que falta.
- Persona ou profissão não amplia permissão, provado com ferramenta não concedida.
- Suspender o responsável humano impede nova ativação e gera alerta.
- Os agentes de exemplo da simulação foram migrados, com histórico e identificadores preservados.

## Commit

`feat(agentes): [133] cadastrar agente como profissional com identidade única`
