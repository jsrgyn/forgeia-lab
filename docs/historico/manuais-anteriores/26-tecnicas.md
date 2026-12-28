# 26 · Análise e execução técnica isolada

Entre na [simulação](01-instalacao-simulacao.md) com dados fictícios de Aurora. Abra **Engenharia → Código e tecnologias → aba Verificações**. Ao trocar de perfil, volte ao mesmo módulo.

1. Selecione uma ferramenta e mantenha o exemplo da tela na primeira execução. Lia pode testar JSON com o objeto abaixo. Clique em Analisar entrada e confira nível, linha e mensagem de cada apontamento.
2. Para HTML5, CSS, SVG, Markdown e YAML compare o original com os diagnósticos. Dockerfile e Compose recebem análise estática. Nenhum deles abre um motor Docker.
3. Para SQL selecione um alias de leitura da etapa 48. Use SELECT ou WITH, confira o plano e até 20 linhas. Para Git use somente o repositório descartável do exemplo. O executor SSH usa chave efêmera e destino interno fixo.
4. Shell, bash e PowerShell só aceitam o subconjunto do ambiente isolado, sem rede. Compare stdout, stderr e código de saída. Não tente ampliar acessos se uma instrução for recusada.
5. Em Prompts mantenha as variáveis e os casos de regressão do exemplo. Informe um nome único e salve apenas após a avaliação. Uma falha mantém a versão anterior. Em **Registrar no catálogo de kits**, siga o [guia 17](17-personas.md) antes de usar com agente. Suspenda o kit para interromper o acesso.

```json
{"texto":"Horta Azul"}
```

A entrada tem limite indicado por ferramenta. Ao atingir 30 análises por minuto aguarde a próxima janela. O diário registra categoria, tamanho e hash.

Consulte **Auditoria** no fim do módulo. Confira autor, ação e horário. Se aparecer “Atualize”, recarregue o módulo e confira se a ação já consta no histórico antes de repeti-la.

Evidências e limites das etapas [67](../ciclo-4/etapa-67.md).
