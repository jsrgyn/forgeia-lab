# 150 · Catálogo de provedores e conexões

- Estado: VALIDADA em 29/12/2026 (UTC−3).
- Base: commit `d99f0df`, da [etapa 149](etapa-149.md), branch `forgeia/ciclo-8-143-171`.
- Migração 0030, só com acréscimo de registros. Nenhuma tabela nova.
- **Nenhum provedor foi testado com o serviço real.** Toda prova usou o servidor de contrato, dentro de instância descartável, sem chave verdadeira e sem gasto.

## O que mudou

| Área | Mudança | Onde |
|---|---|---|
| Ficha do provedor | Um arquivo de dados por provedor. Declara só o que foge do padrão | [provedores/](../../apps/api/provedores/), [fichas.py](../../apps/api/fichas.py) |
| Conexão | Cadastro único: chave, teto, alcance, situação e modelos liberados | [connections.py](../../apps/api/connections.py) |
| Conferência | Primeiro a chave, pela lista de modelos. Depois a resposta, com custo confirmado na tela | [connections.py](../../apps/api/connections.py), [chamada.py](../../apps/api/chamada.py) |
| Teto | Limite de custos por conexão, com aviso em 50%, 80% e 100% | [fin112.py](../../apps/api/fin112.py) |
| Termos | O fornecedor nasce em revisão junto com a conexão. Com uma só pessoa ativa, a exceção é explicada e registrada | [sec97.py](../../apps/api/sec97.py) |
| Tela | Passos que faltam, regras do provedor, modelos com preço e origem | [Connections.jsx](../../apps/web/Connections.jsx) |
| Um lugar só | A aba **Perfis de modelo** e o cadastro de provedor do Gateway saíram. O endereço antigo leva para Conexões | [telas.json](../../apps/web/telas.json), [gateway61.py](../../apps/api/gateway61.py) |
| Simulador | Tipo que só existe na simulação, com falha provocada | [ensaio.py](../../apps/api/ensaio.py) |
| Servidor de contrato | Formatos dos provedores escritos à parte das fichas | [contrato150.py](../../tests/contrato150.py), [rede150.py](../../tests/rede150.py) |

Codex com ChatGPT e Claude Code aparecem só como explicação. O Antigravity saiu, por falta de integração documentada.

## Provedores

Páginas lidas em 29/12/2026. A lista completa de cada um está na ficha e na tela.

| Provedor | Páginas lidas | Confirmado | Não confirmado | Serviço real |
|---|---|---|---|---|
| OpenAI | `developers.openai.com/api` (6) | Responses, erros, desligamentos, uso de dados | modelos que recusam temperatura; custo de listar modelos; parada por texto | não testado |
| Anthropic | `platform.claude.com/docs` (6) | mensagens, modelos, erros, cache | custo de listar modelos; página dos termos comerciais | não testado |
| Gemini Developer | `aistudio.google.com/docs` (7) | Interactions, ferramentas, erros, termos | duas ferramentas juntas sem guardar a conversa; bloqueio de segurança; custo de listar; campo da lista de modelos | não testado |
| DeepSeek | `api-docs.deepseek.com` (3) e política de privacidade | conversa, modelos, erros | ferramentas juntas; chave para listar; treino; esforço de raciocínio | não testado |
| Mistral | `docs.mistral.ai` (3) | erros, retenção | treino | não testado |
| Groq | `console.groq.com/docs` (6) | conversa, erros, limites, contrato | código de saldo; chave para listar; consumo de cache | não testado |
| xAI | `docs.grok.com` (4) | modelos, conversa, resposta com esquema | código de saldo; espera no limite; termos; parada por texto | não testado |
| OpenRouter | `openrouter.ai/docs` (5) | conversa, erros, limites, escolha sem coleta de dados | ferramentas juntas, que dependem do modelo | não testado |
| Cohere | `docs.cohere.com` (2) e termos | conversa compatível | treino; código de saldo; lista de modelos neste endereço, por isso o nome é escrito à mão | não testado |
| ElevenLabs | `elevenlabs.io/docs` (2) | modelos, erros | treino; termos; espera no limite. Não conversa por texto | não testado |
| Compatível com OpenAI | nenhuma, o endereço é da pessoa | padrão da casa | tudo: leia a documentação do servidor antes de aprovar | não testado |

