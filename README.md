# ForgeIA Lab

Plataforma para montar e operar uma **fábrica de trabalho com agentes de IA e decisão humana**. Você cadastra a organização, as pessoas e os agentes, liga os modelos de IA que quiser e monta equipes e fluxos. Os agentes produzem. Uma pessoa decide cada passagem importante, e a plataforma guarda quem decidiu, quando e por quê.

![Painel da fábrica com dados de exemplo](docs/imagens/painel.png)

## Para quem

- Equipes que querem usar agentes em processos reais sem perder controle nem rastro.
- Gestores que precisam saber quem fez, quem aprovou e quanto custou.
- Quem vai instalar, administrar ou estender a plataforma.

## Conceito

Pense em uma empresa. Ela tem setores, funcionários, chefes, manuais e aprovações. Aqui é igual, só que parte dos funcionários é virtual.

| Peça | O que é |
|---|---|
| Fábrica | A organização. Tem escritórios, setores, pessoas e agentes. Uma instância pode ter várias, isoladas entre si |
| Agente | Um profissional virtual, com profissão, chefe, habilidades, ferramentas e um responsável humano |
| Conexão | O contrato com um provedor de IA, ou com um modelo deste Mac: chave, teto de gasto e modelos liberados |
| Equipe | Agentes reunidos para entregar um resultado, com tarefas e critério de pronto |
| Fluxo | Um caminho com ordem certa: agentes, equipes, contas, decisões e aprovações |
| Demanda | Um pedido de trabalho, que passa por etapas até a publicação |
| Decisão | Ato de uma pessoa: aprovar, devolver, pausar ou cancelar. Quem escreve não aprova |
| Conhecimento | Documentos e regras publicados que os agentes consultam e citam |

## O que ela faz

| Área | Capacidades |
|---|---|
| Cadastros | Fábricas, escritórios, setores, usuários, perfis, agentes, personas, ferramentas e habilidades |
| Equipes e fluxos | Montagem rápida, sete jeitos de trabalhar junto, tarefas em paralelo, espera por pessoa, teste antes do uso, história e repetição a partir de um ponto |
| Trabalho dos setores | O setor recebe, uma equipe ou um fluxo faz, outro agente confere e uma pessoa decide; depois passa ao setor seguinte |
| Modelos de IA | Dez provedores por chave, modelos neste Mac, teto de gasto, escolha automática e ponte pessoal com o Claude Code |
| Produção | Dez kits de trabalho por área; imagem, vídeo, fala, transcrição e documentos |
| Trabalho | Fila de decisões, demandas, conversas e arquivos produzidos com versão e aprovação |
| Acompanhamento | Painel, monitor de cada agente, fábrica ao vivo, métricas, relatórios e rastros de IA |
| Conhecimento | Bases com citação da fonte e busca por palavras ou por significado, documentos com revisão, regras e memória |
| Engenharia e qualidade | Integração e entrega em contêiner local, publicações graduais, casos de teste e evidências |
| Atendimento | Chamados, incidentes, prazos e mudanças |
| Integrações | Agentes ligados a APIs, PostgreSQL, servidores MCP, e-mail, Slack e navegador; API REST e GraphQL, MCP e A2A para quem chama de fora |
| Governança | Autonomia por política, parada de emergência, segurança e trilha de registros |

Detalhes e limites de cada uma: [especificação do produto](docs/especificacao/produto.md).

## Arquitetura

```mermaid
flowchart LR
    P[Pessoa no navegador] --> W[web: portal]
    C[Sistema externo] --> W
    W --> A[api: regras e permissões]
    A --> D[(PostgreSQL)]
    K[worker: executa os agentes] --> D
    A -. fora da simulação .-> S[saida: destinos cadastrados]
    A -. opcional .-> O[office66: documentos]
    A -. opcional .-> T[tools67: verificação de código]
    K -. fora da simulação .-> S
    K -. opcional .-> N[navegador dos agentes]
    N -. só domínios permitidos .-> S
    S --> I[Provedores, APIs, e-mail e Slack]
```

O portal é a única porta de entrada. Banco, API e executor ficam em rede interna, sem saída para a internet. Em homologação e produção, só o serviço `saida` alcança a internet, e só os destinos cadastrados. É ele também que guarda e usa as chaves. Mais em [especificação técnica](docs/especificacao/tecnica.md).

## Início rápido

Primeira vez na máquina: faça a [preparação](docs/instalacao/preparacao.md). O projeto roda em qualquer pasta. Para ver o que falta neste computador, rode `sh dispositivo` na pasta do projeto. Depois, nela:

