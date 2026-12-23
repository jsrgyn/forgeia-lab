# 76 · Jurídico

Base 644b2312368123a37e1d80a18e5af5173734e68e conferida por fetch na branch forgeia/ciclo-4-56-80. Arquivos alterados além dos índices e deste relatório: admin, Admin, legal76, LegalKit e teste legal76.

## Operação, evidências e roteiro para a etapa 80

No perfil local, Administração → Kit de Jurídico. Lia prepara e avalia, Ana cria o agente. Em Personas e kits, Lia submete, Ana aprova e Davi ativa. Ana atribui o kit à persona e a persona ao agente. Sem integração externa ativa.

Na tela Kit Jurídico, Dora utiliza juridico76 com review-contract, triage-nda, legal-risk-assessment, compliance-check, docx e pdf. Lia informa limite e inicia o contrato fictício. Abrir os documentos, inspecionar alterações e critérios. Carla confere LGPD, publicidade e acessibilidade na lista interna v1.0. Ana é a responsável humana designada para esta simulação. As regras são didáticas, sem aconselhamento jurídico ou liberação real.

Revisão 10267664bc10 com riscos nas cláusulas 2, 3 e 4, pontuações 20, 15 e 12. NDA verde, amarelo e vermelho com limite de 24 meses, segundo NDA verde ao configurar 40. Conferidos inserções, exclusões, originais e sugestões em XML do DOCX e geração de PDF por Writer. Aprovação recusada com três e com uma pendência, conferência completa manteve aprovação falsa até ação de Ana. Lia, Carla, Davi e outra organização recusados. Relatório aprovado imutável. Nos testes compartilhados, a área Jurídico corresponde ao título Kit Jurídico. Telas de 390 e 1280 px sem transbordamento, cores por escrito, controles e arquivos legíveis na captura móvel.

## Reprodução na raiz

Com a VM exclusiva ativa, executar sh lab32 build e FORGEIA_ENV=simulation sh lab32 up. Manter FORGEIA_ENV=simulation sh lab32 portal em outro terminal para http://127.0.0.1:4232. Usar dados fictícios.

```sh
. ./engine.sh
cat tests/area_kit.py tests/legal76.py | docker exec -i forgeia33-simulation-api-1 python -B -u - 'Kit de Jurídico'
node tests/tela-area.mjs 76 'Jurídico' 'Abrir documentos' 'Baixar DOCX'
```

## Reversão

Reverter o commit desta etapa em revisão própria, reconstruir as imagens e repetir a subida do perfil. Não remover volumes nem registros do diário. As verificações são locais, sem produção e sem CI obrigatória detectada.
