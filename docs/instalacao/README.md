# Instalação e execução

A plataforma roda em três ambientes separados, na mesma máquina. Cada um tem banco, chaves, rede e endereço próprios. Um não enxerga os dados do outro.

## Por onde começar

1. [Preparação](preparacao.md): uma vez por máquina.
2. O ambiente que você quer usar:

| Quero | Ambiente | Guia |
|---|---|---|
| Conhecer a plataforma com exemplos prontos | Simulação | [Simulação](../../SUBIR-SIMULADO.md) |
| Montar a minha fábrica e testar com a equipe | Homologação | [Homologação](../../SUBIR-HOMOLOGACAO.md) |
| Ensaiar a subida para uso real | Produção | [Produção](../../SUBIR-PRODUCAO.md) |

## Os três ambientes

| | Simulação | Homologação | Produção |
|---|---|---|---|
| Endereço | http://127.0.0.1:4232 | https://127.0.0.1:4233 | https://127.0.0.1:4234 |
| Valor de `FORGEIA_ENV` | `simulation` | `staging` | `production` |
| Dados ao nascer | Duas fábricas de exemplo, com pessoas, agentes e demandas | Nenhum | Nenhum |
| Entrada | Escolha de uma pessoa de exemplo, sem senha | Login ou e-mail, com senha | Login ou e-mail, com senha |
| Convite | Não existe | Um por instância, cria o dono | Um por instância, cria o dono |
| Certificado | Não usa | Local, vale 7 dias | Local, vale 7 dias |
| Módulos | Todos, com serviços de fora simulados | Os essenciais. O que só tem simulador aparece como indisponível | Os essenciais, sem e-mail, webhooks e troca entre instâncias |
| Atualizar mantém os cadastros | Sim | Sim | Sim |
| Aceita `--zerar` | Não | Sim, com confirmação digitada | Não |
| Uso | Aprender e testar | Testar com dados inventados | Só ensaio. [O que impede o uso real](../../SUBIR-PRODUCAO.md#o-que-impede-o-uso-real) |

Todos os endereços são locais: só o próprio computador os abre.

## O que funciona em cada ambiente

| Módulos | Simulação | Homologação | Produção |
|---|---|---|---|
| Cadastros, usuários, agentes, ferramentas, habilidades, conhecimento, memória, orquestradores, atividades, demandas, arquivos, monitor, qualidade, segurança, publicações, custos, relatórios e governança | Sim | Sim | Sim |
| APIs e Google Workspace | Com servidor de teste local | Só referências do cofre, sem criar conexão | Só referências do cofre, sem criar conexão |
| Documentos locais e ferramentas técnicas | Sim | Com o serviço opcional no ar | Com o serviço opcional no ar |
| E-mail e webhooks | Entrega interceptada | Entrega interceptada | Não |
| Troca assinada entre instâncias | Envia | Recebe | Não |
| Texto, imagem, áudio, vídeo e gateway de IA | Gerador simulado | Não | Não |
| Kits de área, bancos de dados de exemplo, análise de base, agente de código, central MCP, conectores, serviços e Git | Com exemplos | Não | Não |

Um módulo fechado aparece no menu como indisponível. Ao abrir, ele mostra o motivo e o que falta.

## Quem responde como agente

| Motor | Onde | O que faz |
|---|---|---|
| Simulação | Só na simulação | Respostas de exemplo |
| Motor local por regras | Homologação e produção | Atende agentes com tipo de execução Analista ou Conhecimento. Copia as regras aprovadas e cita as fontes. Não é um modelo de IA |
| Modelo conectado | Onde for autorizado e ligado | Nenhum vem ligado |

Nos outros tipos, o trabalho fica aguardando, com o motivo na tela. Ele não gasta tentativa e não inventa resposta.

## Assuntos comuns aos três

- [Manter ou zerar a homologação](manter-ou-zerar.md)
- [Operação: parar, atualizar, copiar, restaurar e diagnosticar](operacao.md)
- [Instância descartável para testes](operacao.md#instância-descartável)