| | Simulação | Homologação | Produção (ensaio) |
|---|---|---|---|
| Serve para | Conhecer, com exemplos prontos | Montar a sua fábrica, em base vazia | Ensaiar a subida |
| Primeira vez | `export FORGEIA_ENV=simulation` | `export FORGEIA_ENV=staging` | `export FORGEIA_ENV=production` |
| | `sh lab32 prepare` | `sh lab32 prepare` | `sh lab32 prepare` |
| Subir | `sh lab32 up` | `sh lab32 up` | `sh lab32 up` |
| Abrir, em outro terminal | `sh lab32 portal` | `sh lab32 portal` | `sh lab32 portal` |
| Criar o dono | Não precisa | `sh lab32 convite` | `sh lab32 convite` |
| Endereço | http://127.0.0.1:4232 | https://127.0.0.1:4233 | https://127.0.0.1:4234 |
| Guia | [Simulação](SUBIR-SIMULADO.md) | [Homologação](SUBIR-HOMOLOGACAO.md) | [Produção](SUBIR-PRODUCAO.md) |

Depois de abrir, siga por aqui:

| Quero | Tutorial | Ambiente |
|---|---|---|
| Ver agentes trabalhando juntos, sem custo | [Primeira equipe](docs/tutoriais/primeira-equipe.md) | Simulação |
| Pôr uma aprovação no meio do caminho | [Primeiro fluxo com aprovação](docs/tutoriais/primeiro-fluxo.md) | Simulação |
| Montar a minha fábrica | [Do convite à primeira entrega](docs/tutoriais/do-convite-a-primeira-entrega.md) | Homologação |
| Ligar um modelo de IA de verdade | [Primeira conexão](docs/tutoriais/primeira-conexao.md) | Homologação |

Defina `FORGEIA_ENV` em cada terminal que abrir. `sh lab32 up` atualiza e mantém os cadastros. Para recomeçar a homologação do zero, leia antes [manter ou zerar](docs/instalacao/manter-ou-zerar.md).

## Situação e limites

| Ambiente | Situação |
|---|---|
| Simulação | Pronta para uso com dados inventados |
| Homologação | Pronta para uso com dados inventados |
| Produção | Só ensaio local. [O que impede o uso real](SUBIR-PRODUCAO.md#o-que-impede-o-uso-real) |

- Nenhum modelo de IA vem ligado. Você cadastra a chave na tela, ou usa um modelo deste Mac. Até lá, fora da simulação, só respondem os agentes de análise e conhecimento, por um motor local que copia regras aprovadas e cita as fontes. Os outros trabalhos esperam.
- Provedores, sistemas e canais foram provados contra servidores de teste. Nenhum foi usado ainda com um serviço ou uma conta de verdade.
- Na simulação, nenhum pedido sai: respostas, imagens e sistemas são de exemplo.
- O uso de provedor é cobrado por ele, na sua conta. A plataforma respeita o teto que você definir; defina um limite também no painel do provedor.
- Não há segundo fator nem login corporativo.
- Roda em uma máquina Mac com processador Apple, sem alta disponibilidade.

## Segurança

- Todo envio de e-mail, mensagem ou formulário e toda gravação em outro sistema esperam uma pessoa. Quem pede não aprova.
- A autonomia de cada agente segue a política que a fábrica definiu. Sem política, ele só observa.
- Uma fábrica não lê dados de outra: o próprio banco aplica a separação.
- O histórico de decisões não pode ser alterado nem apagado pela plataforma.
- Os endereços só abrem no próprio computador. Os serviços rodam sem privilégio. Só o serviço de saída alcança a internet, para destino cadastrado.
- Senhas são guardadas como resumo. Segredos da instalação ficam em arquivos fora do Git. Chaves de provedor ficam cifradas, e a tela mostra só os quatro últimos caracteres. Nunca cole uma chave em conversa, demanda ou documento.

Detalhes: [segurança](docs/especificacao/tecnica.md#segurança).

## Documentação

| Quero | Leia |
|---|---|
| Subir a simulação, passo a passo | [SUBIR-SIMULADO.md](SUBIR-SIMULADO.md) |
| Subir a homologação, passo a passo | [SUBIR-HOMOLOGACAO.md](SUBIR-HOMOLOGACAO.md) |
| Subir a produção, passo a passo | [SUBIR-PRODUCAO.md](SUBIR-PRODUCAO.md) |
| Preparar a máquina, comparar os ambientes e manter no ar | [Instalação e execução](docs/instalacao/README.md) |
| Usar | [Manuais por papel e por tela](docs/manuais/README.md) |
| Aprender fazendo | [Tutoriais](docs/tutoriais/README.md) |
| Ligar provedores e modelos deste Mac | [Conexões e modelos](docs/manuais/inteligencia/modelos.md) |
| Montar equipes, fluxos e kits | [Equipes de IA](docs/manuais/cadastros/equipes.md), [Fluxos](docs/manuais/processos/modelos.md#aba-fluxos) e [Kits](docs/manuais/producao/kits.md) |
| Ligar APIs, bancos, e-mail e Slack | [Sistemas e APIs](docs/manuais/integracoes/sistemas.md) |
| Conhecer o produto por inteiro | [Especificação do produto](docs/especificacao/produto.md) |
| Conhecer a construção | [Especificação técnica](docs/especificacao/tecnica.md) |
