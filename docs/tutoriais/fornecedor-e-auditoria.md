# Revisar um fornecedor e auditar respostas

Você vai bloquear uma saída de dados, aprovar e revogar um fornecedor, e ver uma pergunta sem fonte ser retida.

Este é um exercício de controle, não uma orientação jurídica. Em um caso real, uma pessoa qualificada decide sobre saúde, base legal e transferência internacional.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232. Se precisar, siga a [instalação](../../SUBIR-SIMULADO.md).
- Os exemplos terminam em `01`. Troque o número a cada repetição.
- Pessoas: Lia, da Autoria, Ana, de Produto, Davi, de Operações, Rui, da Engenharia, e Carla, de QA.
- O fornecedor é inventado. Nenhum dado é enviado.

## Fornecedor

1. Como Lia, abra **Governança → Segurança e privacidade**.
2. Em **Fornecedores e saída de dados → Testar uma saída**, use destino `Tradutor fictício 01`, finalidade `integração`, classe Pública e conteúdo `Texto de ensaio`. A saída é recusada.
3. Use **Propor fornecedor** com estes valores:

   | Campo | Valor |
   |---|---|
   | **Nome do destino** | `Tradutor fictício 01` |
   | **Finalidades** | `integração` |
   | **Classe máxima** | Pública |
   | **Termos e versão** | `Termo fictício 1.0` |
   | **Uso para treinamento** | não usa |
   | **Retenção** | `nenhuma` |
   | **Suboperadores** | `nenhum` |
   | **Região** | `Brasil` |
   | **Salvaguardas** | `Cifra em trânsito` |
   | **Validade** | `31/12/2027` |
   | **Responsável** | `Ana` |
   | **Evidência da revisão** | `Checklist fictício` |

4. Como Ana, use **Decidir** no cartão do fornecedor, com `aprovar` e o motivo `Termos lidos`.
5. Repita **Testar uma saída** e compare a decisão.
6. Como Ana, use **Decidir** com `revogar` e o motivo `Fim do ensaio`.

Perguntas para um caso real:

- O fornecedor treina com os dados?
- Por quanto tempo guarda? Em que país?
- Quem são os suboperadores?
- Como apaga?
- Há contrato e mecanismo de transferência aceitos?

## Resposta com prova

1. Como Davi, abra **Conhecimento → Memória → Respostas com prova**.
2. Em **Definir regime**, use o assunto `clínica 01` e 180 dias. Marque **Guardar o trecho citado**.
3. Como Lia, em **Perguntar**, escolha o assunto e escreva `Qual o ramal do almoxarifado 01?`. A resposta é bloqueada, porque não há documento que a sustente.
4. Como Rui, em **Manuais e revisões → Nova revisão**, use código `radio-01`, título `Radiografias 01` e este texto:

   ```text
   # Guarda
   A radiografia 01 é guardada por dez anos.
   ```

5. Como Carla, use **Revisar** no cartão do manual, com `aprovar`.
6. Como Lia, pergunte `Por quantos anos a radiografia 01 é guardada?`. A resposta traz "dez anos" e a fonte.
7. Abra o cartão que começa com `Prova` e use **Reabrir prova**.

## Resultado esperado

- A primeira saída foi recusada. Confira em **Quem acessou**, na tela de segurança.
- A pergunta sem documento não teve resposta afirmativa e abriu uma pendência em **Revisão humana**.
- A prova reaberta mostra o trecho citado.

## Limpeza

1. O fornecedor já está revogado.
2. Como Carla, em **Revisão humana**, use **Registrar tratamento** na pendência.
3. Como Davi, em **Definir regime**, informe `clínica 01` e desmarque **Ativo**.
4. Se quiser apagar o texto do manual, Davi usa **Expurgar revisão**.

As telas completas estão em [Segurança e privacidade](../manuais/governanca/seguranca.md) e [Memória](../manuais/conhecimento/memoria.md).
