# 15 · Revisar um fornecedor e auditar respostas

Você vai bloquear uma saída, aprovar e revogar um fornecedor, e ver uma pergunta regulada sem fonte ser retida.

> É um exercício de controle, não uma orientação jurídica. Em um caso real, uma pessoa qualificada decide sobre saúde, base legal e transferência internacional.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232 ([instalação](../manuais/01-instalacao-simulacao.md)).
- Use nomes novos a cada repetição. Os exemplos trazem o final `01`: troque por outro número.
- Perfis Lia, Ana (Produto) e Davi.

## Parte A · fornecedor

1. Como Lia, abra **Segurança e privacidade → Fornecedores e saída de dados → Testar uma saída**. Destino `Tradutor fictício 01`, finalidade `integração`, classe Pública e conteúdo `Texto de ensaio`. A saída é recusada.
2. Use **Propor fornecedor** com o mesmo nome e finalidade. Preencha classe Pública, termos `Termo fictício 1.0`, treinamento `não usa`, retenção `nenhuma`, suboperadores `nenhum`, região `Brasil`, salvaguardas `Cifra em trânsito`, validade `31/12/2027`, responsável `Ana` e evidência `Checklist fictício`.
3. Como Ana, use **Decidir** com `aprovar` e o motivo `Termos lidos`.
4. Repita **Testar uma saída** e depois use **Decidir** com `revogar`.

Perguntas para um caso real: o fornecedor treina com os dados? Por quanto tempo guarda? Em que país? Quem são os suboperadores? Como apaga? Há contrato e mecanismo de transferência aceitos?

## Parte B · documentos e prova

1. Como Davi, abra **Memória e provas → Resposta com prova → Definir regime**. Assunto `clínica 01`, 180 dias, e marque Guardar o trecho citado.
2. Como Lia, use **Perguntar** nesse assunto: `Qual o ramal do almoxarifado 01?`.

A resposta é "Bloqueada: sem suporte documental" e gera uma pendência.

3. Como Rui, em **Manuais e revisões → Nova revisão**, registre código `radio-01`, título `Radiografias 01` e este texto. Carla usa **Revisar** com `aprovar`.

   ```text
   # Guarda
   A radiografia 01 é guardada por dez anos.
   ```

4. Como Lia, pergunte `Por quantos anos a radiografia 01 é guardada?`. A resposta traz "dez anos" e a fonte.
5. Abra o cartão **Prova** e use **Reabrir prova**.

## Prova

A primeira saída foi recusada e registrada em **Quem acessou**. A pergunta sem documento não teve resposta afirmativa.

## Limpeza

O fornecedor já está revogado. Em **Definir regime**, desmarque Ativo. Em **Revisão humana**, registre o tratamento da pendência. Davi pode usar **Expurgar revisão** no manual.
