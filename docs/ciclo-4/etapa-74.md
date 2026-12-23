# 74 · Finanças

Base 5d95d8d16b6a5f18bacd2952f7e7e3c892a19ac3 conferida por fetch na branch forgeia/ciclo-4-56-80. Arquivos alterados além dos índices e deste relatório: admin, Admin, finance74, FinanceKit e teste finance74.

## Operação, evidências e roteiro para a etapa 80

No perfil local, Administração → Kit de Finanças. Lia prepara e avalia, Ana cria o agente. Em Personas e kits, Lia submete, Ana aprova e Davi ativa. Ana atribui o kit à persona e a persona ao agente. Sem integração externa ativa.

Executar sh prepare66 antes da construção e ao restaurar a versão anterior. office66.py inclui o formato FINANCE em Calc. Ferramenta financas74. Otávio usa financial-statements, variance-analysis, reconciliation, cash-flow-snapshot, invoice-chase e pricing. Lia ou Ana informa valores BRL, seleciona tom e calcula. Abrir e baixar XLSX. Cenário didático em America/Sao_Paulo, contribuição inicial e recebível fixos, sem dívidas, sem tributos, sem envio. Apoio à decisão, não substitui contador.

Lucro R$ 4.000, caixa R$ 7.000 e ativo e patrimônio R$ 9.000. Desvio de receita de menos R$ 1.000. Extrato CSV embutido apresentou diferença de custo, despesa ausente e tarifa adicional. Projeções em 30, 60 e 90 dias de R$ 9.500, 10.000 e 10.500. Régua cordial e direta em três datas. Preços dos pacotes R$ 87,50, R$ 500,00 e R$ 1.166,67. Cálculo inteiro com arredondamento decimal, 12 fórmulas preservadas no XML e 12 resultados do Calc iguais aos valores independentes em ambas as execuções. Perfil não autorizado, quantidade fracionária de centavos e outra organização recusados. Teste documents66 aprovado eb738c. Tela em 390 e 1280 px, corrigida concordância no plano unitário e conferida novamente.

## Reprodução na raiz

Com a VM exclusiva ativa, executar sh lab32 build e FORGEIA_ENV=simulation sh lab32 up. Manter FORGEIA_ENV=simulation sh lab32 portal em outro terminal para http://127.0.0.1:4232. Usar dados fictícios.

```sh
. ./engine.sh
cat tests/area_kit.py tests/finance74.py | docker exec -i forgeia33-simulation-api-1 python -B -u - 'Kit de Finanças'
node tests/tela-area.mjs 74 'Finanças' 'Abrir planilha' 'Baixar XLSX'
```

## Reversão

Reverter o commit desta etapa em revisão própria, reconstruir as imagens e repetir a subida do perfil. Não remover volumes nem registros do diário. As verificações são locais, sem produção e sem CI obrigatória detectada.
