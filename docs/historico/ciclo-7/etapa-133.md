# 133 · Agente como profissional

- Estado: validada localmente em 2026-12-26 (America/Sao_Paulo).
- Base: commit da etapa 134, branch `forgeia/ciclo-7-119-142`. A ordem da fase é 132, 134, 133.

## O que mudou

| Item | Onde |
|---|---|
| Código único `AG-XXXXXX`, derivado do identificador que já existia. O nome pode se repetir | [roster.py](../../../apps/api/roster.py) |
| Cadastro em sete passos, com rascunho a cada passo e atalhos para criar setor, orquestrador e pessoa | [Agentes.jsx](../../../apps/web/Agentes.jsx) |
| Catálogo de 17 profissões, com outras criadas pelo administrador. Separado do tipo de execução da fila | [profissoes.py](../../../apps/api/profissoes.py) |
| Habilidades, ferramentas, bases e documentos escolhidos entre registros publicados | roster.py |
| Conferência com o que falta, acesso efetivo e exercício antes de ativar | roster.py, Agentes.jsx |
| Organograma, com recusa de ciclo e de chefia de nível inferior | roster.py, Agentes.jsx |
| Situações Rascunho, Em avaliação, Ativo, Pausado, Encerrando e Inativo | roster.py |
| Versão do cadastro: trabalho começado termina com a versão em que começou | [bindings82.py](../../../apps/api/bindings82.py), [main.py](../../../apps/worker/main.py) |
| Autonomia e aprovações do agente só restringem | [gov116.py](../../../apps/api/gov116.py) |
| Duplicar sem credencial, histórico, exercício nem aprovação | roster.py |
| Agentes de exemplo com setor e chefia, sem trocar identificador nem histórico | [agentes.py](../../../apps/api/sementes/agentes.py) |
| Listas de outros módulos mostram nome, profissão, setor e código quando o nome se repete | 20 módulos da API |

Nenhuma tabela nova. O cadastro continua no registro de eventos, e o cadastro antigo é lido sem conversão.

## Decisões

- O primeiro orquestrador do setor responde só à pessoa responsável. Os outros precisam de chefia ativa.
- Nome, cor, apresentação, setor, chefia, responsável, turno, capacidade e prioridade valem na hora. O que muda o trabalho espera a próxima versão, o exercício e a ativação.
- A base escolhida no cadastro vira pedido de ligação ao ativar. Outra pessoa aprova, como na etapa 134.
- Quem escreve o nome de um agente repetido em outra tela recebe um aviso para usar o código.

## Defeitos achados e corrigidos

- Conferir o cadastro, ou listar quem pode responder por um item, trocava a pessoa da transação e não devolvia. As gravações seguintes do mesmo pedido corriam no banco em nome de outra pessoa. O segundo caso vinha da etapa 134. Três testes agora conferem isso em toda operação.
- A Prontidão repetia a mesma causa em dois avisos.
- Quem cuida de um só setor não conseguia ativar o agente dali quando a chefia ficava em outro setor. Agora a chefia que o agente já tem é reconhecida.
- Quem cuida só de agentes escolhidos recebia "falta escolher o setor" para um agente que já tinha setor. A lotação do próprio agente agora é lida, sem mostrar o resto do setor.

## Como repetir

```sh
. ./engine.sh
sh instancia criar staging ensaio
python3 -B tests/agentes133.py ensaio
sh instancia remover ensaio && sh instancia criar staging ensaio
node tests/tela133.mjs ensaio
```

## Resultado

| Critério | Resultado |
|---|---|
| Dois agentes João em setores diferentes: fila, eventos, conversas, custo e transferência | Aprovado (`agentes133`); na tela, `tela133` |
| Do zero ao ativo pela tela em instância vazia, só com atalhos | Aprovado (`tela133`, `tela130`) |
| Sem setor, chefia ou responsável não ativa, e a mensagem diz o que falta | Aprovado (`agentes133`, `tela133`) |
| Persona e profissão não ampliam permissão | Aprovado com ferramenta não concedida (`agentes133`) |
| Responsável suspenso impede ativação e gera alerta | Aprovado (`agentes133`, `tela133`) |
| Agentes de exemplo migrados | 27 em Aurora e 12 em Boreal, com identificadores e histórico iguais |
| Larguras, contraste, nomes e alvos | Aprovados nas cinco larguras |
| Alcance por setor e por agente escolhido | Aprovado (`matriz125`, instância) |
| Suítes de serviço na simulação | profiles83, design49, databases48, sql85, inbox42, rag81, rag82, mem107, google83, kits57, orch58, service40, personas88, chat110, cat115, env95, library83 e gov116 |
| Telas na simulação | tela40, 42, 48, 49, 52, 53, 57 a 60, 69, 81, 82, 83, 83b, 83c, 85, 88, 89, 107, 110, 115, 116, 129 e 134, telas129 e limites131 |
| Instância vazia | tela124, tela125, tela130, tela133, sessao124, usuarios126, status127, menu127, listas128, dependencias130, estrutura132, saberes134, essencial122, trabalho122, vazio121 e zerar121 |

Na primeira passada, sete roteiros falharam. `profiles83`, `inbox42` e `tela49` disputavam os mesmos dados com outros testes e passaram sozinhos. `service40` precisa rodar fora do contêiner. `cat115`, `orch58` e `tela53` esperavam o cadastro antigo e foram ajustados: o agente que chega de outro projeto agora nasce Rascunho, e o nome repetido vem com o código. A matriz achou os dois defeitos de alcance descritos acima.

## Limites

- As instruções livres ficam registradas na versão usada em cada trabalho. Os motores de hoje seguem as regras aprovadas e ainda não leem esse texto.
- O motor de IA escolhido é uma preferência. Ele vale quando estiver ligado aos trabalhos.
- O pacote de transferência entre ambientes não leva as escolhas locais do agente, como habilidades e ferramentas. Elas são refeitas no destino.
- O turno é só descrição.
- Os roteiros antigos `ciclo17`, `ciclo26`, `roster17`, `tela17` e `tela29` são da pilha de ciclos anteriores e não foram adaptados.

## Reversão

`git revert` do commit desta etapa. A versão anterior ignora os campos novos e volta a recusar nomes repetidos em cadastros novos. Agentes em Rascunho aparecem lá como não ativos.
