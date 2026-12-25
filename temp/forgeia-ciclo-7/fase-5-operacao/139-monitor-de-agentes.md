# 139 · Monitor de agentes

Fase 5 · Depende de: 138 · Pedido 15

## Objetivo

Abrir um agente e entender o que ele fez, como fez, com que resultado e onde falhou.

## Ponto de partida

Os dados existem, espalhados: tentativas e auditoria em `jobs`, efeitos em `effects`, eventos em `live_events`, rastros e custo em `obs103.py` e `fin112.py`, avaliações em `aval105.py`, delegações em `delegation.py`, provas de conhecimento em `mem107.py` e detecções de repetição em `orch58.py`. Eventos ao vivo ficam 30 dias.

## Construir

1. **Lista de agentes** com situação atual, atividade em curso, tempo nela, concluídas no período, falhas, qualidade e alerta. Filtros por setor, responsável e situação.
2. **Página do agente** com período escolhido e abas:
   - **Resumo:** volume, tempo ativo e ocioso, tempo médio, taxa de conclusão, devoluções, falhas e custo;
   - **Atividades:** cada execução, com entrada, resultado, arquivos, decisão humana e duração;
   - **Passo a passo:** linha do tempo de uma execução: recebeu, consultou, usou ferramenta, delegou, perguntou, entregou e foi avaliado;
   - **Erros e repetições:** causa provável, tentativas, laço detectado e o que foi feito;
   - **Qualidade:** avaliações, aprovação na primeira entrega, motivos de devolução e evolução por versão do cadastro;
   - **Registros técnicos:** logs filtráveis por nível, execução e texto, com cursor e exportação autorizada.
3. **Detecção de laço** por regra explicada: mesma entrada e mesmo resultado repetidos, delegação circular, tentativas esgotadas ou tempo além do limite. Mostre os fatos que dispararam o alerta e o limite configurado.
4. **Definição visível de cada número:** fórmula, período e tamanho da amostra. Poucos casos aparecem como "amostra pequena", sem nota conclusiva. Dado ausente é "sem dado", nunca zero.
5. **Ações** conforme permissão, com o efeito: pausar, retomar, transferir trabalho, abrir a atividade e propor correção do cadastro. A tela é de leitura; a ação ocorre na origem.
6. **Comparar** dois agentes da mesma profissão ou duas versões do mesmo agente.
7. **Alertas** ao responsável humano: falhas seguidas, laço, fila parada e queda de qualidade. Internos, com intervalo para não repetir.
8. **Privacidade e segurança:** segredos mascarados, conteúdo conforme a sensibilidade e nada de raciocínio interno do modelo. Mostre ações e fatos registrados.
9. **Consulta barata:** agregue no servidor com índices ou resumo por dia. Defina e informe a retenção.

## Pronto quando

- Para execuções preparadas com sucesso, devolução, erro, laço e dúvida, a tela mostra cada fato, e os números batem com contagem direta.
- O alerta de laço dispara no caso plantado e não dispara no trabalho normal parecido.
- Reiniciar o worker no meio de uma execução aparece como nova tentativa, sem duplicar volume.
- Dois agentes de mesmo nome têm históricos separados.
- Segredo plantado em log não aparece na tela, na busca nem na exportação.
- Responsável vê só os seus agentes. Com 10.000 execuções, o resumo abre em até dois segundos.

## Commit

`feat(operacao): [139] criar monitor e inspeção de agentes`
