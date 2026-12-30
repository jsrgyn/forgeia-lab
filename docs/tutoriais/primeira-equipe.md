# Primeira equipe

Você vai montar uma equipe pronta, testar, aprovar a entrega e colocá-la em uso.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232. Se precisar, siga a [instalação](../../SUBIR-SIMULADO.md).
- Os exemplos terminam em `01`. Troque o número a cada repetição.
- Pessoas: Ana, que administra a Aurora, e Davi, de Operações. Quem pede não aprova.
- As respostas são simuladas e não custam nada. O exercício ensina o caminho, não a qualidade do texto.

## Passos

### Montar

1. Como Ana, abra **Cadastros da fábrica → Equipes de IA**.
2. Nos atalhos do topo, vá para **Montagem rápida** e abra **Usar modelo pronto**.
3. Em **Modelo**, escolha `Escrever e revisar um documento`. Em **Nome da equipe**, escreva `Documentos 01`.
4. Clique no botão **Usar modelo pronto**. O cartão `Documentos 01` aparece em **Equipes**, como Rascunho.
5. Se o cartão mostrar **Preparar agentes**, use o botão. Ele põe em uso os agentes que ainda não existiam.

### Testar

1. No cartão, abra **Testar**.
2. Os campos já vêm com um exemplo. Troque **Sobre o que escrever** por `Como trocar a senha` e **Quem vai ler** por `Clientes`.
3. Escolha **Ver custo e prazo**. Leia **Quem decide**: Davi aparece na lista.
4. Escolha **Começar o teste**. O quadro **Resultado** mostra o código da partida, que começa com EQ. Anote.
5. Nos atalhos do topo, vá para **Partidas**. Espere cerca de um minuto e use **Atualizar módulo**, no topo: a tela não muda sozinha.
6. Repita até a tarefa **Texto final** mostrar "Espera uma pessoa". O título da partida continua como Executando.

### Aprovar

1. Na faixa da simulação, no topo, troque Ana por Davi. Abra **Meu trabalho → Minhas atividades**.
2. Busque o código da partida e abra o item na lista.
3. Leia a entrega na aba **Resultado**.
4. Escolha **Aprovar** e depois **Confirmar · Aprovar**. O comentário é opcional.

### Usar

1. Volte para Ana e abra **Cadastros da fábrica → Equipes de IA**. A partida aparece como Concluída.
2. No cartão da equipe, escolha **Ativar** e confirme.
3. Abra **Começar**, escreva `Como pedir férias` em **Sobre o que escrever** e use **Ver custo e prazo**.
4. Escolha **Começar agora**. Davi aprova do mesmo jeito.

## Resultado esperado

- A equipe aparece como Ativa.
- Há duas partidas: o teste e o caso.
- Em cada partida, **Ver entregas** mostra o texto, a revisão e o texto final. **Ver histórico** mostra que Davi aprovou.

## Se não der certo

| O que aparece | O que fazer |
|---|---|
| Não há botão **Ativar** | Termine o teste. Só a versão testada entra em uso |
| A partida continua em Executando | É o normal enquanto espera a pessoa. Veja a situação de cada tarefa e use **Atualizar módulo** |
| O item não aparece para Davi | Confira se você está na Aurora e busque pelo código |
| **Começar o teste** sumiu | Você mudou um campo. Use **Ver custo e prazo** outra vez |

## Limpeza

Pause a equipe no cartão, se não quiser que ela receba outros casos. O histórico fica.

## Próximo passo

- [Primeiro fluxo com aprovação](primeiro-fluxo.md)
- Todos os recursos, em [Equipes de IA](../manuais/cadastros/equipes.md)
