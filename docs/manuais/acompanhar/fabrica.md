# Fábrica ao vivo

Mostra o que acontece na fábrica enquanto acontece. A aba **Eventos** traz fatos e filas. A aba **Escritório** desenha os agentes no lugar onde trabalham.

Menu: **Acompanhar → Fábrica ao vivo**. Situação: real. Todo estado da cena vem de um fato gravado. O modo **Demonstração** existe só na simulação.

## Quem pode

| Perfil | Ver |
|---|---|
| Quem lê Painéis, como Monitor da fábrica e Operador | Sim |
| Monitor do escritório e responsáveis | Sim, no seu alcance |
| Suporte, Curador de conhecimento e Auditor | Sim |
| Usuário | Não |

Ninguém muda a operação por esta tela. Ela é só leitura. Pessoas e agentes fora do seu alcance aparecem como “Outro setor”.

## Antes de começar

Cadastre [setores](../cadastros/estrutura.md) e [agentes](../cadastros/agentes.md). Sem agentes, o escritório fica vazio e oferece **Cadastrar agentes**.

## Eventos

A lista cobre os últimos 30 dias e recebe os fatos sem recarregar a página.

### Acompanhar uma fila

1. Escolha um setor em **Setor observado**.
2. Leia os números do topo.
3. Confira **Falhas recentes**.
4. Use os filtros da lista para achar um fato.

| Número | Significado |
|---|---|
| **Na fila** | Trabalhos que ainda não começaram. |
| **Maior espera** | O item parado há mais tempo. |
| **Espera comum** | Metade dos trabalhos espera menos que isso. |
| **Espera longa** | Só 5 em cada 100 esperam mais que isso. |
| **Decisões de pessoas** | Aprovações e devoluções feitas por gente. |

### Guardar uma cópia

Use **Exportar eventos exibidos**. O navegador baixa um arquivo JSON com os eventos da tela.

### Parar a transmissão

**Desconectar** congela a lista para você ler com calma. **Reconectar** retoma.

## Escritório

Cada andar é um escritório e cada sala é um setor. Há ainda a entrada, a biblioteca e a bandeja da pessoa responsável, com o que espera decisão.

### Achar um agente

1. Escreva em **Buscar agente**, ou filtre por setor e situação.
2. Clique na mesa dele.
3. Leia a ficha: profissão, chefe, responsável e trabalho em curso.
4. Use **Abrir no monitor** para ver os detalhes.

Prefere texto? Use **Modo lista**. No celular em pé, a lista é o padrão.

### Ler as situações

Abra **Legenda e fuso horário**. Exemplos: Trabalhando, Pesquisando, Com dúvida, Aguardando aprovação, Bloqueado e Falha. Ícone e texto acompanham a cor.

### Mover o mapa

- Arraste ou use as setas do teclado.
- **Ampliar**, **Reduzir** e **Mapa geral** mudam a distância.
- **Reduzir movimento** desliga as animações.

### Rever um período

1. Em **Exibição**, escolha **Reprodução histórica**.
2. Escolha o trecho, dentro dos últimos 30 dias.
3. Use **Reproduzir**, **Pausar**, **Voltar um** e **Avançar um**.

A reprodução mostra o que já aconteceu. Ela não refaz nada.

## Modo TV

O **Modo TV** mostra só totais, sem nomes, para uma tela na parede.

1. Escolha **TV · encerrar sessão e exibir totais**.
2. Confira que sua sessão foi encerrada naquele navegador.
3. Use **Tela cheia**.

Os números se atualizam a cada 10 segundos. Para voltar, use **Sair da TV** e entre de novo.

## Resultado

A frase “Sincronizado com a fábrica.” confirma que a cena está em dia.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| “Sem conexão desde…” | A ligação caiu. A cena para no último estado. | Espere voltar ou veja a página **Status**. |
| “Sem eventos” | Nada aconteceu no filtro escolhido. | Mude o filtro. |
| “Sessão indisponível. Confira o acesso.” | A sessão terminou. | Entre de novo. |
| Agente parado em Ocioso | Não há trabalho para ele. | Confira a fila em [Orquestradores](../cadastros/orquestradores.md). |

## Limites

- A cena é uma representação. Andar pelo escritório ilustra uma passagem registrada.
- Cada trecho da reprodução traz até 200 fatos.
- A tela não mostra o raciocínio do modelo. Ela mostra fatos.

## Veja também

- [Monitor de agentes](agentes.md)
- [Minhas atividades](../trabalho/atividades.md), para decidir
