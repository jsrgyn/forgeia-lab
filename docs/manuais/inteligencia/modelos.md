# Conexões e modelos

Cadastre de onde vêm os modelos de IA e que tipo de trabalho cada um pode fazer.

Menu: **Inteligência artificial → Conexões e modelos**.

| Aba | Situação |
|---|---|
| Conexões | real em homologação e produção. Na simulação só existe o **Simulador**, com respostas ensaiadas |
| Modelos locais | opcional. Depende de um servidor de modelos nesta máquina |
| Gateway | só na simulação |

Cadastrar uma conexão não muda quem responde às tarefas. Em homologação e produção, quem responde é o motor local por regras. Ele copia regras aprovadas e cita fontes. Trabalho que exige um modelo fica à espera, com o motivo.

## Quem pode

| Aba | Ver | Gravar |
|---|---|---|
| Conexões, Gateway | Administrador, Operador, Suporte, Auditor | cadastros: Administrador. Pedidos no gateway: também o Operador |
| Modelos locais | os perfis acima, Curador de conhecimento, responsáveis e monitores | Administrador e responsáveis por escritório, setor ou agentes |

## Aba Conexões

Uma conexão junta tudo de um provedor: chave, teto de gasto, quem pode usar e modelos liberados. Pode haver várias do mesmo provedor.

Provedores: OpenAI, Anthropic, Gemini Developer, DeepSeek, Mistral, Groq, xAI, OpenRouter, Cohere e ElevenLabs. **Outro, compatível com OpenAI** serve para um endereço seu ou um servidor deste Mac.

Codex com ChatGPT e Claude Code usam o login de uma pessoa. Eles não atendem agentes.

### Cadastrar

1. Abra **Inteligência artificial → Conexões e modelos → Conexões**.
2. Escolha **Cadastrar conexão**.
3. Escolha o **Provedor** e leia o que ele faz com os dados.
4. Dê um **Apelido**.
5. Cole a chave no campo **Chave**. Se preferir, deixe vazio e cadastre depois.
6. Confira **Válida até**.
7. Defina o **Teto por mês** e a moeda. Use a moeda em que o provedor publica os preços.
8. Escolha o **Dado mais sensível que pode sair**.
9. Em **Quem pode usar**, marque setores, equipes ou agentes. Sem marcar nada, vale para toda a fábrica.
10. Escolha **Cadastrar**.

A chave vai cifrada para o cofre. Depois disso, a tela mostra só os quatro últimos caracteres e a data. Ninguém consegue lê-la de volta, nem quem administra. Não cole a chave em nenhum outro lugar. Se isso acontecer, revogue-a no provedor e crie outra.

Quem usa a chave é só o serviço de saída, e só no destino desta conexão. Mudar o destino pede a chave outra vez.

| Onde está o servidor | Regra |
|---|---|
| Endereço na internet | HTTPS, nome público, porta 443 ou de 1024 a 65535 |
| Este Mac | portas 11434 (Ollama), 1234 (LM Studio), 8080 (llama.cpp) ou 8000 (vLLM). A chave é opcional. Sem cobrança e sem teto |

### Deixar pronta para agentes

A conexão mostra os passos que faltam.

1. Abra a conexão e use **Conferir termos do fornecedor**. Quem cadastrou não aprova: outra pessoa com a função Produto decide. Se só há uma pessoa ativa na instalação, ela mesma decide, e o registro guarda a exceção.
2. Use **Conferir chave**. A plataforma pede só a lista de modelos, sem conteúdo seu.
3. Em **Liberar modelo**, busque o modelo e marque os tipos de trabalho.
4. Confira o preço de entrada e o de saída, com a página e a data. Sem preço, o custo é desconhecido e agentes não usam o modelo.
5. Escolha **Liberar**.
6. Use **Conferir resposta**. É um pedido curto, com custo. A tela mostra o preço antes de confirmar.

Cohere não oferece a lista de modelos por este caminho. Escreva o nome do modelo como está na documentação dela e use **Conferir resposta**.

### Testar modelo

1. Abra a conexão e use **Testar modelo**.
2. Escolha o modelo e escreva a **Pergunta**.
3. Defina o **Teto de saída, em tokens**. A tela mostra o custo máximo por envio.
4. Escolha **Enviar pergunta**.

A resposta aparece aos poucos. No fim, a tela mostra o tempo, os tokens, o custo e o desconto do cache do provedor, quando houver. **Parar** encerra o pedido no provedor. O que ele já usou entra no gasto como estimado.

Em **Mais opções** há instrução, temperatura e **Formato da resposta**. Com formato, a resposta que não seguir o esquema volta ao modelo até duas vezes. Cada volta é um envio a mais.

O teste usa o mesmo caminho dos agentes: teto, termos, limites e registro.

### Testar com o serviço real

Faça uma vez por provedor. O custo máximo aparece na tela antes de cada envio.

1. Cadastre a conexão com **Teto por mês** de 1 dólar.
2. Aprove os termos e use **Conferir chave**. Esperado: **Verificada em** com a data.
3. Libere o modelo mais barato da lista, com o preço da página do provedor.
4. Use **Conferir resposta**. O teto de saída é de 64 tokens.
5. Em **Testar modelo**, envie "Diga bom dia em uma frase", com teto de saída 100. Esperado: texto aos poucos, tokens medidos e custo.
6. Envie de novo um texto longo e escolha **Parar**. Esperado: a mensagem **Parado**.
7. Compare o gasto do mês com o painel do provedor.

