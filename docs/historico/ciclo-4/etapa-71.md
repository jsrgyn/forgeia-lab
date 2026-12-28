# 71 · Social & Conteúdo

Base 295af4366e3a19d29dc48148b34c8cea7693d883. Roteiro c172833c2719aa1ce000245556745b455841546074f43cd40bbf10a241403bdb. Foram preservados os rascunhos e incorporadas as mudanças em social71, kit71, transporte 44, Writer 66, skills68, administração e painel SocialKit.

## Configuração e uso

No perfil de simulação, abrir Administração → Kit de Social & Conteúdo. Lia prepara os rascunhos e avalia as habilidades. Em Personas e kits, submeter, revisar e ativar em perfis separados conforme a etapa 57. Criar agentes Bia e Tereza e verificar as personas efetivas. O kit principal usa social, copywriting, content-strategy, video, lead-magnets e emails. A revisão usa outro kit. Os contratos das redes ficam em rascunho.

1. Lia cria a pauta, gera e confere o rascunho e as sugestões da 62. Verificar o guia de marca, o aviso de IA e as recusas de linguagem manipulativa.
2. No Estúdio da 63, criar imagens próprias e obter aprovação de Operações. Selecionar as peças no painel e produzir. Conferir calendário, cartões, roteiro, vídeo, e-book e sequência em Ver arquivos.
3. Carla revisa com Tereza, Ana aprova e Davi agenda em simulação. Inscrever os contatos elegíveis e avançar a fila até o dia 2. Simular o descadastro no segundo e-mail e avançar ao dia 20.

## Reprodução

Na raiz do laboratório com as dependências das etapas anteriores e o portal local da simulação disponível em 127.0.0.1 na porta 4232, executar em ordem. Substituir o identificador pelo SOC impresso pelo teste de servidor.

```sh
. ./engine.sh
sh prepare66
sh lab32 build
FORGEIA_ENV=simulation sh lab32 up
docker exec -i forgeia33-simulation-api-1 python -B -u - < tests/social71.py
node tests/arquivos71.mjs SOC-6f10d5
node tests/tela71.mjs
cat apps/api/mail_transport44.py tests/transport44.py | docker exec -i forgeia33-simulation-api-1 python -B -
docker exec -i forgeia33-simulation-api-1 python -B - < tests/documents66.py
```

## Evidências de 23/12

A primeira validação do PDF falhou porque o extrator leu o rodapé antes do título. A correção desconsidera o rótulo nessa comparação, mantendo a conferência do aviso. A repetição usa sufixo único no contato sintético de descadastro para preservar supressões anteriores.

Execução e997d1, SOC-6f10d5, SEQb18418. Revisão de 134 textos, sete sugestões e zero pendências após a segunda rodada. Calendário de 30 datas, cinco PNG de 1080 × 1080 com três imagens aprovadas, MP4 H.264/AAC de 25 segundos com cinco legendas, PDF de cinco páginas com 3018 caracteres extraídos. Revisão 9/9. Doze mensagens na caixa local, três canceladas, nova inscrição bloqueada para o contato descadastrado. Token adulterado, acesso entre organizações e kit suspenso recusados.

As duas verificações de tela passaram em 390 e 1280 px. A inspeção visual revelou texto fragmentado na tabela e miniaturas estreitas em 390 px. Após o ajuste, a linha do dia 30 exibe cada campo com título e valor legíveis e os cartões têm pelo menos 240 px. Regressões do transporte 44 e documentos 66 (97a73b) aprovadas.

## Limites e reversão

Renderização, geração de arquivos e SMTP com TLS em loopback são locais. Calendário e fila usam relógio simulado. Instagram, LinkedIn, X e YouTube tiveram somente contratos locais verificados, sem publicação. Limites registrados em kit71/limites_redes.json não foram reconferidos online. Não há aprovação para envio externo. Para interromper, suspender os kits, preservar registros e descadastros e restaurar a versão anterior das imagens no laboratório. Durante a auditoria duas execuções de Compose disputaram mcp60. A execução concluída deixou oito serviços saudáveis, sem remoção de volumes.
