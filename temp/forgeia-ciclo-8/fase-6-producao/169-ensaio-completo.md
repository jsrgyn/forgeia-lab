# 169 · Ensaio completo

Fase 6 · Depende de: 168 · Todos os pedidos

## Objetivo

Provar, em uma única rodada e com imagens do mesmo commit, que os três ambientes fazem o que foi pedido.

## Ponto de partida

- `tests/ensaio141.sh`, `tela141.mjs`, `falhas141.py`, `volume141.py` e `recupera141.py` já ensaiam a plataforma. Estenda-os.

## Roteiros

1. **Simulação**: três fábricas de exemplo, conexões do tipo Simulador, equipes, fluxos, mídia, canais interceptados e todos os roteiros anteriores. Nenhum pedido sai da máquina, provado pela ausência do serviço de saída.
2. **Homologação e produção descartáveis, do zero**: convite, dono, segundo fator, duas fábricas, setores, pessoas, conexão com o servidor de contrato, modelo local de contrato, kit, equipe, fluxo, demanda, revisão por agente, decisão, custo e trilha.
3. **Vários provedores** na mesma equipe, com texto, imagem, vídeo e fala.
4. **Isolamento**: 20 fábricas, com tentativas de ler memória, conhecimento, arquivo, conexão, custo e execução de outra, por tela, API, MCP, agente e banco.
5. **Falhas**: banco, worker, saída e modelo local parados; provedor lento e com limite; resposta cortada; disco no limite; reinício em cada tipo de nó.
6. **Ataques**: conjunto da 156 em todas as entradas novas.
7. **Volume**: o da 141, mais 200 equipes, 500 fluxos e 10.000 execuções com fatos. Tempos e memória comparados com a tabela atual.
8. **Atualização**: cópia da versão anterior, do esquema `0027` ao atual, sem perder linha; `--zerar`; cópia e restauração nos três perfis.
9. **Telas**: todas, nas larguras do mestre e nos dois temas, com o teste de leitura.
10. **Exame de segurança** por outra sessão de agente: cofre, saída, ponte, ferramentas, MCP, navegador, permissões e registros.
11. **Serviço real**, só pelo usuário: roteiro de até 30 minutos, com custo máximo declarado, para cadastrar uma chave, rodar uma equipe pequena, gerar uma imagem e ver o custo. Registre por provedor o que foi testado.
12. **Pessoas**: cinco tarefas sem ajuda. Se ninguém puder, marque como não testado.

## Construir

- Matriz dos 23 pedidos: etapa, tela, prova e situação. O que só passou contra servidor de contrato é dito assim.
- Correção de todo defeito que impeça um roteiro, com teste que o reproduza, na etapa de origem e em commit próprio. Depois, a rodada recomeça.
- Prontidão por ambiente, com o que falta. A liberação é humana.

## Pronto quando

- Os roteiros 1 a 9 passam em uma rodada só.
- O exame de segurança não deixa problema alto ou médio aberto.
- Nenhuma chamada saiu para serviço pago durante os testes automáticos.
- O retrato da homologação e da produção do usuário é igual ao da 143.
- A matriz não tem item sem prova ou sem justificativa.

## Commit

`test(forgeia): [169] ensaiar equipes, fluxos e provedores nos três ambientes`
