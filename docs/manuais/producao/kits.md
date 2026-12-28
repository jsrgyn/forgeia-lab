# Kits

Um kit é um exercício guiado de uma área, com agente, persona e habilidades próprias. Serve para ver o caminho completo de um trabalho antes de montar o seu.

Menu: **Produção por área → Kits**. Situação: só na simulação. Em homologação e produção, a tela mostra **Indisponível neste ambiente.** e o motivo.

Todos os dados dos kits são inventados. Nada é enviado, publicado ou cobrado. Para trabalho real, cadastre seus próprios [agentes](../cadastros/agentes.md), [habilidades](../cadastros/ferramentas.md) e [bases](../conhecimento/bases.md).

## Quem pode

| Tarefa | Quem |
|---|---|
| Ver | Administrador, Operador, Suporte, Auditor |
| Preparar o kit | Administrador ou Operador |
| Criar o agente do kit | Administrador |
| Trabalhar no kit | Administrador ou Operador, com a função pedida |

Cada decisão pede uma função. Quem fez não aprova. Na simulação, troque de pessoa para seguir o caminho.

## Preparar um kit

1. Abra **Produção por área → Kits** e escolha a aba da área.
2. Na **Preparação do kit**, escolha **Preparar rascunhos**.
3. Escolha **Criar agente**.
4. Avalie cada habilidade da lista.
5. Em [Personas e especialidades](../cadastros/personas.md), revise, aprove e ative os itens, e atribua o kit ao agente. Outra pessoa aprova.

O kit pronto aparece como **Ativo**.

## Aba Direção

Metas do trimestre, cenários de orçamento e registro da decisão.

1. Uma pessoa de Autoria usa **Planejar trimestre** e informa o orçamento em reais.
2. Abra o plano e compare os cenários.
3. Uma pessoa de Produto escolhe um cenário, escreve o motivo (10 a 300 caracteres) e usa **Registrar decisão**.
4. Baixe com **Baixar relatório de diretoria**.

## Aba Jurídico

Revisão de um contrato fictício. O resultado não vale como parecer.

1. Uma pessoa de Autoria usa **Revisar contrato** e informa o prazo de alerta, de 1 a 60 meses.
2. Leia os riscos: probabilidade vezes impacto.
3. Uma pessoa de QA marca os controles e usa **Registrar conferência**.
4. A pessoa indicada na revisão usa **Aprovar em simulação**.

## Aba Operações

Um incidente de treino, do aviso ao relatório final.

1. Uma pessoa de Autoria usa **Simular incidente na fila** e depois **Revisar comunicado**.
2. Uma pessoa de QA simula o procedimento e o retorno.
3. Autoria usa **Produzir pós-mortem**.
4. Produto usa **Aprovar pós-mortem**.

## Aba Finanças

Fechamento mensal inventado. Não substitui contador.

1. Uma pessoa de Autoria ou Produto usa **Calcular fechamento**. A receita mínima é R$ 2.000.
2. Abra o fechamento e veja as diferenças entre livro e banco.
3. Use **Baixar planilha**.

## Aba Dados

Gera dois grupos de dados inventados, procura valores fora do comum e compara as médias.

1. Cadastre antes um banco de leitura em [Dados e SQL](../engenharia/dados.md).
2. Use **Gerar e analisar dados** e informe o banco, a semente e de 100 a 500 linhas.
3. Leia a conclusão. Ela vale só para esses dados.

A mesma semente repete os mesmos dados.

## Aba Vendas

Um funil com contas fictícias.

| Ação | Função |
|---|---|
| **Criar oportunidade**, **Qualificar**, **Gerar proposta** | Autoria |
| **Confirmar revisão** | QA |
| **Aprovar proposta** | Produto |
| **Agendar retorno** | Operações |
| **Registrar venda**, **Registrar perda** | Autoria |

Sem consentimento do contato, a oportunidade não avança. O perfil ideal tem de 10 a 200 pessoas, em Serviços ou Educação.

## Abas Social & Conteúdo, Marketing e Design

As três seguem o mesmo caminho.

1. Autoria cria a pauta ou o briefing e gera o rascunho.
2. Em Social & Conteúdo, Autoria decide as sugestões de texto e usa **Produzir peças**. As imagens vêm aprovadas da aba Imagem de [Texto, imagem, áudio, vídeo e documentos](midia.md).
3. QA revisa com a persona revisora do kit, que precisa estar ativa.
4. Produto aprova.
5. Em Social & Conteúdo, Operações usa **Agendar em simulação** e inscreve os contatos fictícios.

Em Marketing, **Verificar um texto** compara a frase com a lista de práticas proibidas. Em Design, Produto pode aplicar ao portal um tema aprovado no contraste.

## Aba Programação

As respostas do agente são simuladas. Os testes rodam de verdade, em um serviço isolado.

1. Crie a demanda de exemplo.
2. Uma pessoa de Engenharia usa **Aprovar plano**. Quem pediu não aprova.
3. Use **Rodar teste vermelho**. Ele precisa falhar.
4. Implemente a correção.
5. Outra pessoa de Engenharia usa **Aprovar revisão**.
6. Uma pessoa de QA usa **Executar QA**.

A aba também consulta documentação por versão e guarda memórias com validade.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| Perfil sem autorização | sua função não participa do kit | troque de pessoa |
| Ação reservada ao perfil de | a ação é de outra função | troque para a função citada |
| Etapa incompatível | falta uma decisão anterior | siga a ordem da aba |
| Persona revisora inativa | o kit revisor não foi ativado | conclua a preparação |
| Revisão por pessoa diferente da autoria e de quem gerou | você produziu a entrega | peça a outra pessoa |
| Serviço técnico indisponível | o serviço isolado está parado | veja [Operação da instalação](../../instalacao/operacao.md) |

## Veja também

- [Simulação](../../../SUBIR-SIMULADO.md)
- [Referência de operações](../referencia-operacoes.md)
