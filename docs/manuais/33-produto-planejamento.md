# 33 · Produto, quadro, sprint e cronograma

- **Para quem:** Produto, Autoria e liderança.
- **Menu:** **Processos e projetos → Projetos e planejamento**.
- **Situação:** real. A troca com o Microsoft Project é por arquivo XML, e o arquivo não foi aberto no produto da Microsoft.
- **Comece por:** [tutorial 7 · Primeiro projeto](../tutoriais/07-primeiro-projeto.md).
- **Campos:** [referência 31](31-referencia-operacoes.md#produto-e-planejamento).

Quadro, sprint, backlog e cronograma mostram o mesmo registro. Mudar em um lugar muda nos outros.

## O que você pode fazer

| Quero… | Seção | Botão | Como confirmar |
|---|---|---|---|
| Começar um plano | Novo plano | **Criar plano** | O quadro aparece com o nome do plano |
| Escrever um requisito com critérios | Backlog e roadmap | **Salvar item**, tipo Requisito | O item recebe um número |
| Quebrar em tarefas | Backlog e roadmap | **Dividir requisito em tarefas** | Uma tarefa por linha, já ligada ao requisito |
| Ver o roadmap | Backlog e roadmap | Itens do tipo Épico e Marco | A ordem segue prioridade e datas |
| Mover trabalho | Quadro Kanban | **Mover … para …**, ou arraste | A coluna muda; o limite é conferido |
| Planejar uma sprint | Sprints | **Planejar sprint**, **Incluir itens**, **Iniciar** | A soma de pontos aparece contra a capacidade |
| Encerrar a sprint | Sprints | **Encerrar sprint** | Pede revisão e retrospectiva |
| Ver o caminho crítico | Cronograma | — | As barras críticas ficam destacadas |
| Congelar o combinado | Linha de base | **Gravar linha de base** | **Comparar planejado e real** mostra a diferença |
| Desenhar o processo | Fluxogramas | **Publicar** no diagrama | Só publica se o fluxo for válido |

### Escrever tarefas de uma vez

Em **Dividir requisito em tarefas**, cada linha tem título, dias, responsável e as linhas de que depende:

```text
Criar aviso | 3 | Rui
Testar aviso | 2 | Carla | 1
Publicar guia | 1 | Lia | 1
```

No item, a dependência usa o número dele. `5+2` significa depois do item 5, com dois dias de folga.

### Usar o quadro sem mouse

Vá até **Mover 2 · Criar aviso para Em andamento** com a tecla Tab e pressione Enter. O limite vale para mouse, teclado e API.

## Trocar com o Microsoft Project

1. Em **Linha de base e Microsoft Project**, use **Exportar plano** e escolha XML. CSV é a alternativa para quem não importa XML.
2. No Project, abra o arquivo XML.
3. Para voltar, salve como XML no Project e use **Importar XML do Project**. A importação sempre cria um plano novo.
4. Use **Comparar com outro plano** para ver as diferenças.

Vão no arquivo: título, hierarquia, calendário, feriados, duração, prioridade, dependências, marcos e linha de base. Não vão: critérios de aceite, pontos, raia, sprint e coluna. A tela avisa o que foi simplificado na leitura. Arquivos MPP não são lidos nem gravados.

## Capacidade da equipe

Para saber se a equipe comporta o volume, use **Métricas e capacidade** → **Comparar equipes** ([guia 40](40-relatorios-paineis.md#simular-a-capacidade)). O resultado é simulado e vem marcado assim.

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| "Limite de N" ao mover | Conclua ou devolva um item da coluna antes |
| Ciclo de dependência | Retire uma das dependências; o erro cita os itens |
| Fluxo não publica | Toda decisão precisa de duas saídas e todo caminho precisa chegar ao fim |

## Limites e retorno

Até 300 itens por plano. Só há dependência de término para início. Um plano não tem botão de exclusão: use nomes que identifiquem ensaios. Para desfazer um fluxograma, compare versões e publique de novo a anterior.
