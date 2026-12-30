# 162 · Kits de trabalho real

- Estado: VALIDADA em 30/12/2026 (UTC−3).
- Base: commit `0f31974`, da [etapa 161](etapa-161.md), branch `forgeia/ciclo-8-143-171`.
- Migração: nenhuma. Pacote novo: nenhum.
- **Não testado com serviço real.** A prova usou o servidor de contrato e o Simulador. O servidor de contrato escreve entregas que cumprem os itens de propósito.
- **Qualidade dos kits com modelo real: não medida.** A prova mostra que o caminho funciona, e não que o texto é bom.

## O que mudou

| Área | Mudança | Onde |
|---|---|---|
| Pacote | Formato fechado em YAML, compatibilidade, instalar, preparar, avaliar, ativar, atualizar, remover, criar, exportar e importar | [pacotes.py](../../apps/api/pacotes.py) |
| Dez kits | Equipe, agentes, habilidades, tarefas, conferências, um caso cada e decisão de pessoa no fim | [kits](../../apps/api/kits) |
| Agente | Em equipe, recebe só as habilidades da tarefa. Variante por provedor, quando houver medida | [motor.py](../../apps/api/motor.py), [skills.py](../../apps/api/skills.py) |
| Equipes | Campo Habilidades desta tarefa. Reaproveitar entregas quando só o modelo mudou | [equipes.py](../../apps/api/equipes.py), [partidas.py](../../apps/api/partidas.py) |
| Ferramentas | Pedir imagem: registra o pedido, e uma pessoa confirma o custo antes de gerar | [ferramentas.py](../../apps/api/ferramentas.py), [midia.py](../../apps/api/midia.py) |
| Tela | Aba Para instalar em Produção por área → Kits. Os exercícios continuam nas outras abas | [telas.json](../../apps/web/telas.json) |

## Pronto quando

| Critério | Resultado |
|---|---|
| Dez kits instalam em fábrica vazia e um caso de cada vai da partida à entrega, contra o contrato | OK em `kits162`, em instância descartável de homologação com fábrica recém-criada, sem agente nem modelo. A instância já tinha outras fábricas de prova |
| Social sem imagem mostra o que falta e funciona só com texto | OK. O Ilustrador fica de fora, a ferramenta não é oferecida ao modelo, e o cartão diz o motivo |
| Trocar o provedor refaz a conta e pede nova avaliação do que mudou | OK. Só o agente afetado é citado, e a entrega anterior a ele é aproveitada |
| Kit exportado abre em outra fábrica sem chave, memória nem dado da origem | OK entre duas fábricas da mesma instância, com outro provedor. O pacote foi aberto e lido em busca dos nomes de fábrica, pessoas, conexões, modelos, agentes e chaves. **Entre duas instalações diferentes: não testado** |
| Exercícios da simulação continuam passando | OK: os nove exercícios de área e `kits57` |
| Telas | OK em `tela162`, nas sete larguras, com acessibilidade |
| Caminho inteiro pela tela, em instância descartável | OK em `ensaio162`: instalar, aprovar por outra pessoa, preparar, avaliar, decidir, ativar e usar numa partida |

## Decisões

- **A persona do kit é o próprio agente**, com papel, objetivo e história. Nada é criado no catálogo de personas.
- **Nenhum kit da casa tem variante por provedor nem modelo avaliado.** Nada foi medido com modelo real. O formato aceita, e exige a medida.
- **Modelo vazio é escolha automática**, refeita a cada trabalho.
- **A nota** soma tarefas aceitas sem correção e conferências do caso. Não julga a qualidade do texto.
- **Mudar o modelo não para partidas em curso.** Pede nova avaliação.
- **Quem aprova habilidade** é da Engenharia e tem perfil de Curador. A regra já existia.
- **Remover não força a saída** do último agente de uma função. A regra é do cadastro, e a resposta diz o que ficou.
- **O pacote assinado usa “Kit” como projeto**, em vez do nome da fábrica.
- **Conhecimento no kit é só uma lista** do que ajuda ter em base. Documento não viaja no pacote.

## Defeitos achados e corrigidos

- A pergunta escrita para quem aprova uma tarefa de equipe não aparecia em Minhas atividades. Vinha da etapa 159.
- O filtro de dado sensível dos pacotes recusava “desenha” e “resenha”, por conterem “senha”.
- Aprovar a versão nova de uma habilidade exigia tirar a atual de uso. Agora só a ativação troca uma pela outra.
- O botão de aprovar habilidades não aparecia para quem podia aprovar.

## Revisão independente da fase

Duas sessões de agente receberam o diff e os critérios e só leram o código: uma de 157 a 160, outra de 161 e 162. Trouxeram 24 achados. Cada um foi conferido no código antes da correção.

