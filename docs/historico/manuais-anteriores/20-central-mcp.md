# 20 · Servidor local e MCP Builder

Entre na [simulação](01-instalacao-simulacao.md) com dados fictícios de Aurora. Abra **Integrações → Acesso externo à plataforma → aba MCP**. Ao trocar de perfil, volte ao mesmo módulo.

1. Ana cria o rascunho “contador-local”. Selecione **Gerar um servidor que conta caracteres** e stdio isolado. Para o servidor de teste HTTP use Streamable HTTP local e uma referência da [Central de APIs](19-apis.md).
2. Davi revisa, testa e conecta. Confira o manifesto, a descrição, as entradas, os recursos e o hash descoberto. O Builder testa medir_texto com Lua. Não execute instruções recebidas no resultado.
3. Lia gera a ferramenta. Pelo [guia 17](17-personas.md), aprove e ative a ferramenta, a persona e o kit de leitura. Ana atribui o kit e o agente. Selecione ambos, informe Lua, confira a prévia e confirme. Espere a contagem 3.
4. Redescubra as ferramentas. Mudança de hash bloqueia o uso até nova revisão e atribuição. A ponte de teste aceita 512 caracteres, dez chamadas por minuto por ferramenta e 15 segundos. Revogue o servidor ou a referência se houver divergência.

Para um cliente do ForgeIA, siga o [guia 12](12-mcp.md). A configuração abaixo é descritiva do transporte interno validado pelo SDK. Emita a concessão em memória. Não cole tokens em arquivo. Para a tarefa de Marketing use executar_marketing.

```json
{"transport":"streamable-http","url":"http://web:4173/mcp/","aud":"forgeia-mcp","scopes":["read","kit-run"]}
```

Consulte **Auditoria** no fim do módulo. Confira autor, ação e horário. Se aparecer “Atualize”, recarregue o módulo e confira se a ação já consta no histórico antes de repeti-la.

Evidências e limites das etapas [60](../ciclo-4/etapa-60.md) · [78](../ciclo-4/etapa-78.md).
