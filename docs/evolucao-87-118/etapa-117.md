# 117 · Ensaio de maturidade e resiliência

- Estado: validada localmente em 2026-12-25T10:14:26-03:00.
- Ambiente: três pilhas locais (simulação, homologação e perfil de produção), redes internas, portais só em `127.0.0.1`.
- Dados: todos inventados. Nenhum serviço externo foi chamado.

## Decisão por ambiente

| Ambiente | Situação | Motivo |
|---|---|---|
| Simulação | **Apta para ensaio** | Fluxos A a D, falhas provocadas, cópia e restauração passaram |
| Homologação | **Pendente** | Mesma imagem, migração, cópia e promoção de pacote passaram. Faltam login oficial com MFA e uma integração real |
| Produção | **Decisão humana, hoje bloqueada** | O perfil sobe sem dados e recusa login. Falta provedor de identidade, infraestrutura, carga real e parecer jurídico |

Este ensaio não mede disponibilidade e não certifica conformidade com a LGPD nem com norma de saúde. "Nenhum vazamento observado" vale para os marcadores e caminhos testados.

## Fluxos de ponta a ponta

| Fluxo | Passagens | Tempo | Resultado |
|---|---|---|---|
| A · requisito do ERP até o retorno | 9 | 18 s | PR com erro reprovado, defeito, correção, dois pacotes assinados, homologação, produção local na janela, canário com 31% de erro interrompido e volta para 1.0.0 |
| B · erro no GLPI até a satisfação | 6 | 3 s | Evento repetido não duplicou. N1 a N3, problema, artigo revisado, solução e nota com consentimento |
| C · comparação até a exportação | 4 | 3 s | Dois modelos, 32 perguntas, custo igual nas duas contas, CSV, XLSX e PDF com os totais da tela |
| D · prompt com regressão até a recuperação | 9 | 14 s | HTTP 200 com resposta errada foi bloqueado. Correção, sombra, canário, teto de gasto, fornecedor revogado e volta |

"Produção" nos fluxos A e D é um canal dentro da simulação. Nada foi implantado fora dela.

### Cadeia do fluxo D

Caso fictício de clínica, com duas fontes. Exemplo de uma rodada:

| Elo | Valor observado |
|---|---|
| Resposta | "A cópia do prontuário … exige identidade conferida pela recepção. [fonte] O prontuário … é guardado por vinte anos. [fonte]" |
| Trace | identificador de 32 dígitos, sem pergunta, resposta, e-mail ou CPF |
| Avaliação | suíte de 18 casos aprovada e conferência humana "correta" |
| Documentos | as duas fontes citadas |
| Decisão | versão 3, promovida por Davi depois de aprovação de Rui e avaliação de Carla |
| Custo | BRL 0,000655, com tarifa inventada |

O motor é extrativo e determinístico. Ele prova o controle, não a qualidade de um modelo comercial.

## Falhas provocadas

| Falha | Observado |
|---|---|
| Worker morto (SIGKILL) no meio do trabalho | posse venceu, segunda tentativa, uma entrega, 16,8 s |
| Fila saturada: 6 pedidos da mesma especialidade | um por vez, 40,1 s, sem perda nem repetição |
| Executor de código fora do ar | revisão "Indisponível", nunca aprovada; voltou sozinho |
| Teste que não termina | interrompido em 20,6 s; o seguinte funcionou |
| Banco parado | API viva, `readiness` 503, volta para 200 sem intervenção |
| 60 leituras, 6 simultâneas | todas certas; mediana 314 ms, p95 690 ms (sozinha: 69 e 104 ms) |
| 40 entradas em um minuto | acima de 30, recusa 429 com `Retry-After: 60` |
| Evento repetido (CI e GLPI) | um só efeito |
| Fornecedor revogado | recusa 423, zero consumo; modelo local seguiu |

## Cópia e restauração

| Ambiente | Tabelas | Comparações iguais | Restauração |
|---|---|---|---|
| Simulação | 26 | 27 | 6,5 s em volume vazio e sem rede |
| Homologação, antes de atualizar | 24 | 25 | 1,7 s |
| Produção local, antes de atualizar | 23 | 24 | 1,6 s |

Arquivo truncado e chave ausente foram recusados. Voltar o esquema é recusado por projeto: o retorno de dados é pela cópia.

## Linha de base

| Medida | Etapa 87 | Agora |
|---|---|---|
| Abrir módulo, sozinho | 16 a 41 ms | 27 a 66 ms |
| Abrir Orquestração | 144 ms | 134 ms |
| Abrir módulo com três suítes ao lado | não medido | 137 a 449 ms |
| Restauração da simulação | 3,7 s | 6,5 s |
| Diário de eventos | não medido | 82 MB, 50 mil eventos de saída |

O banco cresceu com os ensaios. Amostras pequenas, uma máquina: servem para comparar versões, não para dimensionar produção.

## Defeitos encontrados e corrigidos

