# Documentação técnica

Para quem mantém, opera ou integra a plataforma. A visão geral está na [especificação técnica](../especificacao/tecnica.md). Aqui fica o detalhe de cada assunto.

| Documento | Assunto |
|---|---|
| [Arquitetura](arquitetura.md) | Serviços, caminho de um pedido, módulos e disponibilidade por ambiente |
| [Decisões de arquitetura](adrs.md) | O que foi decidido, por que e como voltar |
| [Dados, versões e migrações](dados.md) | Tabelas, diário, versões, cofre e migrações |
| [Permissões](permissoes.md) | Ordem de decisão, perfis, funções e quem decide cada coisa |
| [Contratos, eventos e limites](contratos.md) | Rotas, API pública, MCP, eventos assinados e códigos de resposta |
| [Estados e repetição](estados.md) | Situações de cada item e proteção contra efeito repetido |
| [Transições da fila](transicoes.md) | Todos os comandos de uma demanda |
| [Falhas e recuperação](falhas.md) | Sinal, causa e procedimento |
| [Observabilidade e continuidade](observabilidade-continuidade.md) | Onde olhar, prazos de guarda e continuidade |
| [Bancos e dialetos](bancos.md) | O que executa e o que só é validado |

Para instalar e operar, veja a [instalação](../instalacao/README.md). As decisões do laboratório, com responsáveis e fluxo de aprovação, estão em [decisoes.md](../decisoes.md).
