# Relatório final · etapas 87–118

As 32 etapas estão implementadas, testadas e documentadas **neste laboratório**. A simulação está apta para ensaio. A homologação está pendente e a produção continua bloqueada.

- Data: 25/12/2026.
- Dados: todos inventados. Nenhum fornecedor, GLPI, ERP ou modelo externo foi acessado.
- Integração na `main`: **concluída e conferida no servidor** em 25/12/2026, às 10:40, no commit `5a2bb7ec27ff`. Veja [Integração](#integração).

## Situação por ambiente

| Ambiente | Situação | Falta |
|---|---|---|
| Simulação | **Apta para ensaio** | Nada para uso com dados inventados |
| Homologação | **Pendente** | Login oficial com segundo fator e uma integração real |
| Produção | **Bloqueada** | Provedor de identidade, infraestrutura, carga real, parecer jurídico e decisão humana |

## Etapas, guias, testes e commits

Os números das colunas Guia e Tutorial abrem o documento. Os commits foram lidos da branch `forgeia/87-118-engenharia` no servidor. Até a 117, cada teste roda com `sh tests/suite.sh NOME`; os da 118 estão no [registro da etapa](etapa-118.md).

| Etapa | Entrega | Guia | Tutorial | Teste principal | Commit |
|---|---|---|---|---|---|
| [87](etapa-87.md) | Diagnóstico | — | — | `maturidade87` | `e5efea16a666` |
| [88](etapa-88.md) | Personas de qualidade | [32](../manuais-anteriores/32-especialistas.md) | — | `personas88` | `9ccec2ed7bb0` |
| [89](etapa-89.md) | Suporte N1 a N3 | [36](../manuais-anteriores/36-atendimento.md) | [09](../../tutoriais/primeiro-atendimento-glpi.md) | `support89` | `292c15f92bfc` |
| [90](etapa-90.md) | Operação e segurança | [32](../manuais-anteriores/32-especialistas.md) | — | `ops90` | `79ba1d87cd67` |
| [91](etapa-91.md) | Bibliotecas por tecnologia | [32](../manuais-anteriores/32-especialistas.md) | — | `eng91` | `42984849dcc9` |
| [92](etapa-92.md) | Produto e cronograma | [33](../manuais-anteriores/33-produto-planejamento.md) | [07](../../tutoriais/primeiro-projeto.md) | `plan92` | `0563cdb0971f` |
| [93](etapa-93.md) | Integração contínua | [34](../manuais-anteriores/34-integracao-entrega.md) | [08](../../tutoriais/primeiro-pipeline.md) | `ci93` | `7e7c4e7f5d8a` |
| [94](etapa-94.md) | Editor de pipeline | [34](../manuais-anteriores/34-integracao-entrega.md) | [08](../../tutoriais/primeiro-pipeline.md) | `pipe94` | `cac75fbdb5fd` |
| [95](etapa-95.md) | Ambientes por PR | [34](../manuais-anteriores/34-integracao-entrega.md) | — | `env95` | `ed0680ae6a10` |
| [96](etapa-96.md) | Qualidade | [35](../manuais-anteriores/35-qualidade-seguranca.md) | — | `qual96` | `00f2f07dd340` |
| [97](etapa-97.md) | Segurança e privacidade | [35](../manuais-anteriores/35-qualidade-seguranca.md) | [15](../../tutoriais/fornecedor-e-auditoria.md) | `sec97` | `b2c47024b2dd` |
| [98](etapa-98.md) | Artefatos | [34](../manuais-anteriores/34-integracao-entrega.md) | — | `art98` | `71746ef13714` |
| [99](etapa-99.md) | Infraestrutura e hospedagem | [34](../manuais-anteriores/34-integracao-entrega.md) | [17](../../tutoriais/escolher-hospedagem.md) | `iac99` | `f3b48e247d52` |
| [100](etapa-100.md) | Publicação gradual | [34](../manuais-anteriores/34-integracao-entrega.md) | [11](../../tutoriais/regressao-e-retorno.md) | `dep100` | `e997b39f12e3` |
| [101](etapa-101.md) | GLPI e incidentes | [36](../manuais-anteriores/36-atendimento.md) | [09](../../tutoriais/primeiro-atendimento-glpi.md) | `glpi101` | `f1ce531e6aab`, `4da1929cdace` |
| [102](etapa-102.md) | SLA, CMDB e mudanças | [36](../manuais-anteriores/36-atendimento.md) | — | `sla102` | `7b9eac37ecdc` |
| [103](etapa-103.md) | Observabilidade | [37](../manuais-anteriores/37-ia-observada.md) | [12](../../tutoriais/opentelemetry.md) | `obs103` | `369685f8790c` |
| [104](etapa-104.md) | Prompts | [37](../manuais-anteriores/37-ia-observada.md) | [11](../../tutoriais/regressao-e-retorno.md) | `prompt104` | `098934aa1547` |
| [105](etapa-105.md) | Avaliação | [37](../manuais-anteriores/37-ia-observada.md) | [10](../../tutoriais/primeira-avaliacao.md) e [13](../../tutoriais/ragas-promptfoo.md) | `aval105` | `a2102fc1cf0b` |
| [106](etapa-106.md) | Comparação e roteamento | [37](../manuais-anteriores/37-ia-observada.md) | — | `comp106` | `c7a968abe7fd` |
| [107](etapa-107.md) | Memória | [38](../manuais-anteriores/38-memoria-grafo-impacto.md) | — | `mem107` | `c3a31479e60c` |
| [108](etapa-108.md) | Grafo | [38](../manuais-anteriores/38-memoria-grafo-impacto.md) | — | `graph108` | `8372f8acb0dd` |
| [109](etapa-109.md) | Impacto no ERP | [38](../manuais-anteriores/38-memoria-grafo-impacto.md) | — | `impact109` | `481740194e9a` |
| [110](etapa-110.md) | Conversas | [39](../manuais-anteriores/39-colaboracao-governanca.md) | — | `chat110` | `6396f491ebed` |
| [111](etapa-111.md) | A2A | [39](../manuais-anteriores/39-colaboracao-governanca.md) | — | `a2a111` | `b5ad5656161c` |
| [112](etapa-112.md) | Orçamento e cache | [37](../manuais-anteriores/37-ia-observada.md) | [14](../../tutoriais/orcamento-e-cache.md) | `fin112` | `da7a1dc8eada` |
| [113](etapa-113.md) | Relatórios | [40](../manuais-anteriores/40-relatorios-paineis.md) | [16](../../tutoriais/primeiro-relatorio.md) | `metr113` | `be74079f34ec` |
| [114](etapa-114.md) | Portal do solicitante | [36](../manuais-anteriores/36-atendimento.md) | — | `portal114` | `c5729a772cf4` |
| [115](etapa-115.md) | Catálogo de recursos | [39](../manuais-anteriores/39-colaboracao-governanca.md) | — | `cat115` | `068d723604e0` |
| [116](etapa-116.md) | Governança | [39](../manuais-anteriores/39-colaboracao-governanca.md) | — | `gov116` | `589fb7d845f0` |
| [117](etapa-117.md) | Ensaio completo | — | — | `fluxoA117` | `cdb9028b8cef` |
| [118](etapa-118.md) | Documentação e entrega | [índice](../manuais-anteriores/README.md) | [índice](../../tutoriais/README.md) | `docs118.py`, `limpa118.sh` e `tutoriais118.mjs` | `5a2bb7ec27ff` |

### Temas exigidos na documentação

| Tema | Onde está | Prova |
|---|---|---|
| Trace | [37](../manuais-anteriores/37-ia-observada.md), [12](../../tutoriais/opentelemetry.md) | `obs103` e passagem do tutorial 12 |
| Avaliação e casos de ouro | [37](../manuais-anteriores/37-ia-observada.md), [10](../../tutoriais/primeira-avaliacao.md), [13](../../tutoriais/ragas-promptfoo.md) | `aval105` e tutoriais 10 e 13 |
| Promoção de versão e bloqueio por regressão | [37](../manuais-anteriores/37-ia-observada.md), [11](../../tutoriais/regressao-e-retorno.md) | `prompt104`, `fluxoD117` e tutorial 11 |
| Implantação gradual, sombra, canário e retorno | [34](../manuais-anteriores/34-integracao-entrega.md), [11](../../tutoriais/regressao-e-retorno.md) | `dep100`, `fluxoA117` e `fluxoD117` |
| Orçamento por requisição e cache | [37](../manuais-anteriores/37-ia-observada.md), [14](../../tutoriais/orcamento-e-cache.md) | `fin112` e tutorial 14 |
| LGPD, fornecedores e auditoria restrita | [35](../manuais-anteriores/35-qualidade-seguranca.md), [15](../../tutoriais/fornecedor-e-auditoria.md) | `sec97` e tutorial 15 |
| Docker, Vercel, Cloudflare e Kubernetes | [34](../manuais-anteriores/34-integracao-entrega.md), [17](../../tutoriais/escolher-hospedagem.md) | `iac99` e tutorial 17 |

## O que é real e o que é simulado

| Área | Real no laboratório | Simulado ou por contrato |
|---|---|---|
| Acesso | Isolamento entre organizações no banco, papéis, revisão por outra pessoa | Pessoas fictícias, login por seletor |
| Integração e entrega | Testes em contêiner sem rede, pacotes assinados, ambientes temporários | Provedores de CI e nuvem; tráfego do canário |
| Atendimento | Filas, prazos, CMDB, problemas, portal | Servidor GLPI de teste |
| Inteligência artificial | Recuperação de documentos, traces, avaliação, promoção, bloqueios | Motor por regras; modelos comerciais e tarifas inventados |
| Observabilidade | Coletor OpenTelemetry local | Langfuse, Phoenix e LangSmith por formato de envio |
| Avaliação externa | Arquivos de exportação e importação | Ragas e Promptfoo não foram executados |
| Conhecimento | Memória, grafo e impacto | Estrutura de ERP inventada |
| Colaboração | Conversas, A2A e parada de emergência | Dois agentes locais |

## Verificações

| Verificação | Resultado |
|---|---|
| Fluxos A a D, de ponta a ponta | Aprovados |
| Roteiros de tela (etapa 117) | 73 aprovados |
| Largura de 320 a 3840 px | Todos os módulos, sem rolagem lateral |
| Tutoriais 7 a 17 feitos pela tela | 11 aprovados em uma única passada |
| Cópia limpa só com arquivos do Git | Imagens compiladas sem rede; 209 arquivos da API iguais aos da imagem em uso; imagem do portal idêntica |
| Banco vazio | 0 para 26 tabelas, esquema `0016` |
| Documentos | Links internos, âncoras, comandos e nomes de botões conferidos por `docs118.py` |
| Referência de operações | 31 módulos iguais aos do aplicativo |
| Cópia e restauração | Três perfis; 1,7 s em homologação e produção local |

A cópia limpa usou os pacotes e as imagens de base já baixados nesta máquina. O download inicial em uma máquina nova não foi repetido.

O repositório não tem integração contínua configurada. Toda evidência é local.

Detalhes, falhas provocadas e defeitos corrigidos: [etapa 117](etapa-117.md). Registro desta etapa: [etapa 118](etapa-118.md).

## Dependências externas

| Para usar de verdade | É preciso |
|---|---|
| Login | Provedor de identidade com segundo fator |
| GLPI | Instância de teste, credencial própria e mapeamento de campos |
| Modelos comerciais | Contrato, tarifa vigente e avaliação com dados aprovados |
| Langfuse, Phoenix ou LangSmith | Projeto, chave e revisão do que sai da rede |
| Hospedagem | Conta, domínio, certificado e orçamento |

As páginas oficiais foram consultadas em 25/12/2026. O endereço e os cabeçalhos do Phoenix e os campos de amostra do Ragas não foram confirmados nelas: confira antes de usar.

## Riscos e limites

| Risco | Consequência | Tratamento |
|---|---|---|
| Uma gravação por vez em cada organização | Duas pessoas simultâneas podem receber 409 | Repetir a ação; medir antes de crescer |
| O diário só cresce | Disco e cópias aumentam | Definir arquivamento antes de uso contínuo |
| Cópias na mesma máquina | Perda do disco leva tudo | Guardar cópia e chave em outro local |
| Motor local por regras | Não mede qualidade de modelo comercial | Reavaliar com o modelo escolhido |
| Controles de privacidade | Não são certificação nem parecer | Revisão jurídica, sobretudo para dados de saúde e transferência internacional |
| 26 links de registros antigos | Apontam para evidência que só existe nesta máquina | Mantidos como histórico |

Voltar o esquema do banco é recusado por projeto. O retorno de dados é feito pela [cópia](../manuais-anteriores/14-portabilidade-recuperacao.md).

## Integração

O roteiro original cita `master`. O destino é `main`, porque `master` não existe no servidor e o responsável escolheu `main`. A integração foi por avanço direto, sem reescrever o histórico e sem implantar nada.

| Item | Valor |
|---|---|
| `main` antes | `b1258c0c8aa6` |
| `main` depois | `5a2bb7ec27ff`, igual à branch de trabalho |
| Conteúdo | 102 commits, incluindo os ciclos 3 e 4 |
| Pull request | Nenhum; avanço direto autorizado pelo responsável |
| Integração contínua | Não existe no repositório |

Esta atualização do relatório é um commit posterior, só de documentação. Por isso a ponta atual da `main` está depois do commit acima. Para conferir:

```sh
git fetch origin
git merge-base --is-ancestor origin/forgeia/87-118-engenharia origin/main && echo integrada
```

Para desfazer, reverta os commits com `git revert`. Não use envio forçado.
