# 144 · Configuração por escopo e isolamento de muitas fábricas

Fase 1 · Depende de: 143 · Pedidos 12, 13 e 21

## Objetivo

Uma regra só para responder "qual configuração vale aqui?". A fábrica define o padrão, o setor ajusta, a equipe e o agente especializam. Modelo, provedor, teto, memória, ferramenta e autonomia usam o mesmo mecanismo.

## Ponto de partida

- A RLS já isola fábricas, e a 125 trouxe alcance por escritório, setor e agente. Não há limite de uma fábrica por instância.
- Cada módulo resolve o alcance do seu jeito: `gov116` pela política mais restritiva, `fin112` por cadeia de limites, `mem107` com três alcances, `rag81` com sete, `skills` com oito.
- A gravação usa uma trava por organização (ADR 2).

## Construir

1. **Cadeia única de escopos**: Instância → Fábrica → Escritório → Setor → Equipe de agentes → Orquestrador → Agente → Tarefa. Um serviço recebe o lugar e devolve o valor efetivo **e de onde ele veio**.
2. **Dois modos de herança**, declarados por parâmetro:
   - *mais específico vence*: modelo, temperatura, idioma, persona, modo verboso;
   - *mais restritivo vence*: teto de gasto, limite de voltas, ferramentas, classe de dado, autonomia, provedores permitidos. Um nível abaixo nunca amplia o que o de cima negou.
3. **Travar para baixo.** Quem cuida da fábrica pode marcar um valor como fixo. Os níveis abaixo mostram o valor e quem o fixou.
4. **Ligue os módulos existentes** a esse serviço sem mudar resultados já aprovados. Onde o alcance atual for diferente, mapeie e prove com teste que o valor efetivo é o mesmo.
5. **Tela "Configuração efetiva"** na ficha da fábrica, do setor, da equipe e do agente: parâmetro, valor, origem e atalho para mudar. É a mesma visão em todo lugar.
6. **Isolamento entre setores.** Por padrão, memória, conhecimento, conexão e entrega de um setor não aparecem para agente de outro. Compartilhar é um ato registrado, com origem, destino, motivo, prazo e aprovação de quem responde pelo setor de origem.
7. **Muitas fábricas.** Prove com pelo menos 20 fábricas, cada uma com vários setores, orquestradores e agentes. Gravar em uma não faz outra esperar. Corrija trava ou índice global que apareça.

## Pronto quando

- Uma tabela de casos cobre cada parâmetro nos dois modos, inclusive nível vazio, valor fixado, setor inativo e agente que muda de setor.
- Consulta direta ao banco, API e tela concordam: fábrica A não lê B, e setor A não lê B sem compartilhamento aprovado. Encerrar o compartilhamento vale na próxima leitura.
- Os testes de `gov116`, `fin112`, `mem107`, `rag81`, `skills` e a matriz da 125 continuam passando.
- Com 20 fábricas gravando ao mesmo tempo, o tempo do meio não passa do dobro do medido com uma. Os números ficam no registro.
- Cópia e restauração iguais com as tabelas novas.

## Commit

`feat(cadastros): [144] resolver configuração por escopo e isolar setores`
