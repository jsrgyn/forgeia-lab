# ForgeIA Lab

Plataforma para montar e operar uma **fábrica de trabalho com agentes de IA e decisão humana**. Você cadastra a organização, as pessoas e os agentes. Os agentes produzem. Uma pessoa decide cada passagem importante, e a plataforma guarda quem decidiu, quando e por quê.

![Painel da fábrica com dados de exemplo](docs/imagens/painel.png)

## Para quem

- Equipes que querem usar agentes em processos reais sem perder controle nem rastro.
- Gestores que precisam saber quem fez, quem aprovou e quanto custou.
- Quem vai instalar, administrar ou estender a plataforma.

## Conceito

| Peça | O que é |
|---|---|
| Fábrica | A organização. Tem escritórios, setores, pessoas e agentes. Uma instância pode ter várias, isoladas entre si |
| Agente | Um profissional virtual, com profissão, chefe, habilidades, ferramentas e um responsável humano |
| Demanda | Um pedido de trabalho, que passa por etapas até a publicação |
| Decisão | Ato de uma pessoa: aprovar, devolver, pausar ou cancelar. Quem escreve não aprova |
| Conhecimento | Documentos e regras publicados que os agentes consultam e citam |

## O que ela faz

| Área | Capacidades |
|---|---|
| Cadastros | Fábricas, escritórios, setores, usuários, perfis, agentes, personas, ferramentas e habilidades |
| Trabalho | Fila de decisões, demandas, conversas e arquivos produzidos com versão e aprovação |
| Acompanhamento | Painel, monitor de cada agente, fábrica ao vivo, métricas, relatórios e rastros de IA |
| Conhecimento | Bases com citação da fonte, documentos com revisão, regras e memória |
| Engenharia e qualidade | Integração e entrega em contêiner local, publicações graduais, casos de teste e evidências |
| Atendimento | Chamados, incidentes, prazos e mudanças |
| Integrações | API REST e GraphQL, MCP, A2A, webhooks e catálogo de sistemas |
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
```

O portal é a única porta de entrada. Banco, API e executor ficam em rede interna, sem saída para a internet. Em homologação e produção, só o serviço `saida` alcança a internet, e só os destinos cadastrados em uma conexão. Mais em [especificação técnica](docs/especificacao/tecnica.md).

## Início rápido

Primeira vez na máquina: faça a [preparação](docs/instalacao/preparacao.md). Depois, na pasta `/Volumes/Dados/johnathansilvaresende/projetos/my/forgeia-lab`:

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

Defina `FORGEIA_ENV` em cada terminal que abrir. `sh lab32 up` atualiza e mantém os cadastros. Para recomeçar a homologação do zero, leia antes [manter ou zerar](docs/instalacao/manter-ou-zerar.md).

## Situação e limites

| Ambiente | Situação |
|---|---|
| Simulação | Pronta para uso com dados inventados |
| Homologação | Pronta para uso com dados inventados |
| Produção | Só ensaio local. [O que impede o uso real](SUBIR-PRODUCAO.md#o-que-impede-o-uso-real) |

- Não há modelo de linguagem ligado. Fora da simulação, os agentes respondem por um motor local que copia regras aprovadas e cita as fontes.
- Os serviços de fora são simulados ou ficam só cadastrados.
- Não há segundo fator nem login corporativo.
- Roda em uma máquina Mac com processador Apple, sem alta disponibilidade.

## Segurança

- Nenhuma ação de negócio acontece sem uma pessoa. Quem escreve não aprova.
- Uma fábrica não lê dados de outra: o próprio banco aplica a separação.
- O histórico de decisões não pode ser alterado nem apagado pela plataforma.
- Os endereços só abrem no próprio computador. Os serviços rodam sem privilégio. Só o serviço de saída alcança a internet, para destino cadastrado.
- Senhas são guardadas como resumo. Segredos ficam em arquivos fora do Git.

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
| Conhecer o produto por inteiro | [Especificação do produto](docs/especificacao/produto.md) |
| Conhecer a construção | [Especificação técnica](docs/especificacao/tecnica.md) |
