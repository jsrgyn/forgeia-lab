# Monitor de agentes

- **Público:** quem responde por agentes, setores ou pela fábrica
- **Menu:** Acompanhar → Monitor de agentes
- **Situação:** real no laboratório. Só consulta

Mostra o que cada agente faz agora, o que entregou, onde falhou e o que se repete. Você vê os agentes que o seu acesso alcança.

## Passos

1. Escolha o período e filtre por situação, setor, responsável ou alerta.
2. Abra o agente. O **Resumo** começa pelo que merece atenção.
3. Em **Atividades**, clique em **Ver passo a passo** para seguir uma delas do recebimento à decisão.
4. Para agir, use **Abrir o cadastro** ou o endereço da atividade. O monitor não muda nada.

## As abas

| Aba | O que mostra |
|---|---|
| **Resumo** | Alertas, trabalho em aberto, números do período e o que você pode fazer |
| **Atividades** | Cada trabalho, com duração, tentativas, arquivos e decisão da pessoa. O endereço leva à entrada e ao resultado |
| **Passo a passo** | O que o agente recebeu, leu, consultou, usou, perguntou, passou e entregou, e como foi avaliado |
| **Erros e repetições** | Causa provável, texto do erro, o que foi feito depois e repetições encontradas |
| **Qualidade** | Resultado por versão do cadastro, motivos de devolução e avaliações |
| **Comparar** | Dois agentes da mesma função, ou duas versões do mesmo agente, com as mesmas contas |
| **Registros técnicos** | Todos os fatos, com filtro por nível, demanda ou execução e texto |

## Situações

| Situação | O que a originou |
|---|---|
| **Recebendo** | O trabalho está na fila do agente |
| **Lendo** | A tentativa começou |
| **Pesquisando** | Consultou as bases ligadas a ele |
| **Pensando** | Chamou o motor de IA |
| **Trabalhando** | Produz o resultado ou usa uma ferramenta |
| **Revisando** | Corrige uma entrega devolvida |
| **Conversando** | Respondeu em uma sala nos últimos 2 minutos |
| **Passando** e **Concluindo** | Acabou de entregar ou de ter a entrega aceita |
| **Com dúvida** | Fez uma pergunta e espera |
| **Aguardando aprovação** | Entregou e espera uma pessoa |
| **Falha** e **Bloqueado** | Parou por erro ou por falta de condição |
| **Pausado** | Uma pessoa pausou |
| **Ocioso** | Não há trabalho com ele |

## Números

Cada número traz a conta e quantos casos entraram nela. **Amostra pequena** avisa que os casos são poucos para concluir. **Sem dado** quer dizer que nada aconteceu, e não zero. O motor local das execuções não registra preço: o custo só aparece para chamadas de IA registradas com o nome do agente.

## Alertas

Quem responde pelo agente recebe um aviso em [Minhas atividades](atividades.md) quando há:

- falhas seguidas, em atividades diferentes, sem nenhuma entrega no meio;
- repetição: mesma entrada com o mesmo resultado na mesma demanda, tarefa delegada de volta, tentativas esgotadas ou tempo além do limite;
- fila parada;
- queda na aprovação da primeira entrega.

O alerta mostra os fatos e o limite. O mesmo aviso só se repete depois do intervalo configurado. Operações e administradores mudam os limites em Cadastros da fábrica → Agentes → **Limites dos alertas**.

## Privacidade

- Senhas, chaves, e-mails e documentos que aparecem em mensagens de erro são trocados por **[oculto]** antes de gravar.
- O texto do trabalho fica na atividade, com as regras dela. O raciocínio do modelo não é guardado.
- **Exportar CSV** exige a permissão Exportar, leva só o que o filtro mostra e fica registrado.
- A consulta alcança 90 dias.
