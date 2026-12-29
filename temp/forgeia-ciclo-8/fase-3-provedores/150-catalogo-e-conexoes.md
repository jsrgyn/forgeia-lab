# 150 · Catálogo de provedores e conexões

Fase 3 · Depende de: 145 e 149 · Pedidos 2 e 6

## Objetivo

Um lugar para escolher o provedor, cadastrar a credencial, testar e liberar modelos. Cada provedor segue o padrão comum e pode ter regras próprias, sem virar código espalhado.

## Ponto de partida

- `connections.py` tem adaptadores e um simulador em loopback. `model_profiles.py` descreve o modelo por tipo de trabalho. `gateway61.py` cadastra provedor de novo, para a fila simulada. `sec97` cadastra o fornecedor e os termos.
- Os endereços, cabeçalhos e avisos de cada serviço estão no [FONTES.md](../FONTES.md). Releia a página oficial de cada um.

## Construir

1. **Ficha do provedor em dado versionado**, um arquivo por provedor: endereços, autenticação, cabeçalhos fixos, rota de conferência, formato de pedido e de resposta, capacidades, parâmetros aceitos, limites, erros, política de uso de dados, link dos termos, data da conferência e quem conferiu.
2. **Regra padrão e regra própria.** O padrão cobre o formato compatível com OpenAI, tempo limite, repetição e cálculo de custo. A ficha declara só o que difere. A tela mostra "segue o padrão" ou "regra própria", item a item, e a pessoa pode ajustar o que a ficha permite.
3. **Provedores**: OpenAI, Anthropic, Google Gemini e DeepSeek, já citados no projeto; e Mistral, Groq, xAI, OpenRouter, Cohere e ElevenLabs. Mais um tipo **compatível com OpenAI**, com endereço informado e aprovação obrigatória. Provedor cuja documentação não confirmar um ponto entra como "não disponível", com o motivo.
4. **Antigravity** sai da lista se não houver integração documentada. Codex e Claude Code vão para a ponte pessoal, etapa 153.
5. **Assistente de conexão** em passos: provedor, o que ele faz com os dados, credencial, conferência, modelos, teto e alcance. O teto por mês é obrigatório, com aviso em 50%, 80% e 100%. Ao cadastrar, o fornecedor nasce em `sec97` para revisão, no mesmo assistente. Outra pessoa aprova; em instância com uma só pessoa, a tela explica a exceção e a registra.
6. **Conferência em dois níveis**: *credencial*, listando modelos; e *resposta*, com um pedido mínimo, custo estimado na tela e confirmação. Situações: Não verificada, Verificada em (data), Recusada, Sem saldo, Limite atingido, Fora do ar, Vencida. Cada uma diz o que fazer.
7. **Modelos** vêm da lista do provedor quando ele a oferece, com contexto, capacidade e data de desligamento. Sem preço conhecido, o custo aparece como desconhecido, e a pessoa informa a tarifa com data e fonte. Modelo que sai de linha avisa antes e nunca é trocado sozinho.
8. **Alcance** pelo serviço da 144: fábrica, setores, equipes, orquestradores ou agentes. Pode haver várias conexões do mesmo provedor.
9. **Tipo Simulador**, só no ambiente de simulação: o mesmo assistente, com respostas ensaiadas, falha provocada e selo **Simulado**. Fora dela, o tipo não existe.
10. **Um lugar só.** Una `connections`, o cadastro de `gateway61` e os perfis de modelo, com migração dos registros e redirecionamento.

## Pronto quando

- Cada provedor passa contra o servidor de contrato: sucesso, 401, 403, 429 com espera, 5xx, demora e formato inesperado, com a mensagem certa na tela.
- Incluir um provedor compatível novo exige só a ficha e o teste, provado com um provedor inventado.
- Sem teto, sem revisão dos termos ou com credencial recusada, a conexão não pode ser usada por agente.
- Os testes de vazamento da 145 passam com a chave digitada pela tela.
- Os registros antigos de conexão e perfil foram migrados, e as suítes e os roteiros de conexão e de modelo passam.
- O registro tem uma linha por provedor: página lida, data, o que foi confirmado e se houve teste com o serviço real.

## Commit

`feat(ia): [150] cadastrar, conferir e liberar conexões com provedores`
