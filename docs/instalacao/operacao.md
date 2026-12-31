# Operação

Tarefas de quem mantém um ambiente no ar. Os comandos rodam na pasta do projeto, com `FORGEIA_ENV` definido:

```sh
export FORGEIA_ENV=staging
```

Troque `staging` por `simulation` ou `production` conforme o ambiente.

## Comandos

| Comando | Faz | Altera dados |
|---|---|---|
| `sh start-vm` | Liga a máquina virtual. Necessário depois de reiniciar o Mac | Não |
| `sh lab32 validate` | Confere a configuração | Não |
| `sh lab32 up` | Aplica a versão construída e sobe. Mantém os cadastros | Só o esquema |
| `sh lab32 up --zerar` | ⚠️ [Apaga a base da homologação](manter-ou-zerar.md) | Sim |
| `sh lab32 health` | Situação de cada serviço | Não |
| `sh lab32 portal` | Abre o endereço. Fica no terminal até Ctrl+C | Não |
| `sh lab32 convite` | Convite do dono, em base sem dono | Troca o convite anterior |
| `sh lab32 recuperar` | Código para o dono definir outra senha. Com mais de um dono, acrescente o login | Não até o código ser usado |
| `sh lab32 rotate-tls` | Prepara outro certificado. Entra no próximo `up` | Não |
| `sh lab32 workers N` | Quantos executores de agentes sobem, de 1 a 4. Vale no próximo `up` | Não |
| `sh lab32 ponte-ia` | Abre a [ponte pessoal com o Claude Code](../manuais/inteligencia/modelos.md#ponte-pessoal-com-claude-code). Fica no terminal até Ctrl+C | Não |
| `sh lab32 stop` | Para os serviços | Não |

⚠️ Nunca use `docker compose down -v` nem `docker volume rm` nestes ambientes. Eles apagam o banco sem cópia.

## Serviços

| Serviço | Papel |
|---|---|
| `web` | Portal e única porta de entrada |
| `api` | Regras, permissões e gravação |
| `worker` | Executa o trabalho dos agentes |
| `db` | Banco PostgreSQL |
| `data48` | Banco de leitura para as consultas de exemplo. Só na simulação |
| `migrate` | Atualiza o esquema e termina |
| `office66` | Documentos. Opcional fora da simulação |
| `montagem` | Confere e monta imagem, áudio e vídeo. Sem rede e com até 640 MB de memória |
| `tools67` | Verificação de código. Opcional fora da simulação |
| `saida` | Único serviço com internet. Leva pedidos aos destinos cadastrados e guarda as chaves cifradas. Só em homologação e produção |
| `navegador` | Navegador dos agentes, um pedido por vez. Opcional fora da simulação. Precisa de 450 MB livres |
| `mcp60` | Servidores MCP locais, sem rede. Os de exemplo só existem na simulação |

Um serviço que cai por erro ou falta de memória volta sozinho, até dez vezes. Um serviço parado por pessoa continua parado.

## Atualizar

1. Copie: `sh recovery38 backup`, depois `sh recovery38 test REF`.
2. Construa: `sh lab32 build`. Se aparecer `A imagem do banco ainda não existe nesta versão`, rode uma vez, com internet: `sh lab32 build --rede`.
3. Suba na ordem simulação, homologação e produção, conferindo cada uma: `sh lab32 up && sh lab32 health`.
4. Feche e abra o portal de cada ambiente.

## Voltar a versão

O esquema do banco só avança. A versão anterior do programa só serve se aceitar o esquema atual.

1. Escolha a versão anterior do código com quem cuida do repositório. Não descarte alterações de outras pessoas.
2. `sh lab32 build` e `sh lab32 up`.
3. Se os dados também precisam voltar, use [restaurar](#restaurar).

## Copiar

| Comando | Faz |
|---|---|
| `sh recovery38 init` | Cria a chave das cópias. Uma vez por ambiente |
| `sh recovery38 backup` | Copia o banco, cifrado e assinado. Mostra o `ref` |
| `sh recovery38 test REF` | Confere a assinatura e prova que cópia cortada ou sem chave é recusada |
| `sh recovery38 list` | Lista as cópias e indica as com mais de 30 dias. Não apaga nenhuma |
| `sh recovery38 schedule` | Copia a cada hora enquanto o terminal estiver aberto |

As cópias ficam em `.local/recovery/`, no mesmo disco. Leve uma cópia e a chave para outro lugar.

A cópia tem o banco inteiro, com cadastros, decisões e arquivos produzidos. Não tem as chaves da instalação, certificado nem sessões abertas. As chaves de provedor vão cifradas, sem o que as abre: em outra instalação, cada conexão pede que a chave seja cadastrada de novo.

## Restaurar

```sh
sh recovery38 restore REF
```

Resultado esperado: `Restauração verificada`, com o nome do banco criado e a quantidade de comparações iguais.

A cópia abre em um banco separado, parado e sem rede. O ambiente em uso não muda. Trocar o banco em uso pela cópia não tem comando pronto: é decisão de Operações, com o ambiente parado.

A tela **Sistema → Cópia e recuperação** mostra a data da última cópia e avisa quando ela falta ou passa de 70 minutos.

## Diagnóstico

| Sintoma | Causa provável | O que fazer |
|---|---|---|
| `Esta pasta não é a raiz do ForgeIA Lab` | Pasta errada | No VS Code, Terminal → Novo terminal abre na pasta certa. Em outro terminal, digite `cd ` e arraste a pasta do projeto para a janela |
| Não sei o que falta neste computador | Computador novo, reiniciado ou pasta movida | `sh dispositivo staging`. Ele só confere e mostra o próximo comando |
| `A máquina virtual travou` | Pode ser disco desconectado com ela ligada | `(. ./env.sh && colima stop --profile forgeia-lab --force)` e depois `sh start-vm` |
| `A máquina virtual em … é do projeto em …` | A pasta foi copiada no mesmo computador | Use a original. Para a cópia ter outra, apague nela só `.local/vm-local` |
| `db-1 is unhealthy` ou `No space left on device` | Disco da máquina virtual cheio | `sh dispositivo`. Depois `(. ./env.sh && colima stop --profile forgeia-lab)` e `sh start-vm 60`. Os dados continuam lá |
| `Socket exclusivo indisponível` | Máquina virtual parada | `sh start-vm` |
| `Informe FORGEIA_ENV e prepare…` | Falta a variável ou a ação não existe | `export FORGEIA_ENV=simulation`, `staging` ou `production` |
| `Configuração ambígua` | Outra variável `FORGEIA_…` ou `DEBUG` no terminal | Abra um terminal limpo |
| `Perfil não preparado` | Primeira vez deste ambiente | `sh lab32 prepare` |
| `Imagem inválida` ou arquivo `python.id` ausente | Imagens não construídas | `sh lab32 build` |
| `A imagem do banco ainda não existe nesta versão` | A versão nova usa outra imagem do banco | Uma vez, com internet: `sh lab32 build --rede` |
| `Falta construir a imagem` | A imagem ainda não foi construída neste Mac | Uma vez, com internet: `sh lab32 build --rede` |
| O endereço não abre | Portal fechado | `sh lab32 portal` em um terminal próprio |
| A tela fica em “Carregando…” depois de atualizar | Portal aberto com o programa anterior | Ctrl+C no portal e `sh lab32 portal` |
| Página de status com alerta | Banco parado ou executor sem sinal | `sh lab32 health` e depois `sh lab32 up` |
| `Muitos pedidos em pouco tempo` | Mais de 600 pedidos por minuto na mesma sessão | Espere um minuto |
| `A plataforma está ocupada agora` | Muitas consultas pesadas ao mesmo tempo | Nada foi gravado. Espere alguns segundos e repita. Se continuar, veja a memória e os [registros](#registros) da API |
| Alguém gravou antes de você | Dois acessos ao mesmo registro | Atualize a tela e repita |
| `O serviço de saída não está no ar` | O serviço `saida` caiu ou foi parado. O resto continua funcionando | `sh lab32 health` e depois `sh lab32 up` |
| `Destino divergente` | O banco não é o deste ambiente | Pare e chame Operações. Não troque volumes à mão |
| O navegador recusa o certificado | Venceu, depois de 7 dias | `sh lab32 rotate-tls && sh lab32 up` |

## Registros

```sh
(. ./engine.sh && docker logs --since 1h forgeia33-staging-api-1)
(. ./engine.sh && docker logs --since 1h forgeia33-staging-worker-1)
(. ./engine.sh && docker logs forgeia33-staging-web-1 2>&1 | grep 'proxy 502')
```

O nome é `forgeia33-` + ambiente + serviço. Os registros trazem hora, pessoa por identificador, situação e código do pedido. Não trazem conteúdo nem senha.

O que cada pessoa fez na plataforma está em **Governança → Trilha de registros**.

## Instância descartável

Homologação ou produção vazia, para teste, com porta, banco e chaves próprios. Não toca nos três ambientes.

```sh
sh instancia criar staging ensaio
sh instancia listar
sh instancia portal ensaio
```

`portal` fica no terminal. A porta, entre 4300 e 4399, aparece em `listar`. Em outro terminal, gere o convite:

```sh
sh instancia convite ensaio
```

| Comando | Faz |
|---|---|
| `sh instancia subir ensaio` | Aplica a versão construída e mantém os dados |
| `sh instancia recuperar ensaio` | Código para o dono definir outra senha |
| `sh instancia remover ensaio` | ⚠️ Apaga a instância, as cópias e as chaves dela |

O nome tem de 4 a 16 letras minúsculas ou números. Para usar um comando de ambiente em uma instância, informe as duas variáveis:

```sh
FORGEIA_ENV=staging FORGEIA_INSTANCIA=ensaio sh lab32 up --zerar
```

## Rotina sugerida

| Quando | O que conferir |
|---|---|
| Todo dia | Página de status, trabalhos com falha em **Acompanhar → Monitor de agentes** e data da última cópia |
| Toda semana | Certificado, espaço em disco e restauração de uma cópia |
| Todo mês | Usuários sem uso, cópias com mais de 30 dias e volume do banco |

Testes automáticos criam registros. Rode-os só na simulação ou em instância descartável.
