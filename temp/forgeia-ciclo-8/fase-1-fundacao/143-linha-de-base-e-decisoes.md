# 143 · Linha de base e decisões

Fase 1 · Depende de: nada · Pedidos 20 e 22

## Objetivo

Saber de onde se parte, registrar o que o usuário decidiu e alinhar as regras do repositório, para que nenhuma etapa seguinte pare por contradição.

## Ponto de partida

- AGENTS.md proíbe serviço pago, credencial e envio ao Git remoto. As decisões 1, 2, 3 e 7 do mestre mudam isso, só dentro deste ciclo.
- `docs/decisoes.md` lista as decisões vigentes e as substituídas. O ciclo anterior terminou com 25 pedidos atendidos e 2 parciais.
- Limites conhecidos estão em `docs/historico/ciclo-7/relatorio-final.md`.

## Construir

1. **Decisões.** Em `docs/decisoes.md`, acrescente a seção do ciclo 8 com as sete decisões e os limites do mestre, a data e o que cada uma substitui. Mova as substituídas para a tabela própria.
2. **AGENTS.md.** Ajuste somente estas regras, sem afrouxar as demais:
   - serviço pago e credencial de provedor: permitidos apenas quando o próprio usuário cadastra a chave na tela, em homologação ou produção, com teto de gasto. Agente nunca digita, lê nem pede chave;
   - acesso à internet do produto: só pelo serviço de saída, para destino aprovado;
   - Git remoto: só na etapa 171, nas condições da decisão 7;
   - documentação pública pode ser consultada.
   Mostre o trecho antes e depois no registro da etapa.
3. **Cópias.** Faça e teste a cópia da simulação com `recovery38`. Para a homologação e a produção do usuário, tire só o retrato de leitura: esquema, contagens e volumes. Ele será comparado na etapa 169.
4. **Regressão inicial.** Rode as suítes de serviço e de tela da lista `tests/simulacao141.txt` e registre o que passa e o que já falha. `devkit68` falha desde antes.
5. **Mapa do que existe para cada pedido.** Em `docs/ciclo-8/mapa.md`, para cada um dos 23 itens do LEIA-ME: módulos, tabelas, telas e testes atuais; o que atende; o que falta; o que será estendido. Marque onde dois módulos tratam do mesmo assunto, como `mem107` e `memories`, `orch58` e `delegation`, `gateway61` e `connections`, `connectors` e `api59`.
6. **Inventário de recursos**, gerado do código: telas, partes, operações e rotas. É a lista que a etapa 171 usa para provar que nada sumiu.
7. **Lista única de pacotes.** Levante o que o ciclo inteiro precisa e apresente de uma vez: nome, versão, licença, tamanho, motivo, etapa e onde entra. Espere pelo menos Tailwind CSS e o que os componentes livres do TailGrids exigirem, um desenhador de grafo e a extensão `pgvector` para PostgreSQL 17. Só licenças MIT, ISC, BSD, Apache 2.0, PostgreSQL ou equivalentes. Para cada pacote, diga o que acontece se ele for recusado.

## Pronto quando

- `docs/decisoes.md` e AGENTS.md não se contradizem, e `tests/docs118.py` e `tests/guarda142.py` passam.
- A cópia da simulação foi restaurada com inventário igual.
- O mapa cobre os 23 itens e o inventário é gerado por comando, com o mesmo resultado em duas execuções.
- A lista de pacotes está pronta para o usuário decidir ao fim da fase.
- Nenhum dado do usuário mudou.

## Commit

`docs(forgeia): [143] registrar decisões do ciclo 8 e a linha de base`
