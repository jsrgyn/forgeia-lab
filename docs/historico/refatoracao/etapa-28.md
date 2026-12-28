# 28 · QA, releases e suporte como módulos

Prompt SHA-256 bfd933e88a7bafd7e858fc7de45228b518a0d7f13f90efd6ad73702616aad1af

## 2026-12-17T21:18:34-03:00 · EM EXECUÇÃO

Conferir requisitos, código e regressão.

### Pacote Fábrica de Software

- apps/api/{admin,software}.py, apps/web/{Admin,Software}.jsx, compose.ciclo.yaml, lab-ciclo, fixtures/{lab28,software28.py} e tests/{ciclo28.py,tela28.mjs}. O modelo de 11 etapas é simulado via Designer. O núcleo da janela original continua isolado do servidor e do Git do projeto. Relatórios da fixture são montados somente para leitura. Sem mudança no estado do backlog por importar evidências.
- sh fixtures/lab08 testar e sh fixtures/lab28 01bdb63f29a14f13951c9ca5393d0f4a executados. Para repetir ambos em uma pasta nova use sh fixtures/lab28 ensaio. .local/ciclo/test28.log contém recusas de D02 e D03, ciclo, conflito, SHA compartilhado, migração incompatível, troca do pacote e tentativa de correção por Eva. Só D01 entrou na seleção da fixture. Autorização vinculada a 7b65b439d07a09c4d65000685489cff5b3695ded4f105ea703dd5d09292acecc. Retorno local ao digest 6aece4540593e2d2f7bd3ceee6adac45c4c7cd4daadd5c5a742046cd1de299ad. SHA-256 dos dados antes e depois da restauração idênticos. QA emergencial aprovado no ensaio e cinco propostas de reconciliação sem atualizar homologacao. Aprovações fictícias, nenhum efeito empresarial.
- sh lab-ciclo build, python3 -B tests/ciclo28.py e node tests/tela28.mjs passaram. Ana → Administração → Fábrica de Software em 127.0.0.1:4175 mostra backlog atual, D04 aguardando resposta, evidências da janela separada e restauração. Gerar simulação e consultar em Processos. Captura .local/ciclo/tela-28.png. Testes tela27 e ciclo23 passaram. Rollback exercitado pelo próprio ensaio. Não ativar o modelo para preservar os fluxos anteriores.

## 2026-12-17T21:20:10-03:00 · VALIDADA

Pacote de onze etapas, ensaio local de release e retorno conferidos. Seguir para 29.
