# 37 · Comparação e promoção de configuração

Base 6a8fb67f29e96d06e2b88d27aa5012235bf2813a confirmada. promotion.py e offline37.py reutilizam o esquema de portable.py. Integração em main.py, Admin.jsx, Portable.jsx, server.js, profiles32.py e transfer37. Apenas /api/promotion/{project} recebe até três milhões de caracteres no proxy. Formato 1, ZIP até 2 MB, 512 entradas, expansão total de 6 MB, 512 KB por entrada e razão 100. Nomes fixados e sem extração. Recusa links, duplicatas, executáveis e versões desconhecidas. Validação do subconjunto JSON Schema usado pelo contrato local fixo. Assinatura verificada com chave pública do ambiente emissor montada externamente. Confiar somente em chaves locais previamente conferidas.

## Portal

1. Rodar build da 33 e up dos perfis. Na primeira instalação repetir up após as três chaves públicas existirem. Em simulação entrar como Ana. Em Administração → Portabilidade abrir Importar e comparar ZIP. Selecionar o ZIP da 36 e pedir prévia. Conferir origem, projeto receptor, revisão e hash.
2. Abrir os itens para criar, ignorar, atualizar, duplicar com novo nome ou remapear para objeto do mesmo tipo. Informar aliases locais para itens sensíveis, por exemplo equipeQA. A primeira passagem resolve identificadores e a segunda substitui referências incluindo ciclos. Repetir a prévia após qualquer ajuste. Aprovar e registrar versão somente após revisão humana. Um conflito exige nova prévia.
3. A configuração importada é um registro inativo por organização no admin_log, separado da configuração operacional. Nenhuma concessão de acesso, ativação de agenda ou conector ocorre. O sistema não executa objetos importados. As referências locais precisam de validação antes de uso. O pacote v1 guarda objetos JSON e deriva Markdown e índice na reexportação. Nenhum arquivo de negócio é escrito à parte.
4. Conferir Histórico de importações. Restaurar uma versão acrescenta novo registro, inclusive para a base vazia. Reexportar versão higienizada remove vínculos locais. A confirmação abrange pacote, plano, destino e revisão sob bloqueio da organização. Repetição imediata não duplica. Para voltar o software, usar as imagens da 36 e manter os registros.

## Ensaio desconectado

Sem login oficial, sh transfer37 processa somente arquivos de configuração entre staging e production locais. Exige uma chave pública de aprovador independente em .local/share/33/<perfil>/approver.pub que este trabalho não cadastrou. Usar FORGEIA_ENV do receptor. A entrada JSON via stdin contém op preview, project Aurora ou Boreal, zip em base64, choices e bindings por ID. Revisar plan e missing. O aprovador deve assinar os bytes UTF-8 de plan com chaves ordenadas, sem espaços adicionais, SHA-256 e ECDSA. Enviar novamente com op apply e approval em base64. Para retornar usar op export e project. Revisões em transfer/<projeto>, bloqueio de arquivo e troca atômica. Só há preparação offline. Não há implantação. O teste usa chaves sintéticas separadas e tmpfs.

## Evidências

A prévia inicial falhou em regra enum sem type. Corrigido o validador e repetida a leitura do pacote original. Executar após abrir as pontes

```sh
sh tests/offline37.sh
(
 . ./engine.sh
 docker exec -i forgeia33-staging-api-1 python - <tests/negative37.py
 python3 -B tests/promotion37.py .local/ciclo/fabrica-1797646725477.zip
 node tests/tela37.mjs .local/ciclo/fabrica-1797646725477.zip
 node tests/tela36.mjs
 node tests/tela32.mjs
 node tests/tela34.mjs
)
```

O teste emite e consome convite fictício de homologação se não existir convite vigente, acrescenta versões de ensaio e compara 58 objetos por dois portais reais locais. Dois percursos completos passaram, incluindo pacote inválido, prévia sem escrita, reimportação e restauração. Em transação de teste, conflito, caminhos externos, link e dependência ausente recusados, ciclo válido e falha intermediária com rollback confirmados. Destino trocado recusado nos dois sentidos em contêineres sem rede. Aprovações sintéticas. Prévia e histórico em Chromium 390, sete dimensões, três perfis e dois ZIPs da regressão verificados com tests/portable36.py. Sem acesso a ambiente empresarial.
