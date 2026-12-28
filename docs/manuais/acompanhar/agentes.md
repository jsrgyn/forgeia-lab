# Monitor de agentes

Mostra o que cada agente faz, entrega e erra. Serve para perceber cedo um agente parado, repetindo tentativa ou perdendo qualidade.

Menu: **Acompanhar → Monitor de agentes**. Situação: real. A lista se atualiza a cada 15 segundos.

## Quem pode

| Perfil ou permissão | O que faz |
|---|---|
| Quem lê Demandas e execuções | Vê agentes do seu alcance |
| Quem tem Ver custo | Vê também o custo |
| Quem tem Exportar | Baixa os registros técnicos |
| Função Operações ou administrador | Muda os limites dos alertas |

O monitor não muda agentes. As ações abrem o [cadastro de agentes](../cadastros/agentes.md).

## Antes de começar

Só aparecem agentes que já foram ativados. Rascunho e agente em avaliação ficam no cadastro.

## Passos

### Achar o agente que precisa de atenção

1. Escolha **Período**. O padrão é de 7 dias.
2. Filtre por **Alerta** ou **Situação**.
3. Abra o agente.
4. Na aba **Resumo**, leia **O que merece atenção**.
5. Veja **O que você pode fazer**. As opções são pausar, retomar, passar trabalhos ou corrigir o cadastro.

### Entender uma atividade

1. Abra a aba **Atividades**.
2. Escolha **Ver entrada e resultado** para comparar o pedido com a entrega.
3. Escolha **Ver passo a passo** para ver a sequência de fatos.

### Comparar

1. Abra a aba **Comparar**.
2. Escolha outro agente da mesma função ou outra versão do mesmo agente.
3. Leia o aviso de amostra pequena antes de concluir.

### Baixar os registros técnicos

1. Abra **Registros técnicos**.
2. Filtre por **Nível**, **Demanda ou execução** ou **Texto**.
3. Escolha **Exportar CSV**.

A exportação fica registrada. Segredos e e-mails saem como [oculto].

## Abas do agente

| Aba | O que responde |
|---|---|
| **Resumo** | Está bem? O que faz agora? |
| **Atividades** | O que recebeu e entregou? |
| **Passo a passo** | Em que ordem agiu? |
| **Erros e repetições** | O que falhou e o que foi feito? |
| **Qualidade** | Quanto foi aceito na primeira entrega? |
| **Comparar** | Está melhor ou pior que outro? |
| **Registros técnicos** | Quais são os fatos brutos? |

## Alertas

| Alerta | Quando aparece | Limite inicial |
|---|---|---|
| Falhas seguidas | Falhas uma após a outra | 3 |
| Repetição | Mesma entrada com o mesmo resultado, devoluções seguidas ou delegação circular | 3 em 24 horas |
| Tempo além do limite | A tentativa demora demais | 30 minutos |
| Fila parada | Trabalho esperando sem começar | 60 minutos |
| Queda de qualidade | A aprovação cai em relação ao período anterior | 20 pontos |

O mesmo alerta só gera outro aviso depois de 6 horas.

### Mudar um limite

1. Escolha **Ver os limites dos alertas**.
2. Escolha **Mudar no cadastro de agentes**.
3. Ajuste os valores e salve.

## Resultado

“Sem dado” quer dizer que faltou base para calcular. Não quer dizer zero.

## Erros comuns

| Sintoma | Causa | O que fazer |
|---|---|---|
| Agente não aparece | É rascunho ou está fora do seu alcance. | Confira em [Agentes](../cadastros/agentes.md). |
| Custo vazio | Falta permissão ou o motor local não tem preço. | Veja [Custos](../inteligencia/custos.md). |
| Fila parada com agente ativo | Capacidade cheia ou etapa à espera de pessoa. | Confira [Minhas atividades](../trabalho/atividades.md). |

## Limites

- A tela mostra ações e fatos registrados, não o raciocínio do modelo.
- Os fatos ficam por 90 dias.
- O passo a passo mostra até 500 fatos. O CSV traz até 5.000 linhas.
- Um alerta não pausa o agente. Uma pessoa decide.

## Veja também

- [Fábrica ao vivo](fabrica.md)
- [Avaliação de IA](../qualidade/avaliacao-ia.md)
- [Rastros de IA](rastros.md), para cada chamada a um modelo
