# Prompts

Guarde as instruções dadas à IA com versão, revisão, teste e retorno. Uma versão só é liberada depois de aprovada por outra pessoa e avaliada.

Menu: **Inteligência artificial → Prompts**. Situação: real com os modelos locais. Modelos externos são simulados, só aparecem na simulação e não podem ser promovidos.

## Quem pode

Gravar exige o perfil Administrador ou Curador de conhecimento. Algumas tarefas pedem também uma função.

| Tarefa | Função |
|---|---|
| Criar prompt e versão | qualquer uma. O escopo Global exige Produto |
| Revisar versão de outra pessoa | Engenharia, QA ou Produto |
| Avaliar com a suíte | QA, Engenharia ou Autoria |
| Promover para laboratório ou homologação | Operações, Produto ou Engenharia |
| Promover para produção | Operações |
| Voltar ou revogar versão | Operações ou Produto |

Quem escreveu a versão não revisa nem promove. Operador, Suporte e Auditor só consultam.

## Antes de começar

Tenha uma suíte aprovada em [Avaliação de IA](../qualidade/avaliacao-ia.md). Ela é escolhida ao criar o prompt.

## Campos

| Campo | Regra |
|---|---|
| **Texto** | 10 a 12.000 caracteres. O tamanho não pode passar da metade do contexto do modelo |
| **Variáveis em JSON** | uma lista. Cada item tem `name` e `type`: texto, número, opção ou sim ou não |
| **Saída** | texto com fonte ou JSON com fontes |
| **Trechos enviados** | 1 a 12, padrão 4 |
| **Sessão** | mantém a mesma versão durante uma conversa |

No texto, escreva a variável entre chaves duplas: `{{cliente}}`. Toda variável do texto precisa estar na lista. Uma variável não muda permissão, ferramenta nem escopo.

Exemplo de lista:

```json
[{"name": "cliente", "type": "texto", "required": true, "max": 80}]
```

## Passos

### Criar e revisar

1. Abra **Inteligência artificial → Prompts** e use **Criar prompt**.
2. Informe nome, finalidade, escopo e suíte.
3. No prompt, use **Nova versão** e escreva o texto. O editor está explicado em [Documentos](../conhecimento/documentos.md).
4. Outra pessoa usa **Revisar versão** e aprova ou devolve.

### Avaliar e promover

1. Use **Avaliar com a suíte**.
2. Use **Ver por que está bloqueada**. A resposta precisa ser Liberada.
3. Use **Promover** e escolha laboratório.
4. Repita para homologação e depois para produção, nessa ordem.

Laboratório, homologação e produção são canais do prompt, dentro desta fábrica. Eles não são os ambientes instalados na máquina.

### Comparar duas versões

- **Comparar textos** mostra as linhas que mudaram.
- **Criar teste cego** gera pares de respostas sem dizer a versão. QA, Produto ou Engenharia escolhem a melhor de cada par. Depois de avaliar todos, use **Revelar versões**.

### Experimentar

Use **Experimentar** com uma pergunta e os valores das variáveis. É preciso ter uma versão promovida para laboratório.

### Voltar atrás

- Para voltar, use a ação de voltar versão do canal e escreva o motivo.
- **Revogar versão** é para falha grave. Ela retira a versão de todos os canais e das sessões abertas.

## Resultado

O prompt mostra a versão ativa em cada canal. A tabela mostra a situação e a autoria de cada versão.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| Texto e variáveis não coincidem | há variável só no texto ou só na lista | acerte os dois |
| variável não controla permissão, ferramenta nem escopo | o nome da variável é reservado | use outro nome |
| Versão idêntica já existe | nada mudou | mude o texto ou a configuração |
| Promoção bloqueada | falta aprovação ou avaliação, ou uma delas venceu | leia os motivos e corrija |
| Promova antes para | um canal foi pulado | siga a ordem |
| Quem escreveu não promove | você é a autoria | peça a outra pessoa |
| Nenhuma versão liberada neste ambiente | o canal está vazio | promova uma versão |
| Saída recusada: fora do formato exigido | a resposta não seguiu o formato | ajuste o texto e avalie de novo |

## Limites

- Mudar a suíte depois da aprovação exige outra aprovação.
- Um teste cego usa de 2 a 30 pares. A preferência não libera a promoção.
- Os modelos locais seguem poucas instruções: citar fonte, abster-se, apontar divergência, ser breve e responder em JSON.

## Veja também

- [Escolha automática](escolha.md)
- [Regressão e retorno](../../tutoriais/regressao-e-retorno.md)
- [Referência de operações](../referencia-operacoes.md)