São três envios. Com teto de saída 100, 100 e 64 e um modelo de até 5 dólares por milhão de tokens de entrada e 25 de saída, o total fica abaixo de 3 centavos de dólar.

### Situações

| Situação | O que fazer |
|---|---|
| Não verificada | use **Conferir chave** |
| Verificada em (data) | nada |
| Recusada | confira a chave no painel do provedor e cadastre outra |
| Sem saldo | ponha crédito ou aumente o limite no painel do provedor |
| Limite atingido | espere alguns minutos e confira de novo |
| Fora do ar | tente mais tarde |
| Vencida | cadastre outra conexão com validade nova |
| Revogada | cadastre outra conexão |

### Teto

A plataforma reserva o valor antes de cada pedido. Se passar do teto, o pedido não sai. Há aviso em 50%, 80% e 100%. O gasto do mês aparece na conexão e em [Custos](custos.md).

Mude em **Teto, alcance e limites**. Defina também um limite no painel do provedor.

### Trocar ou encerrar

- **Trocar a chave** guarda outra. A anterior deixa de valer no pedido seguinte.
- **Revogar a chave** apaga o valor cifrado. A conexão continua cadastrada.
- **Retirar** tira um modelo de um tipo de trabalho.
- **Revogar** encerra a conexão e apaga a chave. Não há retorno.

Trocar ou revogar aqui não cancela a chave no provedor. Faça isso também na conta dele.

Quando o provedor marca a data em que desliga um modelo, a conexão avisa com 90 dias de antecedência. A plataforma não troca de modelo sozinha.

### Regras do provedor

**Dados e regras do provedor** mostra o que ele faz com os dados, as regras que fogem do padrão, as páginas lidas com a data, e o que a documentação não confirma.

Na simulação, **Provocar falha** ensaia chave recusada, falta de saldo, limite atingido e outras.

## Aba Modelos locais

### Cadastrar e testar

1. Confira a capacidade da máquina no alto da aba.
2. Escolha **Cadastrar modelo**.
3. Escolha o servidor: Ollama, llama.cpp ou vLLM.
4. Informe o modelo, a origem, a revisão e a licença.
5. Escolha **Cadastrar no catálogo**.
6. Escolha **Descobrir modelos** para ver se o servidor responde.
7. Confira a origem e a licença e use **Confirmar conferência de origem e licença**.
8. Escolha **Testar localmente**.

| Campo | Regra |
|---|---|
| **Revisão** | código hexadecimal de 40 a 64 caracteres |
| **Contexto** | 128 a 131.072 tokens |
| **Pedidos ao mesmo tempo** | 1 a 8 |
| **Tempo limite em segundos** | 1 a 4 |

A plataforma não baixa modelos. O modelo já precisa estar instalado no servidor. O teste usa no máximo 2.048 MiB de memória.

## Aba Gateway

Fila de pedidos de texto, imagem, vídeo, áudio e embeddings. A resposta é simulada e os créditos são fictícios.

1. Cadastre uma conexão do tipo **Simulador** na aba Conexões.
2. Use **Fazer pedido**, com até 512 caracteres e classificação Interna.
3. Use **Atualizar estado** até concluir.
4. Outra pessoa, com perfil Administrador e função Operações, usa **Aprovar como revisor**.
5. Use **Baixar ativo aprovado**.

## Resultado

A conexão mostra a situação e, quando nada falta, **Pronta para agentes**. O modelo local testado aparece como **Teste local concluído**.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| O serviço de saída não está no ar | o serviço de saída não está no ar | peça a quem opera para usar `sh lab32 health` |
| Credencial precisa ser cadastrada de novo | a base foi restaurada em outra instalação | cadastre a chave em **Trocar a chave** |
| Pedido não enviado. Fornecedor sem aprovação vigente | falta aprovar os termos | use **Conferir termos do fornecedor** |
| O pedido passaria do teto | o gasto do mês chegou perto do teto | aumente o teto ou espere o mês seguinte |
| O provedor recusou a chave | chave errada, vencida ou revogada no provedor | cadastre outra |
| Servidor desligado ou indisponível | o servidor de modelos não está no ar | suba o servidor escolhido |
| Modelo ausente | o nome não está instalado | confira os modelos instalados |
| Memória insuficiente | o modelo passa do limite ou da memória livre | escolha um modelo menor |
| Confira origem e licença | falta a conferência | faça a conferência antes do teste |
| Orçamento ou cota insuficiente | o provedor do gateway atingiu o limite | cadastre outra conexão do Simulador |

## Limites

- Guardar a chave não faz o modelo responder às tarefas. Quem responde continua sendo o motor local por regras.
- O bloqueio de gasto do provedor é configurado na conta dele. Defina um limite lá antes de cadastrar a chave.
- Sem placa de vídeo visível, a aba Modelos locais informa que ela está indisponível.

## Veja também

- [Escolha automática](escolha.md)
- [Custos](custos.md)
- [Escolher hospedagem](../../tutoriais/escolher-hospedagem.md)
- [Referência de operações](../referencia-operacoes.md)
