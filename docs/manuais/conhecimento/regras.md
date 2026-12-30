# Regras da fábrica

Regras que acompanham todo trabalho dos agentes. Uma pessoa escreve e outra aprova.

Menu: **Conhecimento → Regras da fábrica**. Situação: real nos três ambientes. Em homologação e produção, a fábrica nasce sem regras.

## Quem pode

A pessoa precisa de duas coisas: o perfil Administrador ou Curador de conhecimento, e a função certa.

| Função | Escrever | Propor mudança | Aprovar ou recusar |
|---|---|---|---|
| Produto, Autoria | sim | sim | não |
| Engenharia, QA | não | não | sim, regra de outra pessoa |
| Operações | não | não | não |

## Antes de começar

A fábrica precisa de pelo menos duas pessoas: uma escreve e outra aprova. Veja [Usuários](../cadastros/usuarios.md).

São seis documentos de regra. Todos precisam estar aprovados para os agentes trabalharem.

| Documento | Conteúdo |
|---|---|
| **Regras globais** | valem para toda a fábrica |
| **Regras do sistema** | valem para um sistema |
| **Regras do módulo** | valem para uma parte do sistema |
| **Modelo de dados** | tabelas e campos |
| **Relações do banco** | ligações entre tabelas |
| **Regras de código** | padrões de programação |

## Passos

### Escrever a primeira versão

1. Abra **Conhecimento → Regras da fábrica**.
2. Escolha o documento que falta.
3. Escreva uma regra por linha, com até 2.000 caracteres no total.
4. Envie. A situação passa a **Espera aprovação**.

Leia com cuidado antes de enviar. Uma versão enviada não é corrigida: outra pessoa recusa e você manda outra.

### Aprovar

1. Entre com uma pessoa de função Engenharia ou QA.
2. Abra a versão que espera aprovação.
3. Leia as regras e escreva o motivo, com até 160 caracteres.
4. Aprove. A situação passa a **Em vigor**.

A aprovação não pode ser desfeita.

### Recusar

1. Abra a versão que espera aprovação e use **Recusar**.
2. Escreva o motivo. Ele fica no histórico, para quem escreveu.

A regra em vigor não muda. Quem escreve pode mandar outra versão.

### Propor uma mudança

1. Abra um documento global, de sistema ou de módulo que esteja em vigor.
2. Escolha **Propor mudança**.
3. Mude o **Formato da resposta** ou o **Limite de caracteres**.
4. Escolha a força: obrigatória ou preferência.
5. Marque **Mudança crítica** se quem tem atividade aberta precisa ser avisado.
6. Envie para aprovação.

Entre duas preferências, vale a mais específica. Uma regra obrigatória não é trocada por outra.

### Ver o que vale para um trabalho

1. Na parte de atividades, escolha **Abrir atividade**.
2. Confira as regras fixadas. Elas não mudam durante a atividade.
3. Para guardar, use **Baixar em JSON**. Exige permissão de exportar.

## Resultado

Os seis documentos aparecem como **Em vigor**. A tela de [Roteiro de implantação](../inicio/roteiro.md) deixa de apontar regras em falta.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| Faltam regras aprovadas nesta fábrica | algum dos seis documentos não está em vigor | escreva ou aprove o que falta |
| Há uma versão em revisão | outra versão espera aprovação | aprove ou recuse a que espera |
| Este documento já foi cadastrado | já existe primeira versão | use a proposta de mudança |
| Conflito obrigatório | duas regras obrigatórias se contradizem | decida qual vale e proponha a mudança |
| A tela não aparece no menu | sua função não é editorial | peça a função ao administrador |

## Limites

- Depois de aprovadas, as linhas de texto da regra não mudam pela tela. Só mudam formato e limite.
- Quem escreveu não retira a versão enviada. Outra pessoa precisa recusar.
- Para conteúdo que muda com frequência, use [Documentos](documentos.md) e [Bases de conhecimento](bases.md).

## Veja também

- [Memória](memoria.md)
- [Perfil Curador](../papeis/curador.md)
- [Referência de operações](../referencia-operacoes.md)
