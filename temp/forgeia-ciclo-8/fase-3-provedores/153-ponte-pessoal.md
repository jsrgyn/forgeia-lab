# 153 · Ponte pessoal com Claude Code e Codex

Fase 3 · Depende de: 151 · Pedido 2

## Objetivo

Permitir que o dono do computador use a própria assinatura, pelo programa oficial, sem que a plataforma toque no login dele.

## Primeiro, os termos

Antes de escrever código, releia as páginas de termos e de uso sem interação do [FONTES.md](../FONTES.md) e escreva no registro: o que é permitido, o que é proibido, trecho curto, endereço e data. A regra da Anthropic proíbe que um produto encaminhe pedidos com a assinatura **em nome de usuários**. O uso previsto aqui é o de uma pessoa, na própria máquina, para o próprio trabalho.

Se a leitura não sustentar esse uso para um dos programas, **não implemente a ponte dele**. Entregue a explicação na tela, aponte a chave de API e valide a etapa com essa conclusão. Na dúvida, apresente o texto ao usuário e espere.

## Ponto de partida

- `connections.py` lista esses programas como "Interativo externo", sem chamada.
- `ponte.py` mostra um processo no Mac que conversa com um contêiner sem abrir porta para fora. O `claude` está instalado no Mac. O `codex`, não.

## Construir, se permitido

1. **Comando próprio**, `sh lab32 ponte-ia`, que o usuário abre e fecha no terminal. Fechou, acabou. Nada inicia sozinho.
2. **Programa oficial sem modificação**, encontrado no caminho padrão e com versão mostrada. O login é feito pelo usuário, no próprio programa. A ponte não lê arquivo de credencial, chaveiro, variável de token nem a pasta de configuração, e não oferece botão de login.
3. **Só para uma pessoa.** A ponte se liga à conta de quem a abriu, com um código de uso único mostrado no terminal. Só atende trabalho pedido por essa pessoa. Pedido de outra pessoa, de cliente da API, de A2A ou de agenda automática é recusado.
4. **Só texto.** O programa roda sem ferramentas, sem acesso a arquivos do projeto, em pasta vazia e temporária, com tempo e tamanho limitados, um pedido por vez.
5. **Mesmo contrato da 151**, com capacidade reduzida e declarada. O consumo aparece como "assinatura pessoal, sem valor informado", nunca como zero.
6. **Desligada por padrão**, permitida em homologação, e em produção só por decisão do dono, com o texto dos termos na tela. A simulação não a oferece.
7. **Limite da assinatura atingido**: o trabalho espera, com o motivo. Nada passa para uma conexão paga sem que a pessoa escolha.

## Pronto quando

- A conclusão sobre os termos está escrita, por programa, com endereço e data.
- Se implementada: um programa falso, no lugar do oficial, prova o caminho completo e as recusas dos itens 3 e 4. Uma busca no código prova que nenhum caminho de credencial é lido.
- O teste com o programa real é feito pelo usuário, com roteiro escrito. Sem ele, o registro diz que não foi testado.
- Se não implementada para algum: a tela explica e oferece o caminho da chave.

## Commit

`feat(ia): [153] ligar a ponte pessoal aos programas oficiais` ou `docs(ia): [153] registrar por que a ponte pessoal não foi ligada`
