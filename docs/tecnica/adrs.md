# Decisões de arquitetura (ADRs)

Decisões das etapas 87 a 118. As anteriores estão em [decisões do laboratório](../decisoes.md) e em [Arquitetura](arquitetura.md#decisões). Para registrar as do seu projeto, use **Engenharia e tecnologias → Propor decisão**.

| Nº | Decisão | Motivo | Consequência | Como voltar |
|---|---|---|---|---|
| 1 | Guardar tudo como eventos em `admin_log` | Auditoria e volta sem apagar | O diário só cresce; a leitura monta o estado atual | Projetar para tabelas próprias |
| 2 | Uma gravação por vez em cada organização | Ordem única e conflito visível | Duas pessoas juntas podem receber 409 | Dividir a trava por módulo |
| 3 | Texto que precisa ser apagado fica em `conteudo107`, fora do diário | Atender pedido de eliminação | O diário guarda só o hash | Tabela pode permanecer |
| 4 | API sem acesso ao motor de contêineres | Uma falha no portal não vira controle do servidor | O operador roda comandos | Não recomendado |
| 5 | Uma porta única de saída (`sec97.egress`) | Nenhum conector decide sozinho | Todo adaptador novo precisa passar por ela | — |
| 6 | Fornecedor conferido a cada chamada | Revogação vale na hora | Uma leitura a mais por chamada | — |
| 7 | Motor local extrativo para provar os controles | Resultado repetível, sem custo e sem baixar pesos | Não mede a qualidade de um modelo real | Trocar o motor em `motor103.py` |
| 8 | Aprovação presa ao hash de prompt, modelo, busca e suíte | Mudança pequena também muda o resultado | Mais avaliações | — |
| 9 | PostgreSQL também para o grafo | Volume pequeno, uma base a menos para manter | Mapa com 300 nós, 500 por arquivo | Exportar para banco de grafos |
| 10 | Pipeline em YAML próprio, lido em contêiner isolado | Conferir regras que o arquivo não pode pular | Não é o formato do GitHub ou GitLab | Conector por contrato |
| 11 | Tela descrita pelo servidor | Uma tela nova sem código no navegador | Aparência uniforme; casos especiais viram componente | — |
| 12 | Parada e retomada por pessoas diferentes | Evitar religar por pressa | Precisa de duas pessoas de plantão | — |
| 13 | Integração na `main` por avanço direto | Pedido do responsável; `master` não existe | Os commits por etapa ficam preservados | Reverter commits, sem reescrever histórico |
