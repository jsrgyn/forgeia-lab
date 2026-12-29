# 158 · Ferramentas e permissões

Fase 4 · Depende de: 156 e 157 · Pedido 11

## Objetivo

Uma forma só de criar, liberar e usar ferramentas: prontas, configuradas pela tela ou próprias. A permissão é desenhada, e não deduzida da descrição.

## Ponto de partida

- `kits57.py` tem ferramenta com risco, executor, esquema e autorização. `library.py`, `connectors.py`, `api59.py` e `central60.py` cadastram ou chamam ferramentas cada um do seu jeito.
- O executor isolado de `ci93`, `tools67` e `runtimes53` já roda código sem rede.

## Construir

1. **Classe base única**: nome, descrição que o agente lê, esquema de entrada, esquema de saída, risco (leitura, escrita local, efeito externo), escopos exigidos, tempo, tamanho, custo, se pode repetir sem efeito duplo e a função. Uma ferramenta própria nasce de um arquivo na pasta do projeto, com teste, e só aparece depois de revisada.
2. **Um registro** reúne as ferramentas dos módulos atuais, sem duplicar cadastro. As telas antigas apontam para ele.
3. **Permissão em camadas**, todas conferidas no servidor a cada chamada: a ferramenta existe e está ativa; a fábrica a liberou; o setor não a bloqueou; o agente a recebeu; a tarefa a permite; os argumentos respeitam os limites; a política de autonomia decide se executa, pede aprovação ou só simula.
4. **Limites por argumento**: pastas, domínios, tabelas, destinatários, valor máximo. São regra da permissão, não texto na descrição.
5. **Aprovação no meio**: ferramenta que exige pessoa pausa o agente, mostra o que será feito com os argumentos exatos, e a aprovação vale só para aquela chamada. Mudou o argumento, pede outra.
6. **Conjunto pronto**, sem saída de rede:
   - *arquivo*: listar, ler e gravar em uma área da tarefa, com os arquivos da fábrica como leitura;
   - *busca*: conhecimento, memória e registros permitidos ao agente;
   - *código*: executar Python ou JavaScript no executor isolado, sem rede, com limite de tempo, memória e tamanho;
   - *dados*: calcular, converter e validar contra esquema;
   - *equipe*: delegar e perguntar a um colega, só com delegação ligada.
7. **MCP, API, banco, navegador e mensagens** entram pelo mesmo contrato nas etapas 165 e 166. Prepare os tipos e deixe-os indisponíveis com o motivo.
8. **Registro por chamada**: quem, qual versão, argumentos sem segredo, resultado resumido, efeito, tempo e custo.
9. **Ferramenta que falha** devolve ao agente um erro útil. Ela conta no limite de tentativas e não derruba a equipe.

## Pronto quando

- Uma ferramenta própria de exemplo é criada, testada, revisada, liberada para um agente e usada por ele. Outro agente do mesmo setor não a usa.
- Cada camada do item 3 tem um teste que a nega sozinha, com o motivo certo.
- Descrição que afirma "pode ser usada por todos" ou um pedido do modelo por ferramenta não liberada não têm efeito.
- Caminho com `..`, atalho para fora, código que tenta rede, laço sem fim e saída enorme são contidos.
- Repetir a chamada depois de uma queda não repete efeito.
- As ferramentas atuais dos kits e da biblioteca continuam funcionando pelo registro único.

## Commit

`feat(ferramentas): [158] unificar ferramentas com permissão por chamada`