## Pronto quando

| Critério | Resultado |
|---|---|
| Cada provedor contra o servidor de contrato | OK. Os 11 passam em sucesso, 401, 403, saldo, 429 com espera, 5xx, demora e formato inesperado. `provedores150` |
| Mensagem certa na tela | OK para chave recusada, saldo, limite e fora do ar, na OpenAI. `tela150`. Os outros provedores usam a mesma tabela de mensagens, conferida no serviço |
| Provedor novo só com ficha e teste | OK. O provedor inventado Pomar, com caminhos e campos próprios, passa nos mesmos casos sem código |
| Sem teto, sem termos ou com chave recusada, agente não usa | OK. Também fora do alcance, vencida, revogada ou não verificada |
| Vazamento com a chave digitada na tela | OK. `tela150` procura em banco, registros, respostas e navegador. `cofre145` inteiro passa |
| Registros antigos migrados | OK. `migra150` grava registros no formato antigo, migra e confere. Na simulação, os 5 provedores do Gateway viraram conexões |
| Suítes e roteiros | OK. 67 suítes de serviço e 67 roteiros de tela da simulação. Quatro serviços (`aval105`, `fluxoC117`, `library83`, `support51`) falharam rodando ao lado de outros e passaram um por vez. `telas129` foi ajustado à tela que saiu. Em instância: `cofre145`, `escopos144`, `essencial122` e `tela145` |
| Cópia e restauração | OK. 52 tabelas e 53 comparações iguais |

## Defeitos achados pelos testes

- A ficha da Anthropic não dizia o cabeçalho da chave. O servidor de contrato recusou.
- A primeira versão da migração não via linha nenhuma, por causa da regra de leitura do banco, e terminava sem erro. Agora ela suspende a regra durante a cópia e falha se sobrar provedor sem conexão. Na simulação, a marca do esquema voltou de 0030 para 0029 para aplicar a versão corrigida. A primeira não tinha gravado nada.
- O preço do modelo ficava escondido em **Mais opções**, e sem ele nenhum agente usa o modelo.
- A tela dizia **Pronta para agentes** sem modelo liberado.
- O aviso de 100% do teto era desfeito junto com a recusa. Agora fica gravado.
- A API ainda aceitava cadastrar modelo fora de Conexões, sem tarifa. Agora recusa e diz onde fazer.

## Testes ajustados

- `cofre145`, `cofre145_api`, `cofre145_sim`, `tela145`, `tela61`, `escopos144` e `gravar131` usam o cadastro novo.
- `telas129` e `inventario143` registram o que saiu de propósito: a aba de perfis e as operações `rotate` e `test`.
- `ambiente122` falha por não conhecer os módulos Arquivos, Atividades, Monitor de agentes e Profissões, de etapas anteriores. Não tem relação com esta etapa e não foi alterado.

## Como repetir

```sh
. ./engine.sh
sh instancia criar staging f150
python3 -B tests/tela150.py f150        # exige instância vazia
python3 -B tests/provedores150.py f150
python3 -B tests/migra150.py f150
python3 -B tests/cofre145.py f150       # um por vez: a rede de contrato usa uma faixa fixa
sh instancia remover f150
```

## Limites

- Guardar a chave e liberar o modelo ainda não faz agente nenhum chamar o provedor. Isso é da etapa 154.
- Endereços, campos e códigos vêm da documentação. Só o teste com o serviço real confirma.
- A lista de modelos lê a primeira página do provedor.
- A conferência de resposta espera até 25 segundos, em uma tentativa.
- ElevenLabs só confere a chave. O áudio é da etapa 155.

## Reversão

`git revert` do commit e nova construção. A migração não volta: use a imagem anterior com a cópia feita antes dela.