| Defeito | Correção |
|---|---|
| Pergunta a modelo externo não conferia fornecedor revogado | `obs103.ask` e o roteador conferem a cada chamada |
| Não havia como copiar um ambiente antes de atualizá-lo | `recovery38.py` aceita os esquemas anteriores conhecidos |
| Dois itens com o mesmo nome derrubavam a Portabilidade inteira | o segundo sai numerado |
| Exportação completa quebrada desde a etapa 81 | conexão embutida `local81` entrou no inventário |
| Procura no grafo mostrava 8 nós sem avisar que havia mais e ignorava o tipo | avisa quantos faltam e respeita o tipo |
| Etiqueta longa passava da largura em 320 px na Governança | a etiqueta quebra a linha |
| `tela34` não percorria os módulos desde a mudança do menu | seletor corrigido; agora exige 60 módulos ou mais |
| `backlog`, `editor47`, `migracao68`, `tela58` e `tela108` supunham regras, ordem ou banco antigos | testes atualizados |

## Matriz por requisito

| Etapa | Prova | Real, simulado ou contrato |
|---|---|---|
| 87 Diagnóstico | `maturidade87` | real |
| 88–92 Personas e planejamento | `personas88`, `support89`, `ops90`, `eng91`, `plan92`, fluxo A | real; MS Project por arquivo |
| 93–95 CI/CD e ambientes | `ci93`, `pipe94`, `env95`, fluxo A | execução real isolada; provedores de CI por contrato |
| 96 Qualidade | `qual96`, `backlog`, fluxo A | real; ferramentas externas por importação |
| 97 Segurança e LGPD | `sec97`, fluxo D | controles reais; sem certificação |
| 98–99 Artefatos e infraestrutura | `art98`, `iac99` | real local; registros externos por contrato |
| 100 Publicação | `dep100`, fluxos A e D | canário com tráfego sintético |
| 101–102 GLPI, SLA e CMDB | `glpi101`, `sla102`, fluxo B | contrato GLPI local |
| 103 Observabilidade | `obs103`, fluxo D | coletor local; fornecedores por contrato |
| 104–106 Prompts, avaliação e modelos | `prompt104`, `aval105`, `comp106`, fluxos C e D | motor local real; modelos externos simulados |
| 107–109 Memória, grafo e impacto | `mem107`, `graph108`, `impact109`, fluxo A | real local |
| 110–111 Chat e A2A | `chat110`, `a2a111`, `http111` | dois agentes locais |
| 112 Custos | `fin112`, fluxos C e D | tarifas inventadas |
| 113 Relatórios | `metr113`, `bi113`, fluxo C | real; aviso interceptado |
| 114–115 Portal e catálogo | `portal114`, `cat115`, fluxo B | real local |
| 116 Governança | `gov116`, `auto116`, fluxo D | real local |
| Isolamento entre organizações | `rls`, `access14` e recusas de Boreal em cada fluxo | real |

## Verificação

```sh
sh tests/suite.sh fluxoA117 fluxoB117 fluxoC117 fluxoD117 portavel117 host:resiliencia117
sh tests/ensaio54.sh base fluxo portab recup
```

O fluxo B usa um artefato já publicado: rode o A antes em banco novo. `ensaio54.sh` exige os três perfis no ar e os portais em 4232, 4233 e 4234.

### Regressão das etapas 32 a 116

| Grupo | Resultado |
|---|---|
| Suítes de API, fila, isolamento e áreas de trabalho | todas aprovadas; as antigas exigem uma por vez (`JOBS=1`) |
| Scripts de runtime, processos, qualidade, BI e migração | `runtimes53`, `processos66`, `processos70`, `qa50`, `bi52`, `migracao57` e `migracao68` aprovados |
| Três perfis | `profiles32`, `promotion37`, produção descartável e `ensaio54` (base, fluxo, portabilidade, recuperação) aprovados |
| Telas | 73 roteiros de navegador aprovados, com intervalo entre entradas |
| Largura | `tela34` percorre todos os módulos em sete tamanhos, de 320 a 3840 px, sem rolagem lateral |

`catalog`, `selection12` e `check12` são da pilha antiga `lab-ciclo` e não se aplicam aos três perfis. Não foram executados aqui.

## Riscos que ficam

| Risco | Tratamento |
|---|---|
| Uma gravação por vez por organização; duas pessoas ao mesmo tempo podem receber 409 | intencional; repetir a ação. Medir com uso real antes de crescer |
| Deadlock visto uma vez entre uma suíte antiga e outra, com transação longa | o banco cancela uma das duas; nenhuma gravação parcial |
| Diário só cresce | definir arquivamento antes de uso contínuo |
| Copiar e restaurar foi provado na mesma máquina | guardar cópia e chave em outro local antes de homologar |
| Nenhum fornecedor real, GLPI real ou modelo comercial foi medido | repetir os testes de contrato contra instância de teste do cliente |
| Papéis são pessoas fictícias | aprovação de produção exige responsáveis reais |

## Reversão

Reverta o commit. Não há migração nova.
