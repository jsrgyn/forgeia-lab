# Conexões e modelos

Cadastre de onde vêm os modelos de IA e que tipo de trabalho cada um pode fazer.

Menu: **Inteligência artificial → Conexões e modelos**.

| Aba | Situação |
|---|---|
| Conexões | real em homologação e produção. Na simulação só existe o **Simulador**, com respostas ensaiadas |
| Modelos locais | opcional, em homologação e produção. Depende de um servidor de modelos aberto neste Mac |
| Gateway | só na simulação |

Com um modelo liberado para o tipo de trabalho, os agentes passam a usá-lo nas tarefas seguintes. Eles consultam as fontes, usam as ferramentas permitidas e param nos [limites de cada trabalho](../cadastros/estrutura.md#limites-de-cada-trabalho). Com mais de um modelo, veja [como a plataforma escolhe](escolha.md#como-a-plataforma-escolhe-o-modelo-de-um-trabalho). Sem nenhum, quem responde é o motor local por regras, que copia regras aprovadas e cita fontes. Trabalho que exige um modelo fica à espera, com o motivo. Na simulação, só o motor ensaiado responde.

## Quem pode

| Aba | Ver | Gravar |
|---|---|---|
| Conexões, Gateway | Administrador, Operador, Suporte, Auditor | cadastros: Administrador. Pedidos no gateway: também o Operador |
| Modelos locais | os perfis acima, Curador de conhecimento, responsáveis e monitores | Administrador e responsáveis por escritório, setor ou agentes |

## Aba Conexões

Uma conexão junta tudo de um provedor: chave, teto de gasto, quem pode usar e modelos liberados. Pode haver várias do mesmo provedor.

Provedores: OpenAI, Anthropic, Gemini Developer, DeepSeek, Mistral, Groq, xAI, OpenRouter, Cohere e ElevenLabs. Neste Mac: Ollama, LM Studio e llama.cpp. **Outro, compatível com OpenAI** serve para um endereço seu ou um servidor deste Mac.

Quem assina o Claude pode usar a própria assinatura pela [ponte pessoal](#ponte-pessoal-com-claude-code). O Codex com ChatGPT não tem ponte: cadastre a OpenAI com chave.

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
| Este Mac | portas 11434 (Ollama), 1234 (LM Studio), 9931 (llama.cpp), 8080 ou 8000 (outro programa). A chave é opcional. Sem cobrança e sem teto |

### Deixar pronta para agentes

A conexão mostra os passos que faltam.

1. Abra a conexão e use **Conferir termos do fornecedor**. Quem cadastrou não aprova: outra pessoa com a função Produto decide. Se só há uma pessoa ativa na instalação, ela mesma decide, e o registro guarda a exceção.
2. Use **Conferir chave**. A plataforma pede só a lista de modelos, sem conteúdo seu.
3. Em **Liberar modelo**, busque o modelo e marque os tipos de trabalho.
4. Confira o preço de entrada e o de saída, com a página e a data. Sem preço, o custo é desconhecido e agentes não usam o modelo.
5. Escolha **Liberar**.

O tipo **Embeddings** serve à [busca por significado](../conhecimento/bases.md#buscar-por-significado) e fica sozinho no modelo. OpenAI, Mistral, Cohere e os programas deste Mac têm esse caminho. Se a conexão é de antes dele, use **Trocar a chave** e cadastre a chave de novo.
6. Use **Conferir resposta**. É um pedido curto, com custo. A tela mostra o preço antes de confirmar.

Cohere não oferece a lista de modelos por este caminho. Escreva o nome do modelo como está na documentação dela e use **Conferir resposta**.

### Liberar modelo de imagem, vídeo ou áudio

1. Em **Liberar modelo**, busque o modelo.
2. Em **Para que serve**, escolha **Imagem, vídeo ou áudio**, se a pergunta aparecer.
3. Marque os tipos: Imagem, Edição de imagem, Vídeo, Fala ou Transcrição. Só aparece o que o provedor oferece.
4. Escreva o **Preço** por unidade de cobrança: imagem, segundo de vídeo, mil letras ou minuto de áudio. A unidade está ao lado do campo.
5. Escreva de onde veio o preço e escolha **Liberar**.

| Provedor | Imagem | Vídeo | Fala | Transcrição |
|---|---|---|---|---|
| OpenAI | sim | não. A API de vídeo foi desligada em 24/09/2026 | não. A API termina em 06/01/2027 | sim |
| Gemini Developer | sim | sim | sim | não |
| ElevenLabs | não | não | sim | sim |

Modelo com data de desligamento mostra a data. Modelo já desligado não aparece na busca. Conexão com chave cadastrada antes de esta opção existir precisa da chave de novo.

As peças são pedidas em [Produção com IA](../producao/midia.md#aba-produção-com-ia).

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
| Em pausa | o provedor falhou cinco vezes seguidas. A pausa começa em 5 minutos e dobra até 1 hora. Depois, um pedido de teste decide se ela volta. **Conferir** com sucesso termina a pausa na hora |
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

## Ponte pessoal com Claude Code

Leva perguntas de texto ao Claude Code que você já usa neste Mac, com a sua assinatura. Serve só a quem a abriu e só para o próprio trabalho. A plataforma não vê nem guarda o seu login.

1. Abra o Claude Code e entre na sua conta.
2. Em outro terminal, na pasta do projeto, use:

   ```sh
   FORGEIA_ENV=staging sh lab32 ponte-ia
   ```

3. O terminal mostra a versão do programa e um código de uso único.
4. Em **Conexões**, abra **Ponte pessoal com Claude Code** e use **Atualizar módulo**.
5. Digite o código, leia os termos e marque o aceite. Marque também **Usar também nos trabalhos de agente que eu pedir na tela**, se quiser.
6. Escolha **Ligar a ponte**.
7. Em **Testar modelo**, envie "Diga bom dia em uma frase". Esperado: a resposta e o custo **assinatura pessoal, sem valor informado**.

Para encerrar, use Control+C no terminal ou **Desligar a ponte**.

| Assunto | Regra |
|---|---|
| Quem usa | só a pessoa que ligou. Agenda, integração e outro agente são recusados |
| O que passa | só texto, um pedido por vez. Dado Pessoal ou Sensível não passa |
| O que o programa pode fazer | nada além de responder: sem ferramenta e em pasta vazia |
| Limite da assinatura | o trabalho espera, com o motivo. Não passa sozinho para um modelo pago |
| Ponte fechada | o trabalho que começou nela espera. **Retomar** segue com o modelo da fábrica |
| Produção | só o dono da instalação liga |
| Simulação | não oferece |

## Aba Modelos locais

Um modelo local roda neste Mac. Não tem cobrança, e o dado não sai do computador. A plataforma não instala programa nem baixa modelo.

### Instalar e cadastrar

1. Na aba **Modelos locais**, abra o guia do Ollama, do LM Studio ou do llama.cpp. Um basta.
2. Siga os passos do guia: instalar, baixar um modelo e deixar o programa aberto.
3. Veja em **Sugestões** o que cabe na memória do Mac.
4. Na aba **Conexões**, use **Cadastrar conexão** e escolha o programa.
5. Use **Conferir conexão**. A lista de modelos instalados aparece.
6. Em **Liberar modelo**, escolha o modelo, informe a origem, confira a licença e marque os tipos de trabalho.
7. Use **Conferir resposta**. A primeira vez pode levar minutos: o programa abre o modelo na memória. O resultado aparece na conexão.

### Memória

O modelo aberto pede cerca de 20% além do tamanho do arquivo. É uma regra da plataforma, e não do fabricante.

| Parte da memória do Mac | Situação |
|---|---|
| até metade | cabe |
| até 70% | cabe apertado. O Mac pode ficar lento |
| acima de 70% | não cabe com folga. Só libera com **Aceito o risco de o Mac travar** |

### O que muda em relação a um provedor externo

| Assunto | Regra |
|---|---|
| Dado **Sensível** | só vai a modelo deste Mac. Com o programa fechado, o trabalho espera. Nunca passa para um provedor externo |
| Pedidos ao mesmo tempo | um por programa. Mude em **Teto, alcance e limites**, até 4 |
| Tempo de resposta | até 5 minutos |
| Programa fechado no meio | o trabalho fica à espera, com o motivo, e volta sozinho quando o programa abre |
| Contexto | use o mesmo valor com que o programa abre o modelo. Texto maior pode ser cortado sem aviso |

A conexão mostra o que o modelo faz: ferramentas, imagem, busca por significado e formato fixo. Cada item diz se foi informado pelo programa ou testado aqui.

### Testar com um modelo real

1. Cadastre e libere o modelo, como acima.
2. Em **Testar modelo**, envie "Diga bom dia em uma frase". Esperado: texto aos poucos e o tempo no fim.
3. Feche o programa e envie de novo. Esperado: aviso de que o servidor está desligado.

## Aba Gateway

Fila de pedidos de texto, imagem, vídeo, áudio e embeddings. A resposta é simulada e os créditos são fictícios.

1. Cadastre uma conexão do tipo **Simulador** na aba Conexões.
2. Use **Fazer pedido**, com até 512 caracteres e classificação Interna.
3. Use **Atualizar estado** até concluir.
4. Outra pessoa, com perfil Administrador e função Operações, usa **Aprovar como revisor**.
5. Use **Baixar ativo aprovado**.

## Resultado

A conexão mostra a situação e, quando nada falta, **Pronta para agentes**. Na conexão local, a mensagem traz o tempo da resposta.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| O serviço de saída não está no ar | o serviço de saída não está no ar | peça a quem opera para usar `sh lab32 health` |
| Credencial precisa ser cadastrada de novo | a base foi restaurada em outra instalação | cadastre a chave em **Trocar a chave** |
| Pedido não enviado. Fornecedor sem aprovação vigente | falta aprovar os termos | use **Conferir termos do fornecedor** |
| O pedido passaria do teto | o gasto do mês chegou perto do teto | aumente o teto ou espere o mês seguinte |
| A ponte pessoal está fechada | o terminal da ponte foi fechado | abra de novo e ligue com o código novo |
| O programa pede login | a sessão do Claude Code acabou | abra o Claude Code e entre na sua conta |
| O provedor recusou a chave | chave errada, vencida ou revogada no provedor | cadastre outra |
| Abra o programa que serve o modelo neste Mac | o programa está fechado | abra-o e use **Conferir conexão** |
| O modelo não está instalado neste servidor | o modelo foi apagado ou mudou de nome | baixe-o pelo programa e use **Conferir conexão** |
| Não cabe com folga | o modelo pede mais de 70% da memória | escolha um menor ou aceite o risco |
| Confira a origem e a licença do modelo antes de liberar | falta a conferência | preencha a origem e marque a caixa |
| Dado classificado como Sensível não sai deste computador | a tarefa traz dado Sensível, e a conexão é externa | libere um modelo deste Mac |
| A memória do Mac não foi informada | a instalação subiu sem o comando | use `sh lab32 up` |
| Orçamento ou cota insuficiente | o provedor do gateway atingiu o limite | cadastre outra conexão do Simulador |

## Limites

- Guardar a chave não basta. O modelo só responde às tarefas depois de liberado e conferido.
- O bloqueio de gasto do provedor é configurado na conta dele. Defina um limite lá antes de cadastrar a chave.
- Os tamanhos e as licenças das sugestões vêm da página do Ollama. Nenhum foi testado aqui.

## Veja também

- [Escolha automática](escolha.md)
- [Custos](custos.md)
- [Escolher hospedagem](../../tutoriais/escolher-hospedagem.md)
- [Referência de operações](../referencia-operacoes.md)
