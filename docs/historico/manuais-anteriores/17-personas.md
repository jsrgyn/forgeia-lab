# 17 · Personas, habilidades e kits

Entre na [simulação](01-instalacao-simulacao.md) com dados fictícios de Aurora. Abra **Cadastros da fábrica → Personas e especialidades → aba Pacotes**. Ao trocar de perfil, volte ao mesmo módulo.

1. Ana habilita o módulo no ambiente. Em **Novo item**, selecione Área e informe Horta se ainda não existir. A área organiza o catálogo.
2. Lia cria a persona Semente em Horta. Informe papel redatora, tom direto, responsabilidade de redigir avisos, limite de nunca publicar, critério de citar a fonte, revisora Flora e responsável humana Carla. Crie Flora separadamente, com outro papel.
3. Para uma skill, use “Repetir texto”, instrução “Repita o texto recebido”, entrada texto, saída resultado, teste Lua, exemplo Lua e esperado Lua. Para uma ferramenta interna de leitura use a origem laboratório, licença própria, esquemas iniciais, escopo de leitura concedido, 30 chamadas por minuto, dez segundos e sem custo. O cadastro não instala um executor.
4. Salve cada rascunho. Lia envia à revisão, Ana aprova após conferir a versão e Davi ativa. Para skills executáveis, avalie no módulo do kit antes de enviar. Escolha as dependências ativas em um novo kit Horta local e repita as aprovações. O servidor adota o verificador “não vazio” por padrão. A área não passa pelas ações de revisão dos itens.
5. Em Atribuições, Ana concede o kit à persona no escopo autorizado e atribui a persona ao agente de ensaio. Em Permissões efetivas, selecione esse agente e simule a chamada com o exemplo abaixo. Compare a versão e as alterações no histórico antes de conceder outra versão.

```json
{"texto":"Lua"}
```

Uma negativa de escopo pode prevalecer sobre uma concessão. Confira o vínculo antes de alterá-lo. Para interromper, suspenda com motivo. Remova a atribuição para retirar o acesso do agente. Revogar é definitivo.

## Transportar para homologação

1. Em Integrações → Acesso externo à plataforma → aba Pacotes de troca, Ana seleciona **Exportar Marketing · Rui com Rui** e baixa o ZIP assinado. Confira as dependências e a impressão digital.
2. Em homologação isolada, um operador autorizado habilita o catálogo e prepara Marketing. Importe o arquivo pelo formulário com destino staging-local. Não inclua chaves no ZIP.
3. Confira a impressão digital e submeta os itens importados ao mesmo fluxo de aprovação. Uma assinatura recusada exige novo pacote da origem. Suspenda o kit para voltar atrás. O teste do serviço está em `tests/transfer78.sh`. O login simulado não se estende à homologação.

Consulte **Auditoria** no fim do módulo. Confira autor, ação e horário. Se aparecer “Atualize”, recarregue o módulo e confira se a ação já consta no histórico antes de repeti-la.

Evidências e limites das etapas [57](../ciclo-4/etapa-57.md) · [78](../ciclo-4/etapa-78.md).