| Achado | Correção | Prova |
|---|---|---|
| Tarefas simultâneas e colegas recebiam, cada um, toda a sobra do teto | Quem começa junto divide a sobra. O colega gasta do teto de quem pediu, até 70% do que resta | `revisao162_sim` |
| Pausar não segurava trabalho que esperava pessoa | A fila não entrega trabalho de partida que não está em execução | `revisao162_sim` |
| Entrada vinda de fora entrava no meio da instrução | Vai à parte, marcada como dado | `revisao162_sim` |
| A origem externa se perdia na correção e na orientação do gerente | A origem segue junto, e o texto do gerente é dado | `revisao162_sim` |
| Colega contornava a lista de ferramentas da tarefa | Ele herda a lista | `revisao162_sim` |
| Função escolhida dispensava Aprovar entrega | Vale a função e a permissão | `revisao162_sim` |
| Pedir imagem podia repetir depois de uma queda | Ela e as ações para fora deixam marca por chamada | `revisao162_sim` confere a marcação, sem derrubar o executor |
| Ferramenta retirada do agente valia na partida em curso | Para na hora | `revisao162_sim` |
| Teste valia depois de mudar agente ou habilidade | O teste guarda a versão de cada agente e as habilidades | `revisao162_sim`, `kits162_sim` |
| Repetir começava equipe pausada ou encerrada | Recusado | `revisao162_sim` |
| Regra crítica no meio deixava a partida parada sem motivo | Para com motivo. Repetir usa as regras de agora | `revisao162_sim` cobre a parada |
| Arquivo de entrega simulada sem selo | Nome começa com `simulado-` e a ficha mostra o selo | `revisao162_sim` cobre nome e registro |
| Cancelar por pessoa de alcance limitado podia deixar trabalho rodando | Quem conduz alcança todos os trabalhos da partida | Só leitura |
| Kit: mudança só no agente podia nunca entrar em uso | Preparar também aplica o que esperava | `kits162_sim` |
| Kit: equipe em uso recebia habilidade nova antes da avaliação | A versão ativa fica presa aos agentes e às habilidades avaliados | `kits162_sim` |
| Tarefa sem habilidade marcada não recebia nenhuma | Recebe as do cadastro, como diz o manual | `revisao162_sim` |
| Memória corrigida ou ampliada sobrevivia à remoção do documento | Herda o vínculo, e o texto da substituída também é apagado | `memoria161_sim` |
| Remover documento apagava memória com outra origem | Perde só a origem que saiu | `memoria161_sim` |
| Kit: ferramenta entregue sem aparecer, e a retirada voltava | O cartão lista todas. A que alguém tirou não volta | `kits162_sim` |
| Kit: “Atende com limite” virava “Falta” depois de instalar | O limite vale também para o agente instalado | `kits162` |
| Kit: agente que saía e voltava perdia o ajuste | Fica guardado e volta igual | `kits162_sim` |
| Criar kit empacotava rascunho não testado | Só a versão mais nova em uso, sem mudança esperando | `kits162_sim` |
| Kit importado podia trazer ordem em tarefa | Texto que tenta contornar regras é recusado em qualquer campo | `kits162_sim` |
| Instalar criava um orquestrador ativo sem dizer | A confirmação e a resposta dizem, e Remover cuida dele | `kits162` |

Ficou como está:

- **Kit importado não pede uma segunda pessoa para as tarefas.** Só habilidade tem revisão obrigatória, como em qualquer equipe trazida por arquivo. A importação exige assinatura conhecida e recusa texto suspeito, mas o filtro é por padrão de frase e não pega tudo.
- **Trocar o modelo vale na hora**, antes da nova avaliação. A tela e o manual avisam.
- **O limite de contexto da variante por provedor é contado em letras.** Nenhum kit da casa usa.

Achado pela regressão, fora da revisão: tarefa de equipe que falhava ocupava o agente para sempre, e na 12ª falha ele não recebia mais nada. Corrigido em [roster.py](../../apps/api/roster.py), com prova.

Limite antigo, visto na regressão e não corrigido: a fila entrega a demanda a qualquer agente da função, mesmo de outro setor. Se alguém pede ajuste no arquivo dessa entrega, o agente de outro setor não consegue abri-lo e devolve uma pergunta. Por isso `tela138` passa ou falha conforme o sorteio.

## Comandos

```sh
. ./engine.sh
sh tests/suite.sh kits162_sim revisao162_sim ferramentas158_sim memoria161_sim equipes160_sim rls
sh tests/suite.sh midia155_sim tela162.mjs tela157.mjs tela158.mjs tela159.mjs tela160.mjs telas129.mjs
python3 -B tests/kits162.py INSTANCIA
python3 -B tests/ensaio162.py INSTANCIA
python3 -B tests/docs118.py
```

`revisao162_sim` roda depois de `equipes160_sim`. `midia155_sim` roda sozinha: ao lado de outra prova que muda conexões, recebe conflito de versão.
