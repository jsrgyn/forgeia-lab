# 72 · Vendas

Base a857ab26d66ad7b1b92769c2aea5a9cfde4cd6dd conferida por fetch na branch forgeia/ciclo-4-56-80. Arquivos alterados além dos índices e deste relatório: area_kit, sales72, admin, office66, AreaKit, SalesKit, Admin e testes de área e vendas.

## Operação, evidências e roteiro para a etapa 80

Antes da construção, executar sh prepare66 para habilitar REPORT_DOCX e REPORT_PDF no Writer. Na Administração, Kit de Vendas, Lia prepara os rascunhos e avalia prospecção e previsão. Ana cria o agente de Caio. Em Personas e kits, Lia submete, Ana aprova, Davi ativa e Ana atribui kit à persona e persona ao agente. Ferramentas crm72 e proposta72. O contrato CRM via central 59 é rascunho desativado, sem credenciais nem validação externa.

Lia registra porte, segmento e valor fictícios, com consentimento explícito. Conferir perfil ideal e roteiro, informar necessidade, decisão, orçamento e prazo. Gerar proposta. Carla revisa, Ana aprova, Davi escolhe objeção e agenda retorno simulado. Baixar DOCX e PDF. Revogar consentimento cancela retorno. O painel calcula soma ponderada em centavos e conversão sobre todas as oportunidades. Sem previsão estatística nem envio externo.

A primeira consulta Boreal retornou erro de kit. Após corrigir a ordem de consulta, retornou 404. Oportunidade 7411446338 de R$ 1.200 aprovada, proposta com preço no XML e conteúdo conferido pelo Writer e pypdf, retorno em três dias. Quatro oportunidades, três leads e uma aprovada, total R$ 4.800 e previsão R$ 1.380, aumento de R$ 180 conferido. Recusadas abordagem sem consentimento e autoaprovação. Tela sem estouro a 390 e 1280 px, inspeção móvel com termos, downloads e retorno legíveis. Regressão 66 aprovada 3bf6f8. Para reverter também reconstruir a imagem anterior com sh prepare66.

## Reprodução na raiz

Com a VM exclusiva ativa, executar sh lab32 build e FORGEIA_ENV=simulation sh lab32 up. Manter FORGEIA_ENV=simulation sh lab32 portal em outro terminal para http://127.0.0.1:4232. Usar dados fictícios.

```sh
. ./engine.sh
cat tests/area_kit.py tests/sales72.py | docker exec -i forgeia33-simulation-api-1 python -B -u - 'Kit de Vendas'
node tests/tela-area.mjs 72 Vendas 'Abrir proposta' 'Baixar PDF'
docker exec -i forgeia33-simulation-api-1 python -B - <tests/documents66.py
```

## Reversão

Reverter o commit desta etapa em revisão própria, reconstruir as imagens e repetir a subida do perfil. Não remover volumes nem registros do diário. As verificações são locais, sem produção e sem CI obrigatória detectada.
