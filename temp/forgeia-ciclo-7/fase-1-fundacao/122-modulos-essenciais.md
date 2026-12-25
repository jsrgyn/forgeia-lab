# 122 · Módulos essenciais fora da simulação

Fase 1 · Depende de: 121 · Pedidos 1 e 10

## Objetivo

De nada adianta a homologação vazia se o administrador não puder cadastrar uma base de conhecimento ou pôr um agente para trabalhar. Esta etapa libera o necessário e explica o que continua indisponível.

## Ponto de partida

- `rag81.py`, `gateway61.py`, `documents66.py`, `audio65.py`, `video64.py`, `tech67.py`, `devkit68.py` e `area_kit.py` recusam qualquer perfil diferente da simulação. Outros 15 módulos aceitam simulação e homologação, mas não produção.
- Os serviços `office66`, `tools67` e `mcp60` só existem no Compose da simulação.
- Em `apps/worker/main.py`, o conhecimento só é entregue ao agente na simulação, e há uma espera artificial de seis segundos.
- O provedor de respostas é local e por regras. Não há modelo de linguagem conectado.

## Construir

1. **Disponibilidade declarada em um só lugar.** Substitua as comparações espalhadas de ambiente por uma tabela: módulo, perfis em que funciona, serviço exigido e motivo quando indisponível. API, menu e worker leem dela.
2. **Essenciais liberados nos três perfis:** estrutura, usuários, agentes, personas, skills, ferramentas, orquestração, processos, demandas, atividades, bases de conhecimento, memória, documentos e editor, arquivos produzidos, monitoramento, conexões de IA, governança e recuperação.
3. **Serviços necessários no Compose** de homologação e produção, com os mesmos limites, sem rede e sem privilégio. Meça a memória da VM com simulação e homologação ligadas. Se não couber, mantenha opcional e informe o estado em vez de falhar.
4. **Conhecimento no worker em todos os perfis**, com as mesmas permissões, regras obrigatórias e recibo.
5. **Provedor honesto.** Fora da simulação, a tela informa se o agente usa motor local por regras ou um modelo conectado. Sem provedor apto, a atividade fica aguardando com o motivo; nunca é concluída com resposta de exemplo. Prepare o ponto de conexão com modelo local ou externo já existente, sem contratar nem chamar serviço.
6. **Só da simulação:** falhas provocadas, relógio controlado, servidores de contrato, latência artificial e botões de ensaio. Nos outros perfis eles não aparecem nem respondem.
7. **Demais módulos:** para cada um, libere ou mantenha indisponível com motivo e pré-requisito, conforme o inventário da 119. Não libere integração externa sem controle de saída.

## Pronto quando

- Na instância descartável vazia de homologação e na de produção, um teste cria base, documento, agente e demanda pelo serviço, e o worker conclui com citação da fonte ou aguarda com motivo claro.
- Nenhuma comparação direta de ambiente sobra fora da tabela, das sementes e da configuração de partida, garantido por teste.
- Operação de ensaio chamada em homologação é recusada.
- Um módulo indisponível responde o motivo e o que falta, sem erro genérico.
- O consumo medido de memória e o limite de cada serviço estão no registro da etapa.

## Commit

`feat(ambientes): [122] liberar módulos essenciais fora da simulação com disponibilidade declarada`
