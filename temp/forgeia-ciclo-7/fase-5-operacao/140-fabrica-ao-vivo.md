# 140 · Fábrica ao vivo

Fase 5 · Depende de: 139 · Pedido 8

## Objetivo

Ver os agentes trabalhando como em um escritório: quem recebe, quem passa, quem pensa, quem espera uma pessoa. Cada animação corresponde a um fato registrado.

## Ponto de partida

- `Office.jsx` desenha mesas em SVG com mãos em movimento e doze estados, mas `office.py` só calcula alguns, a partir da situação do trabalho. A troca entre agentes não é desenhada.
- Os eventos chegam por SSE em `live.py`. A tela busca o quadro inteiro a cada evento.
- Já existem modo lista, reprodução histórica, movimento reduzido, congelamento fora da área visível e modo TV. Preserve.

## Construir

1. **Estados com origem definida:**

   | Estado | Fato que o origina | Animação |
   |---|---|---|
   | Ocioso | Ativo, sem trabalho | Postura relaxada |
   | Recebendo | Atividade atribuída | Documento chega à mesa |
   | Lendo | Entrada aberta | Folheia |
   | Pesquisando | Busca em base ou fonte | Lupa e estante |
   | Pensando | Chamada ao motor em curso | Balão com pontos |
   | Trabalhando | Produzindo ou usando ferramenta | Digita; ícone da ferramenta |
   | Conversando | Mensagem ou conversa | Balão entre os dois |
   | Passando | Delegação ou entrega | Documento vai de uma mesa à outra |
   | Com dúvida | Pergunta registrada | Interrogação; mão levantada |
   | Aguardando aprovação | Decisão humana pendente | Documento na bandeja do responsável |
   | Revisando | Correção após devolução | Marca de revisão |
   | Pausado, Bloqueado, Falha | Situação da execução | Postura e símbolo próprios |
   | Concluindo | Entrega aceita | Sinal breve |

2. **Eventos que faltam:** faça worker e orquestrador emitirem início e fim de cada fase, com agente, atividade, origem, destino e horário. São fatos da execução, sem conteúdo sensível nem raciocínio interno. Fase curta permanece visível por um tempo mínimo na tela, sem alterar o registro.
3. **Atualização por diferença** a partir do evento, com cursor, reconexão e recuperação do que se perdeu. Nada de refazer o quadro inteiro.
4. **Cenário** por fábrica, escritório e setor, com mesa do chefe, bandeja do responsável humano, fila e biblioteca. Os setores vêm do cadastro. Ampliar, arrastar e centralizar no agente.
5. **Passagem de trabalho** desenhada como trajeto entre mesas, com fila de animações para rajadas. Entre setores diferentes, sai pela porta de um e chega ao outro.
6. **Clique no agente:** o que faz, há quanto tempo, últimas passagens, chefe, responsável e links para a atividade e o monitor. Sem formulário administrativo dentro da cena.
7. **Linha do tempo lateral** em texto com os mesmos fatos, filtrável. Serve de alternativa acessível e de prova do que foi animado.
8. **Visual:** personagens com traços e roupas por profissão, cores legíveis nos dois temas e estado sempre com texto e símbolo, não só cor. Use SVG e CSS já presentes; não baixe biblioteca de animação.
9. **Muitos agentes:** agrupe por setor, pagine salas e anime só o visível. Meça com 100 agentes.
10. **Desconexão:** a cena congela e avisa. Não continua animando como se estivesse viva.
11. **Demonstração** só na simulação, sempre identificada. Fábrica vazia mostra o escritório sem ninguém e o convite para cadastrar agentes.
12. **Modo TV** sem login de pessoa e sem nomes ou textos de atividade, como hoje.

## Pronto quando

- Uma demanda real de ensaio percorre orquestrador, dois agentes, dúvida, resposta, devolução, revisão e aprovação. A sequência animada é comparada, por teste, com os eventos gravados.
- Cada estado da tabela foi provocado e capturado. Estado sem fato correspondente não aparece.
- Derrubar a conexão, reiniciar a API e voltar recupera a cena sem pular nem repetir passagem.
- Com 100 agentes e rajada de eventos, a página continua utilizável, com quadros por segundo e memória registrados.
- Movimento reduzido troca trajetos por mudança de texto e realce. Leitor de tela acompanha pela linha do tempo sem excesso de avisos.
- Monitor de escritório só vê o seu alcance.

## Commit

`feat(operacao): [140] animar a fábrica ao vivo a partir de eventos reais`
