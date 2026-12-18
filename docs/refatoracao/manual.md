# Administração e operação do ForgeIA local

## Retomada após desligamento

Use o terminal na raiz /Volumes/MyDisc/Projetos/forgeia-lab. Exige os recursos locais já preparados, imagens em cache, Chromium e Playwright do laboratório. Confira a raiz com pwd -P. Execute sh lab-ciclo status. Se a VM exclusiva estiver parada, confira o procedimento da [etapa 23](etapa-23.md) antes de usar sh start-vm. Pare diante de destino diferente ou porta ocupada por outro projeto. Não mude o contexto global do Docker.

Para retomar a pilha existente sem executar migrações, use o bloco abaixo. Reserve sh lab-ciclo build para reconstrução após revisar alterações e guardar uma cópia. Esse comando também aplica migrações.

```sh
(
  set -eu
  . ./engine.sh
  docker compose -p forgeia-ciclo-src --env-file /dev/null -f compose.yaml -f compose.ciclo.yaml start --wait db api worker web
)
sh lab-ciclo status
curl --noproxy '*' -fsS http://127.0.0.1:4175/api/health
```

Abra [o portal](http://127.0.0.1:4175/). Os perfis são fictícios e selecionáveis. Mantenha acesso restrito ao laboratório. Para encerrar sem remover dados, use sh lab-ciclo stop.

## Administração

1. Escolha Ana para Aurora ou Bia para Boreal em Perfil local. Abra Administração → Nova unidade. Confira Fábrica de Software com 11 etapas e Agência de Marketing com cinco, respectivamente. Na origem, ambas já foram criadas. Evite importar novamente.
2. Em uma base nova, use Exportar modelo v1 e Arquivo JSON. Apenas os dois modelos predefinidos são aceitos. Confira a prévia, papéis e responsáveis do destino. Havendo erro de versão, descarte a prévia e confira novamente. Importar unidade exige confirmação e cria referências locais, estrutura e simulação. Consulte Auditoria e Estrutura. Cada setor criado recebe dois líderes e dois orquestradores.
3. Em Processos, revise o grafo antes de publicar e ativar a configuração local. Lia em Aurora ou Eva em Boreal inicia a execução pelo modelo ativo. Consulte a fila do processo e siga o responsável indicado em cada nó. Confira versão e evidências antes de cada decisão. Em Boreal siga Briefing → Conteúdo → Design → Revisão → Aprovação final. Bia decide ao final. A autora não tem essa permissão. Publicar a configuração não distribui conteúdo.
4. Para reverter uma unidade sem instâncias abertas, confira os vínculos, atribuições e descendentes. Use Reverter e confirme o arquivamento. Se houver impedimento, revise a estrutura e conclua o trabalho aberto antes de tentar novamente. O histórico permanece. Para desativar os extras de Boreal use FORGEIA_DISABLED_PROJECTS=Boreal sh lab-ciclo build e para reativar use FORGEIA_DISABLED_PROJECTS='' sh lab-ciclo build. O teste isolado da chave usa o processo de API descrito na [etapa 30](etapa-30.md).

## Operação e incidentes

- Em Operação → Fábrica ao vivo, alterne para Modo lista, abra a ficha e confira o histórico. Ao desconectar, trate a projeção como desatualizada. Reconecte e confira a fila antes de agir. Se faltar uma opção, confira organização, perfil e chave de ativação.
- Em Administração → Execução durável confira tentativas e efeito registrado antes de reprocessar. Diante de conflito de versão, releia a demanda. Não repita aprovação antiga. Falha de QA exige correção e nova revisão. Em Fábrica de Software diferencie backlog atual de evidências da janela isolada. Para ensaiar retorno e suporte use sh fixtures/lab28 ensaio. Suporte propõe, o responsável autoriza separadamente correção e implantação.
- Reserve janela sem outras operações para sh lab-ciclo restore. Ele registra contagens e hashes, para a origem, cria volume novo, compara cópia física, abre a cópia, compara arquivos .before e .after em .local/ciclo e reinicia a origem. Em falha, preserve ambos os volumes e compare os registros antes de retomar. Nunca substitua a origem automaticamente. Esta prova cobre PostgreSQL. Não recupera sozinha chaves locais, arquivos de fixtures ou a máquina inteira.
- Para repetir os ensaios execute em sequência sh tests/unidades30.sh, sh tests/office29.sh e sh tests/regressao30.sh. Os dois primeiros ocupam temporariamente a porta do portal em pilhas novas. O terceiro cria eventos sintéticos na pilha de origem e espera as unidades já cadastradas. Guarde espaço para volumes adicionais. Consulte [o relatório](relatorio-final.md) antes de interpretar os tempos.
