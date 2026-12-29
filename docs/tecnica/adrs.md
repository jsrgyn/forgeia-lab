# Decisões de arquitetura

Cada decisão traz o contexto, o motivo, a consequência e o caminho de volta. As decisões do laboratório, com responsáveis e aprovações, estão em [decisoes.md](../decisoes.md). Para registrar as do seu projeto, use **Engenharia → Código e tecnologias → Projetos e decisões**.

## Decisões vigentes

### 1. Guardar o que acontece como eventos em `admin_log`

- Contexto: é preciso saber quem fez o quê e poder voltar.
- Motivo: auditoria e retorno sem apagar.
- Consequência: o diário só cresce, e a leitura monta o estado atual.
- Como voltar: projetar os eventos para tabelas próprias.

### 2. Uma gravação por vez em cada organização

- Contexto: duas pessoas podem mudar o mesmo item.
- Motivo: ordem única e conflito visível.
- Consequência: duas pessoas ao mesmo tempo podem receber 409.
- Como voltar: dividir a trava por módulo.

### 3. Texto que precisa ser apagado fica em `conteudo107`, fora do diário

- Contexto: o diário não apaga.
- Motivo: atender a pedido de eliminação.
- Consequência: o diário guarda só o hash do texto.
- Como voltar: a tabela pode permanecer sem uso.

### 4. API sem acesso ao motor de contêineres

- Contexto: ambientes temporários e infraestrutura dependem do motor.
- Motivo: uma falha no portal não vira controle do servidor.
- Consequência: uma pessoa roda os comandos no terminal.
- Como voltar: não recomendado.

### 5. Uma porta de saída comum, `sec97.egress`

- Contexto: vários conectores enviam dados para fora.
- Motivo: nenhum conector decide sozinho.
- Consequência: todo adaptador precisa passar por ela ou ter conferência equivalente. A Central de APIs e os webhooks usam a própria lista de destinos.
- Como voltar: não há motivo previsto.

### 6. Fornecedor conferido a cada chamada

- Contexto: um fornecedor pode ser revogado a qualquer momento.
- Motivo: a revogação vale na hora.
- Consequência: uma leitura a mais por chamada.
- Como voltar: guardar a resposta por prazo curto, aceitando a demora da revogação.

### 7. Motor local extrativo para provar os controles

- Contexto: os controles precisam de um motor de resposta para serem testados.
- Motivo: resultado repetível, sem custo e sem baixar pesos.
- Consequência: não mede a qualidade de um modelo real.
- Como voltar: trocar o motor em `motor103.py`.

### 8. Aprovação presa ao hash de prompt, modelo, busca e suíte

- Contexto: uma mudança pequena também muda o resultado.
- Motivo: a aprovação vale só para o que foi avaliado.
- Consequência: mais avaliações.
- Como voltar: aprovar por versão do prompt, aceitando o risco.

### 9. PostgreSQL também para o grafo

- Contexto: o mapa de conhecimento tem nós e ligações.
- Motivo: volume pequeno e uma base a menos para manter.
- Consequência: o mapa mostra até 300 nós. Cada arquivo importado traz até 500.
- Como voltar: exportar para um banco de grafos.

### 10. Pipeline em YAML próprio, lido em contêiner isolado

- Contexto: há regras que o arquivo não pode pular.
- Motivo: conferir essas regras antes de executar.
- Consequência: o formato não é o do GitHub nem o do GitLab.
- Como voltar: um conector por contrato.

### 11. Tela descrita pelo servidor

- Contexto: há muitos módulos de apoio.
- Motivo: abrir uma tela sem escrever código no navegador.
- Consequência: aparência uniforme. Caso especial vira componente.
- Como voltar: escrever a tela no navegador, usando as mesmas operações.

### 12. Parada e retomada por pessoas diferentes

- Contexto: a parada de emergência suspende o trabalho dos agentes.
- Motivo: evitar religar por pressa.
- Consequência: são necessárias duas pessoas.
- Como voltar: não recomendado.

### 14. Identidade local com chave imutável

- Contexto: homologação e produção precisam de entrada própria, e o histórico grava a chave da pessoa em eventos que não mudam.
- Motivo: a senha fica guardada só como resumo e a sessão fica no banco. Esperar um provedor externo deixaria todos de fora.
- Consequência: a instância responde pela guarda das senhas. Segundo fator e login corporativo não existem.
- Como voltar: ligar um provedor OIDC ao mesmo cadastro, pela chave da pessoa.

### 15. Fábrica criada pela interface, com chave gerada e nome livre

