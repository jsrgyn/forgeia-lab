# 35 · Qualidade, segurança e privacidade

- **Para quem:** QA, Engenharia, Produto e quem responde por dados pessoais.
- **Menus:** **Central de qualidade**, **Segurança e privacidade**, **Memória → Respostas com prova**.
- **Situação:** controles reais na simulação. Ferramentas externas entram por arquivo de resultado.
- **Campos:** [qualidade](31-referencia-operacoes.md#central-de-qualidade) e [segurança](31-referencia-operacoes.md#segurança-e-privacidade).

> Estes controles ajudam a cumprir regras. Eles não são parecer jurídico nem certificação. Base legal, regras de saúde e transferência internacional precisam de uma pessoa qualificada.

## Qualidade

A decisão vale para uma revisão e um pacote exatos. Se o código mudar, a evidência antiga não serve.

1. **Registrar requisito**, com um critério por linha. Carla usa **Incluir caso** para cada critério.
2. **Usar execução da integração contínua**, ou **Importar relatório** de outra ferramenta.
3. Se algo falhar, surge um defeito. Produto ou QA usa **Classificar**.
4. A autoria corrige e usa **Informar correção** com a nova revisão. Carla clica em **Retestar**.
5. Com tudo passando, Carla usa **Decidir qualidade**.

**Como confirmar:** o resumo mostra passou, falhou, pulado, instável e sem teste, cada um com o total. A fila de demandas só aceita QA quando existe esta decisão.

**Carga limitada** faz até 200 pedidos em uma chamada curta. Serve para achar piora, não para medir produção.

## DevSecOps

| Tarefa | Botão | Quem |
|---|---|---|
| Listar componentes | **Gerar SBOM** (CycloneDX) | todos |
| Trazer achados de código, dependência ou imagem | **Importar relatório defensivo** (SARIF, npm, OSV, Trivy) | todos |
| Aceitar um risco por tempo limitado | **Pedir exceção**, **Decidir exceção** | quem pede não decide |
| Garantir a origem | **Assinar pacote**, **Conferir pacote** | Operações assina |
| Liberar conta de serviço | **Conceder acesso de serviço**, com validade | revisão por Produto |
| Controlar segredo | **Registrar referência de segredo** | só o nome no cofre, nunca o valor |
| Avisar vencimento de certificado | **Cadastrar certificado** (só a parte pública) | todos |

Relatório ausente ou "Ferramenta indisponível" bloqueia. O sistema não trata a falta de resultado como aprovação.

## Revisar um fornecedor

Todo envio para fora passa por uma única decisão. Sem fornecedor aprovado, o envio é bloqueado.

1. Use **Propor fornecedor**: finalidades, classe máxima, termos, treinamento, retenção, suboperadores, região, salvaguardas e validade.
2. Ana lê os termos e usa **Decidir**.
3. Use **Testar uma saída** com texto inventado.
4. Para encerrar, Ana usa **Decidir** → `revogar`. A próxima chamada já é recusada.

Passo a passo: [tutorial 15](../../tutoriais/fornecedor-e-auditoria.md).

## Dados pessoais

| Obrigação que a equipe precisa atender | Apoio no ForgeIA | O que continua com pessoas |
|---|---|---|
| Registro das operações (LGPD, art. 37) | **Registrar tratamento** | Definir a base legal (arts. 7º e 11) |
| Direitos do titular (art. 18) | **Abrir solicitação de titular** e **Decidir** | Confirmar a identidade e responder |
| Revisão de decisão automatizada (art. 20) | Trace, prova e avaliação humana | Rever e explicar a decisão |
| Eliminação ao fim do tratamento (arts. 15 e 16) | **Esquecer** e **Expurgar revisão** | Decidir o que a lei manda guardar |
| Segurança e aviso de incidente (arts. 46 a 48) | Eventos, alertas e quem acessou | Avaliar o risco e comunicar |
| Transferência internacional (arts. 33 a 36) | Campo próprio no tratamento e no fornecedor | Escolher o mecanismo aceito pela ANPD |
| Encarregado (art. 41) | — | Indicar a pessoa e divulgar o contato |

Consultados em 25/12/2026: [texto da LGPD](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm) e [página da ANPD sobre transferência internacional](https://www.gov.br/anpd/pt-br/assuntos/assuntos-internacionais/transferencia-internacional-de-dados), que trata da Resolução CD/ANPD nº 19/2024. Confira a versão vigente antes de decidir.

O filtro de dados pessoais procura padrões, como CPF e e-mail, e alguns termos de saúde. Ele pode deixar passar um nome solto. Não cole dado real no laboratório.

Um texto apagado continua nas cópias de segurança anteriores até elas vencerem.

## Resposta com prova

Para assuntos regulados, use **Conhecimento → Memória → Respostas com prova** → **Definir regime** e **Perguntar**. Cada afirmação leva o documento, a revisão, a seção e o trecho. Sem fonte, a resposta é bloqueada e vai para revisão humana. **Reabrir prova** confere se o documento ainda é o mesmo. Quem perdeu o acesso ao manual não vê a prova. Detalhes no [guia 38](38-memoria-grafo-impacto.md).

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| Destino sem aprovação | Proponha o fornecedor; não contorne pelo conector |
| Conteúdo acima da classe | Reduza o conteúdo ou reveja a classe com Produto |
| Exceção vencida | Corrija o achado ou peça outra, com novo prazo |

Quem acessou o quê fica na seção **Quem acessou**.
