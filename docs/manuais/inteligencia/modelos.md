# Conexões e modelos

Cadastre de onde vêm os modelos de IA e que tipo de trabalho cada um pode fazer.

Menu: **Inteligência artificial → Conexões e modelos**.

| Aba | Situação |
|---|---|
| Conexões | real em homologação e produção: guarda a chave e confere o destino. Na simulação, só ensaio |
| Modelos locais | opcional. Depende de um servidor de modelos nesta máquina |
| Perfis de modelo | real. A comparação só existe na simulação |
| Gateway | só na simulação |

Cadastrar uma conexão não muda quem responde às tarefas. Em homologação e produção, quem responde é o motor local por regras. Ele copia regras aprovadas e cita fontes. Trabalho que exige um modelo fica à espera, com o motivo.

## Quem pode

| Aba | Ver | Gravar |
|---|---|---|
| Conexões, Gateway | Administrador, Operador, Suporte, Auditor | cadastros: Administrador. Pedidos no gateway: também o Operador |
| Modelos locais, Perfis de modelo | os perfis acima, Curador de conhecimento, responsáveis e monitores | Administrador e responsáveis por escritório, setor ou agentes |

## Aba Conexões

### Cadastrar

1. Abra **Inteligência artificial → Conexões e modelos → Conexões**.
2. Escolha **Cadastrar conexão**.
3. Escolha o provedor e dê um apelido.
4. Informe o nome do modelo como o provedor escreve.
5. Informe a região, a cota de testes (1 a 1.000) e a validade.
6. Escolha **Configurar**.

Nunca escreva senha ou chave no apelido. Produtos de uso pessoal, como aplicativos de linha de comando, guardam só o apelido.

### Guardar a chave

Só em homologação e produção. Na simulação, a plataforma recusa.

1. Abra a conexão e escolha **Destino e chave**.
2. Confira o destino. Em OpenAI, Anthropic, Gemini Developer e DeepSeek ele é fixo.
3. No provedor Compatível, diga **Onde está o servidor**: na internet ou neste Mac.
4. Cole a chave no campo **Chave** e escolha **Guardar**.

A chave vai cifrada para o cofre. Depois disso, a tela mostra só os quatro últimos caracteres e a data. Ninguém consegue lê-la de volta, nem quem administra. Não cole a chave em nenhum outro lugar. Se isso acontecer, revogue-a no provedor e crie outra.

Quem usa a chave é só o serviço de saída, e só no destino desta conexão. Mudar o destino pede a chave outra vez.

| Onde está o servidor | Regra |
|---|---|
| Endereço na internet | HTTPS, nome público, porta 443 ou de 1024 a 65535 |
| Este Mac | portas 11434 (Ollama), 8080 (llama.cpp) ou 8000 (vLLM). A chave é opcional |

### Conferir

1. Aprove o fornecedor em [Segurança e privacidade](../governanca/seguranca.md), com a finalidade **modelo**. O nome precisa ser igual ao mostrado na recusa. Um servidor deste Mac usa **Servidor de modelos deste Mac**.
2. Na conexão, escolha **Conferir conexão**.

A plataforma pede a lista de modelos ao destino. O pedido não leva conteúdo seu e conta um teste da cota.

### Trocar ou encerrar

- **Trocar a chave** guarda outra. A anterior deixa de valer no pedido seguinte.
- **Revogar a chave** apaga o valor cifrado. A conexão continua cadastrada.
- **Revogar** encerra a conexão e apaga a chave. Não há retorno.

Trocar ou revogar aqui não cancela a chave no provedor. Faça isso também na conta dele.

Na simulação, **Testar simulação** ensaia respostas como credencial inválida e limite atingido, e **Rotacionar** troca a referência fictícia.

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

## Aba Perfis de modelo

Um perfil diz qual modelo atende um tipo de trabalho: Análise, Raciocínio complexo, Programação, Revisão, QA, Embeddings ou Simulação.

### Cadastrar

1. Escolha **Cadastrar perfil**.
2. Escolha o tipo de trabalho e a conexão.
3. Informe o nome do modelo igual ao da conexão.
4. Informe contexto, saída, preço e política de dados.
5. Escolha **Cadastrar perfil**.

Deixe o preço vazio se não souber. Ele aparece como custo desconhecido. Conexão com provedor externo não aceita a política **Somente local**.

### Validar

Escolha **Validar com teste local real**. O teste só existe para o tipo Análise, com um modelo do Ollama já conferido na aba Modelos locais. Os demais perfis ficam na situação **Informado**.

## Aba Gateway

Fila de pedidos de texto, imagem, vídeo, áudio e embeddings. A resposta é simulada e os créditos são fictícios.

1. Crie uma referência em [Sistemas e APIs](../integracoes/sistemas.md).
2. Use **Cadastrar provedor**, com orçamento e cota.
3. Use **Fazer pedido**, com até 512 caracteres e classificação Interna.
4. Use **Atualizar estado** até concluir.
5. Outra pessoa, com perfil Administrador e função Operações, usa **Aprovar como revisor**.
6. Use **Baixar ativo aprovado**.

## Resultado

A conexão aparece como **Configurado**. Depois da conferência, mostra a data e a hora em que o destino respondeu. O modelo local testado aparece como **Teste local concluído**. O perfil testado aparece como **Validado**.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| O serviço de saída não está no ar | o serviço de saída não está no ar | peça a quem opera para usar `sh lab32 health` |
| Credencial precisa ser cadastrada de novo | a base foi restaurada em outra instalação | cadastre a chave em **Trocar a chave** |
| Pedido não enviado. Destino sem cadastro de fornecedor | falta aprovar o fornecedor | faça a aprovação em Segurança e privacidade |
| O destino recusou a chave | chave errada, vencida ou revogada no provedor | cadastre outra |
| Servidor desligado ou indisponível | o servidor de modelos não está no ar | suba o servidor escolhido |
| Modelo ausente | o nome não está instalado | confira os modelos instalados |
| Memória insuficiente | o modelo passa do limite ou da memória livre | escolha um modelo menor |
| Confira origem e licença | falta a conferência | faça a conferência antes do teste |
| Exige teste real do perfil e evidência local | o perfil não é de Análise com modelo local | veja a seção de validação |
| Capacidade incompatível | embeddings marcado em outro tipo de trabalho | corrija o campo |
| Orçamento ou cota insuficiente | o provedor do gateway atingiu o limite | cadastre outro provedor |

## Limites

- Guardar a chave não faz o modelo responder às tarefas. Quem responde continua sendo o motor local por regras.
- O bloqueio de gasto do provedor é configurado na conta dele. Defina um teto lá antes de cadastrar a chave.
- Sem placa de vídeo visível, a aba Modelos locais informa que ela está indisponível.

## Veja também

- [Escolha automática](escolha.md)
- [Custos](custos.md)
- [Escolher hospedagem](../../tutoriais/escolher-hospedagem.md)
- [Referência de operações](../referencia-operacoes.md)