- Contexto: rotas, políticas de linha e eventos usam a chave.
- Motivo: o nome precisa poder mudar. Usar o nome como chave quebraria rotas e eventos a cada troca.
- Consequência: toda tela troca a chave pelo nome ao exibir.
- Como voltar: a chave permanece. Basta não oferecer a criação na tela.

### 16. Endereços do portal no navegador

- Contexto: a pessoa quer voltar, atualizar e compartilhar um endereço.
- Motivo: o servidor devolve a mesma página para os caminhos conhecidos. Uma biblioteca de rotas exigiria mais um pacote para pouco ganho.
- Consequência: o proxy mantém uma lista de caminhos aceitos.
- Como voltar: abrir sempre `/` e manter o menu em memória.

### 17. Um padrão único de cadastro

- Contexto: a pessoa precisa reconhecer qualquer cadastro.
- Motivo: lista paginada, detalhe, formulário por campos e situação ativa ou inativa. Um gerador externo de telas não conhece políticas de linha, versão nem separação entre autoria e aprovação.
- Consequência: tela especial é exceção declarada.
- Como voltar: usar a tela descrita pelo servidor, que continua disponível para os módulos de apoio.

### 18. Conteúdo dos arquivos produzidos em `file_blobs`, no PostgreSQL

- Contexto: os agentes produzem arquivos que precisam de permissão, cópia e restauração.
- Motivo: a cópia, a restauração e o alcance por linha já cobrem a base. Uma pasta no disco ficaria fora das políticas e exigiria outra cópia. Um serviço de objetos seria mais um componente para operar.
- Consequência: o conteúdo é gravado uma vez por hash e organização. O banco cresce, com limite de 10 MB por arquivo e 300 MB por fábrica.
- Como voltar: mover o conteúdo pelo hash. O registro em `files` não muda.

### 19. Um registro de fatos por agente, `agent_facts`

- Contexto: o monitor, os alertas e a fábrica ao vivo precisam contar a mesma história.
- Motivo: a situação sempre aponta para o fato que a originou. Montar a história a cada leitura, a partir de `jobs`, `admin_log` e `demand_events`, é lento e não mostra as fases.
- Consequência: a tabela cresce a cada execução. A consulta alcança 90 dias.
- Como voltar: parar os gatilhos de gravação. `jobs` e o diário continuam completos.

### 20. A cena da fábrica recebe um quadro e, depois, só os fatos seguintes

- Contexto: o navegador precisa voltar de uma queda sem pular nem repetir.
- Motivo: o cursor segue a ordem de gravação, que nenhum fato fura. SVG e CSS bastam e mantêm cada mesa como botão acessível. Biblioteca de animação e canvas foram descartados.
- Consequência: a regra que transforma fato em situação existe no servidor e no navegador, e um teste compara as duas. Acima de 5.000 fatos de distância, o quadro é refeito.
- Como voltar: ler o quadro inteiro a cada intervalo.

### 21. Uma conta só para a configuração, e o setor aplicado pelo banco

- Contexto: cada módulo resolvia o alcance do seu jeito, e nada separava os setores de uma fábrica.
- Motivo: `escopos.py` responde qual valor vale e de onde veio. O que os módulos já guardavam entra na conta no nível certo, sem migração. A separação entre setores é política de linha: a transação leva os lugares do agente, e memória, base, conexão e entrega de outro setor não saem do banco.
- Consequência: quem lê em nome de um agente abre `escopos.como_agente`. Sem isso, vale o alcance da pessoa. Item sem setor vale para a fábrica inteira.
- Como voltar: apagar os valores de `scope_settings` devolve o comportamento anterior. Sem linhas em `item_homes`, nenhum item tem setor.

### 22. A saída cifra e decifra; a API só transporta

- Contexto: a plataforma passou a guardar chave de provedor, e só um serviço pode alcançar a internet.
- Motivo: a API já conhece `factory_master`. Cifrar com ela deixaria uma falha na API abrir o cofre. Por isso há outra chave mestra, só no contêiner `saida`, que devolve o valor cifrado e nunca o valor.
- Consequência: sem `saida` não se cadastra chave nem se envia pedido. Cada envio leva um recibo assinado pela API, de uso único. Quem controlar a API pode assinar um pedido, mas o destino faz parte da cifra: a chave não segue para outro endereço.
- Como voltar: parar o serviço. Nada mais depende dele.

## Decisões substituídas

### 13. Integração na `main` por avanço direto

- Situação: substituída. Vale a regra de commits só locais, em [decisoes.md](../decisoes.md). Enviar, integrar na `main` e implantar exigem autorização de uma pessoa.
- Contexto: o repositório não tem `master`.
- Motivo na ocasião: integrar sem reescrever o histórico.
- Consequência: os commits ficam preservados.
- Como voltar: reverter com outro commit, sem reescrever o histórico.
