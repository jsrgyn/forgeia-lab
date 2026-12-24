# Ensaio da agência Aurora

Base local b57e6fb. Em 23/12/2026 o usuário substituiu publicação e CI remota por commits e testes locais nas etapas 79–86. As decisões abaixo se limitam ao laboratório. Nenhuma autoriza produção, envio a pessoas ou assinatura de contrato.

## Como reproduzir

Use um laboratório já provisionado até a [78](etapa-78.md), com as dez áreas ativas e um WAV fictício aprovado. Na raiz, confirme o caminho físico, o perfil e o destino antes de prosseguir. O portal deve responder em loopback. Se necessário rode `FORGEIA_ENV=simulation sh lab32 portal` em outro terminal. Execute em série para evitar conflitos na versão do diário.

```sh
pwd -P
. ./engine.sh
docker info --format '{{.Name}}' # deve ser colima-forgeia-lab
FORGEIA_ENV=simulation sh lab32 health
sh tests/regression79.sh
sh tests/campaign79.sh
FORGEIA_ENV=simulation sh recovery38 backup
# Use o identificador devolvido no campo ref
FORGEIA_ENV=simulation sh recovery38 test "$ref"
FORGEIA_ENV=simulation sh recovery38 restore "$ref"
```

Os testes gravam exemplos no diário da simulação. O relatório de regressão fica no diretório exclusivo impresso pelo script. A campanha usa o módulo Orquestração em Aurora. O executor da 58 simula as propostas. O roteiro de teste chama as operações de cada área antes da revisão daquela tarefa, interrompe após o primeiro efeito de cada plano e verifica a retomada sem duplicação. O segundo plano cita o primeiro. São exemplos de cada kit vinculados pelo pedido, sem publicação nem transferência automática de conteúdo entre os kits.

## Integrações e controles

| Componente | Decisão | Prova e fronteira |
|---|---|---|
| Catálogo, kits e permissões 57 | APTO PARA ENSAIO | Ativação e suspensão, atributos por agente e versão, aprovação separada nos testes dos kits |
| REST e GraphQL 40 | APTO PARA ENSAIO | service40 no host passou para setores, agentes, skills e tarefas. Testado isolamento, expiração e revogação. A primeira chamada dentro da API falhou por usar o loopback errado |
| Webhooks 41 | APTO PARA ENSAIO | webhooks41 em 10 s, assinatura, repetição, rotação, 429 e fila de falhas |
| Cliente MCP 43 | APTO PARA ENSAIO | mcp43 em 6 s pela rede interna |
| Dados 52 | APTO PARA ENSAIO | bi52 em 5 s no perfil simulado |
| Central de APIs 59 | APTO PARA ENSAIO | api59 em 23 s, seis operações, servidor fictício 503 com três tentativas, limites e revogação |
| Central MCP e Builder 60 | APTO PARA ENSAIO | central60 em 35 s, alteração de hash exigiu reaprovação, revogações verificadas |
| Gateway 61 | APTO PARA ENSAIO | gateway61 em 11 s, orçamento insuficiente recusado, provedor desativado substituído, cinco jobs retomados, dez créditos fictícios liquidados, reserva zero |
| Revisão 62 | APTO PARA ENSAIO | text62 em 4 s, regras locais |
| Imagens 63 | APTO PARA ENSAIO | image63 em 4 s, composição local, marca e exportação |
| Vídeo 64 | APTO PARA ENSAIO | video64 em 10 s, MP4 em três proporções, seis segundos cada |
| Documentos 66 | APTO PARA ENSAIO | documents66 em 9 s, arquivos locais com LibreOffice isolado |
| Ferramentas 67 | APTO PARA ENSAIO | tech67 em 30 s, recusa de abuso, limite de 30 análises por minuto e isolamento |
| Pacotes 78 | APTO PARA ENSAIO | [Teste anterior](etapa-78.md) com assinatura e remapeamento em homologação. Não reexecutado nesta rodada |
| Backup 38 | APTO PARA ENSAIO | Inventário atualizado após recusa da tabela memory68. Backup de 24 tabelas em 3,211 s. Restaurações de cópias atual e anterior em 5,139 e 2,96 s, 25 e 24 comparações incluindo políticas, sem despacho. Arquivo truncado e chave indisponível recusados |
| Canva e Nano Banana | PENDENTE | Só contratos locais da [63](etapa-63.md). Sem credenciais autorizadas ou ensaio de serviço real |
| Provedores externos de texto, vídeo, áudio e embeddings | PENDENTE | Adaptadores e respostas sintéticas. Sem comprovação de qualidade de modelo real |
| Google Ads e Meta Marketing | PENDENTE | Contratos montados e desabilitados, sem envio |
| SMTP externo, publicação social, clonagem de voz e produção | BLOQUEADO | Somente caixa local e agendamento simulado. Clonagem e canais externos fora do escopo |

