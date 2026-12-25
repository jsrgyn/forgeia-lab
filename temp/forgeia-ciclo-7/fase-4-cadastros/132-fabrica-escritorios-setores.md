# 132 · Fábrica, escritórios e setores

Fase 4 · Depende de: 131 · Pedidos 12 e 18

## Objetivo

O administrador monta a estrutura da empresa e define quem responde por cada parte, sempre com usuários cadastrados.

## Ponto de partida

`structure.py` já tem Unidade, Setor, Área, Equipe e Projeto, hierarquia sem ciclos, prévia de impacto, mover, arquivar e vínculos com vigência. O responsável é um texto em `owner_name`. `units.py` cria fábricas de exemplo por modelo.

## Construir

1. **Fábrica:** nome, descrição, ramo, fuso horário, responsável e situação. Pode haver várias por instância. Inativar suspende novos trabalhos e preserva o histórico.
2. **Escritório** no lugar de "Unidade", com nome, local ou descrição e responsável. Troque só o nome exibido e mantenha o tipo gravado.
3. **Setor e equipe:** nome, finalidade, responsável humano, substituto, horário de trabalho e orquestrador, que pode ser definido depois.
4. **Responsável é um usuário ativo**, escolhido pelo campo da etapa 126 e gravado pela chave. Migre os nomes atuais. Ser responsável concede o alcance da etapa 125 somente se a pessoa tiver o perfil correspondente; ofereça conceder na mesma tela, quando quem edita pode fazê-lo.
5. **Visão em árvore e em lista**, com o registro ao lado: responsável, agentes, atividades abertas e o que falta.
6. **Fuso horário por fábrica** aplicado em prazos, telas e relatórios. Hoje São Paulo está fixo no código.
7. **Substituição:** férias ou afastamento com período. As pendências passam ao substituto e voltam ao fim, com registro.
8. **Mover e inativar** com prévia do impacto e destino obrigatório para o que ficar sem lugar.
9. Os modelos prontos da etapa 130 passam a criar a estrutura por aqui.

## Pronto quando

- Criar duas fábricas, três escritórios e cinco setores pela tela, com responsáveis diferentes, em instância vazia.
- Responsável suspenso gera alerta e aparece na verificação de prontidão.
- Ciclo, tipo incompatível e responsável de outra fábrica são recusados na tela e na API.
- Substituição com início e fim funciona com relógio controlado no teste.
- Dois fusos diferentes mostram o prazo correto do mesmo evento.
- Os testes de estrutura anteriores continuam passando.

## Commit

`feat(cadastros): [132] cadastrar fábrica, escritórios e setores com responsáveis reais`
