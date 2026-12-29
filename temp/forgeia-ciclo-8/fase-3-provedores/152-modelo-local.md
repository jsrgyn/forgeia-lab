# 152 · Modelo local

Fase 3 · Depende de: 151 · Pedidos 2 e 13

## Objetivo

Usar um modelo que roda no próprio Mac, sem custo e sem sair da máquina, com o mesmo contrato dos provedores.

## Ponto de partida

- `local_ai.py` procura Ollama, llama.cpp e vLLM por nome de contêiner, com 1 a 4 segundos de espera e teste de 2.048 MiB. Essa configuração não atende um modelo útil.
- A VM tem 4 GB e nenhum acesso à placa gráfica do Mac. O Mac M4 tem 16 GB. Nenhum servidor de modelo está instalado.
- A imagem `forgeia-lab-olmo` pede 20 GB e não cabe nesta máquina.

## Construir

1. **Servidor no Mac, fora da VM**, instalado e ligado pelo usuário: Ollama, LM Studio ou llama.cpp. O acesso passa pela exceção da 145. vLLM fica para servidor com placa gráfica.
2. **Guia curto de instalação** com o caminho oficial de cada um, como conferir, como desligar e quanto ocupa. O agente não instala nem baixa modelo.
3. **Descoberta**: servidor no ar, versão, modelos instalados, tamanho, contexto e capacidade de ferramenta, imagem, embedding e saída estruturada. O que não puder ser descoberto é testado com um pedido pequeno, e a tela diz como soube.
4. **Cabe ou não cabe.** Antes de usar, compare o tamanho com a memória do Mac e avise do risco. Um pedido por vez por padrão, com tempo limite ajustável até 10 minutos.
5. **Sugestões de modelo** por tarefa para 16 GB, com licença, tamanho e fonte conferidos na data. Se não houver confirmação, não sugira.
6. **Origem e licença** continuam conferidas antes do uso, como hoje.
7. **Custo**: aparece como "sem cobrança, roda no seu Mac", com tempo e tokens medidos.
8. **Dado que não pode sair** só usa conexão local. O roteamento respeita isso e nunca troca por externo quando o local cai.

## Pronto quando

- Contra um servidor de contrato que imita cada um dos três, passam: descoberta, conversa, ferramenta, saída estruturada, embedding, servidor desligado, modelo ausente e demora.
- Com um servidor real ligado pelo usuário, uma pergunta é respondida pela bancada, com tempo registrado. Sem ele, o registro diz "não testado com modelo real".
- Desligar o servidor no meio do trabalho deixa a tarefa esperando, com motivo e retomada.
- Dado classificado como Sensível nunca é enviado a conexão externa, provado com o local fora do ar.
- `lab32 up` funciona igual sem nenhum servidor instalado.

## Commit

`feat(ia): [152] usar modelo local do Mac com o contrato dos provedores`
