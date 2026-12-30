# Relatórios

Monta relatórios e painéis com os dados da fábrica, passa por revisão e entrega às pessoas certas. Dispensa SQL.

Menu: **Acompanhar → Relatórios**. Situação: **Relatórios e painéis** é real. **Análise de base** existe só na simulação.

## Quem pode

| Perfil, permissão ou função | O que faz |
|---|---|
| Quem lê Painéis | Vê painéis e relatórios publicados |
| Quem edita Painéis, como o Administrador | Cria, copia e envia para revisão |
| Função QA, diferente de quem criou | Aprova ou devolve |
| Funções Produto e Operações | Publicam |
| Quem tem Exportar | Baixa os arquivos |

O acesso de quem lê é conferido sempre. Quem não pode ver pessoas recebe essas colunas ocultas.

## Relatórios e painéis

### Começar pelos modelos

1. Na seção **Relatórios**, escolha **Criar os três modelos**.
2. Confira cada um: capacidade e filas, qualidade de código e releases, e incidentes com prazo.
3. Peça a revisão de QA. Os três já nascem em revisão.

### Criar um relatório

1. Vá à seção **Construtor**.
2. Escreva **Título do relatório**.
3. Em **Fonte**, escolha de onde vêm os dados. Se houver, use **Relacionar com**.
4. Use **Incluir grupo** para agrupar.
5. Use **Incluir cálculo** para somar, contar ou tirar a média.
6. Use **Incluir filtro** para limitar.
7. Escolha **Gráfico** e **Ver prévia**.
8. Escolha **Gravar relatório**.

A fórmula `contagem()` conta linhas. A lista completa está em **Funções e colunas**.

### Revisar e publicar

1. Quem criou usa **Enviar para revisão**. A plataforma confere os números.
2. Uma pessoa de QA abre **Revisar**, aprova ou devolve e escreve o motivo.
3. Produto ou Operações usa **Publicar**.
4. Para retornar à versão anterior, use **Voltar versão**.

### Pedir trabalho a partir de um relatório

Num relatório publicado, use **Levar a um setor**. O setor recebe os números do relatório como dado. Veja [Trabalho dos setores](../trabalho/demandas.md#trabalho-dos-setores).

### Montar um painel

1. Na seção **Novo painel**, escreva o nome.
2. Marque os quadros. Só entram relatórios publicados.
3. Escolha **Criar painel**.
4. Arraste os quadros ou use os botões de mover e de largura.

O botão **Modo TV** do painel aumenta os quadros e atualiza a cada minuto. Esc volta ao normal.

### Entregar às pessoas

1. Abra um relatório publicado e escolha **Distribuir**.
2. Escolha pessoas, frequência e formato: PDF, XLSX ou CSV.
3. Nas datas combinadas, use **Entregar o que venceu**.

A pessoa recebe um aviso no portal e usa **Baixar**. O acesso é conferido de novo nessa hora. Nada vai por e-mail.

## Análise de base

A aba compara o cálculo do banco com um cálculo independente, sobre uma base de exemplo.

1. Em **Calcular métricas**, escolha base, início, fim e setores. O período vai de 1 a 92 dias.
2. Escolha **Calcular** e confira se os dois resultados batem.
3. Escolha **Gerar relatório reprodutível**.
4. Outra pessoa, de QA, usa **Aprovar relatório** ou **Devolver relatório**.

**Montar publicação Power BI** prepara o pedido e mostra o conteúdo. Nada é enviado.

Em homologação e produção, a aba aparece como indisponível. Use **Relatórios e painéis**.

## Resultado

O relatório publicado aparece em **Ver** e pode entrar em painéis. Cada versão guarda quem criou, aprovou e publicou.

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| “A versão precisa da aprovação de QA” | Falta a revisão. | Peça a uma pessoa de QA. |
| “Só relatório publicado entra no painel” | O relatório é rascunho ou está em revisão. | Publique antes. |
| “Publique antes de distribuir” | Ainda não há versão publicada. | Publique antes. |
| “Versão já enviada” | Ela já está em revisão. | Aguarde a decisão. |
| “O painel mudou. Atualize” | Outra pessoa salvou antes. | Atualize e refaça. |

## Limites

- Até 6 blocos por relatório, 12 quadros por painel e 500 linhas por bloco.
- A entrega depende de alguém usar **Entregar o que venceu**.
- As fontes são fixas: demandas, planos, publicações, artefatos, pipelines, defeitos, chamados, prazos e chamadas de IA.
- Resultados iguais podem ser reaproveitados por até 60 segundos.

## Veja também

- [Tutorial: primeiro relatório](../../tutoriais/primeiro-relatorio.md)
- [Métricas](metricas.md)
- [Dados e SQL](../engenharia/dados.md)
