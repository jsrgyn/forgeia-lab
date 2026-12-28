# Qualidade e evidências

Liga cada critério da demanda a um teste, a um resultado e a uma decisão humana. A aprovação vale para uma revisão e um pacote.

Menu: **Qualidade → Qualidade e evidências**. Situação: real. As execuções isoladas rodam na plataforma. Os relatórios de outras ferramentas entram por arquivo.

## Quem pode

| Ação | Quem |
|---|---|
| Ver | Perfis Administrador, Operador, Suporte e Auditor |
| Registrar requisito | Administrador e Operador |
| Incluir caso, importar relatório, retestar e decidir | Função QA |
| Usar execução da integração | Função QA ou Engenharia |
| Classificar defeito | Função QA ou Produto |
| Informar correção | Função Autoria ou Engenharia |

Quem enviou a revisão não decide a qualidade dela.

## Antes de começar

- Tenha a [demanda](../trabalho/demandas.md) com critérios claros.
- Rode a mudança em [Integração e entrega](../engenharia/entrega.md). A revisão e o pacote vêm de lá.

## Central de qualidade

### Do requisito à decisão

1. Em **Registrar requisito**, use o código da demanda e escreva um critério por linha.
2. Em cada requisito, use **Incluir caso**. **Nome igual ao do relatório** precisa repetir o nome do teste.
3. Cubra cada critério com um caso obrigatório. Inclua ao menos um cenário positivo e um negativo.
4. Abra **Execuções** e use **Usar execução da integração contínua**.
5. Leia a tabela do requisito. O selo passa a Completa quando nada falta.
6. Use **Decidir qualidade** e escreva o motivo.

### Importar um relatório

1. Em **Importar relatório**, escolha **Formato**.
2. Informe **SHA** e **Digest** da revisão testada.
3. Envie o arquivo em **Relatório**, até 900 KB.

São aceitos JUnit, Playwright, Jest, Cucumber, Robot Framework, Allure, k6, JMeter, Locust, Gatling, Jenkins, Pact, SonarQube, JaCoCo e lcov. Importar um relatório não é executar a ferramenta.

### Medir carga

**Carga limitada** chama uma função do projeto em um servidor descartável. São até 200 pedidos e 4 simultâneos.

### Tratar um defeito

1. Um caso que falha abre um defeito sozinho.
2. Use **Classificar** para definir severidade, prioridade e responsável.
3. Quem programa usa **Informar correção** com outra revisão.
4. A função QA usa **Retestar**. O defeito fecha se o caso passou. Se falhou, reabre.

## Casos e provas

Registro separado, por versão, para casos e arquivos de prova.

1. A função QA cria o caso em **Novo caso de teste** e usa **Salvar caso**.
2. Em **Importar resultado**, envia o arquivo. O formato do executor isolado já traz a versão e o artefato.
3. Cada falha real abre um item em **Defeitos**.
4. Quem programa usa **Marcar corrigido**. A função QA usa **Registrar reteste**.
5. Em **Liberação por versão**, leia as pendências. Sem pendência, use **Aprovar como QA humano**.

Marque **Resultado inventado, só para ensaio** quando o dado não for real. Ele não abre defeito.

**Ferramentas, edições e limites** mostra o pedido que seria enviado a Jira, Xray, Zephyr, TestRail e Qase. Nada é enviado.

## Resultado

A fila de demandas só aceita a aprovação de QA se a **Central de qualidade** tiver decisão favorável para a versão atual. Um defeito aberto depois derruba a decisão.

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| `Evidência incompleta` | Falta caso, resultado ou correção | Leia a lista que acompanha a mensagem |
| `Sem decisão de qualidade para esta demanda` | Ninguém decidiu | Decida na **Central de qualidade** |
| `A decisão de qualidade é de uma versão anterior da demanda` | A demanda mudou | Confira e decida outra vez |
| `A correção precisa de outra revisão` | A revisão corrigida é a mesma que falhou | Envie a mudança e escolha a outra revisão |
| `SHA ou digest inválido` | Texto incompleto | Copie os dois valores da execução |

## Limites

- Um caso que passou e falhou na mesma revisão conta como instável. Ele não aprova.
- Falha de teste sem caso ligado também bloqueia.
- Jira e as outras ferramentas de gestão não estão conectadas.

## Veja também

- [Avaliação de IA](avaliacao-ia.md)
- [Minhas atividades](../trabalho/atividades.md)
- [Todas as operações e campos](../referencia-operacoes.md)