## Inventário e aprovação

O operador seleciona FORGEIA_ENV. profiles32.py deriva FORGEIA_PORT, FORGEIA_ENSAIO, FORGEIA_NETWORK, FORGEIA_TARGET e FORGEIA_SIMULATION. engine.sh fixa DOCKER_CONTEXT e env.sh isola HOME, COLIMA_HOME, DOCKER_CONFIG e TMPDIR. POSTGRES_DB e POSTGRES_PASSWORD_FILE pertencem à pilha. Não copie valores de destino, arquivos de cofre ou chaves para o relatório. FORGEIA_DISABLED_PROJECTS, FORGEIA_VERSION e FORGEIA_FIXTURE_29 não são ajustes necessários para esta rodada. Mantenha DEBUG e callbacks externos desativados.

- [ ] Produto confere escopo, finalidade, consentimento, direitos e identificação de conteúdo sintético.
- [ ] Engenharia confere plano, versões, limites, hashes e revisão independente.
- [ ] QA confere evidências, isolamento, navegação, contraste e leitura das peças. Não houve auditoria com leitor de tela.
- [ ] Operações verifica destino, restauração, fila e orçamento. A janela de produção permanece fora do ensaio.
- [ ] Suporte registra e encaminha incidentes sem aplicar correções.

Consulte as licenças e os limites por etapa na [matriz](matriz-habilidades.md), na [64](etapa-64.md) para FFmpeg, na [66](etapa-66.md) para documentos e na [69](etapa-69.md) para DejaVu. A licença de uma ferramenta não autoriza redistribuir as peças de terceiros. O custo do ensaio é expresso em créditos simulados, sem consumo pago.

Para interromper, cancele o plano ainda aberto com o solicitante ou Operações, suspenda os kits envolvidos e revogue concessões. Conserve o diário e os volumes restaurados parados. A restauração usa volume novo sem rede. Não substitua o banco original. Reverter o inventário da 38 impede backups do esquema atual.

## Decisão por área

| Área | Decisão no laboratório | Evidência da campanha cfa0903547 |
|---|---|---|
| Marketing | APTO PARA ENSAIO | 24,89 s. Detectados 15/15 problemas, 50 páginas sem duplicata, anúncios revisados, sem envio |
| Programação | APTO PARA ENSAIO | 1,65 s. DEV-aeeeb9 passou de teste vermelho a verde, revisão de Engenharia e QA de Carla |
| Design | APTO PARA ENSAIO | 22,52 s. 12 temas, 156 pares de contraste, menor razão de texto 6,09. Tema restaurado |
| Social e Conteúdo | APTO PARA ENSAIO | 29,81 s. SOC-360593, 134 textos revisados, três imagens aprovadas, vídeo de 25 s com cinco legendas, PDF e sequência SEQ25321c na caixa local |
| Vendas | APTO PARA ENSAIO | 8,18 s. Proposta be1c2323e6 em DOCX e PDF, revisão e consentimento testados |
| Dados | APTO PARA ENSAIO | 3,67 s. Duas distribuições, sementes, anomalias e consulta local de leitura |
| Finanças | APTO PARA ENSAIO | 6,51 s. Dois fechamentos com 12 fórmulas, reconciliação em centavos |
| Jurídico | APTO PARA ENSAIO | 8,34 s. de340deb3ddd, três riscos detectados e revisão simulada |
| Operações | APTO PARA ENSAIO | 8,24 s. sim75-1bddeb6f55bc, correção automática negada, retorno verificado e pós-mortem aprovado |
| Direção | APTO PARA ENSAIO | 3,94 s. Plano 6bae9558aa, nove áreas, 531 registros preservados, três cenários |

Orquestração 58 e áudio 65 estão APTOS PARA ENSAIO no escopo local. Os planos 674deb89-a0a5-43a6-ba7d-be18771821c3 e 843a300c-1567-42b7-8a56-a93d67aaeaff chegaram a Entregue com seis efeitos cada e 14 créditos simulados no total, incluindo duas retomadas. Limite de seis áreas por plano, 40 passos e 60 créditos nos parâmetros padrão. O ensaio reutilizou um WAV tonal aprovado de 32.684 bytes, verificou seu hash e leu o cabeçalho e a quantidade de quadros. Não atesta narração humana nem sincronia desse arquivo com o vídeo.

Conferência com `node tests/tela79.mjs cfa0903547`. Para nova campanha use o identificador impresso. Os dois planos mostraram seis tarefas completas e não houve erro de página ou transbordamento em 390 e 1280 px. A captura móvel mostra o título, o vínculo anterior e o consumo legíveis. As personas e as 42 habilidades estão na matriz. O inventário de 56 é histórico. Estes testes verificam os fluxos descritos, sem afirmar cobertura de todos os caminhos.
