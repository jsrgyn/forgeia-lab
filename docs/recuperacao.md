# Operação local no macOS ARM64

Execute na raiz original do laboratório, com Docker CLI, Colima, Compose 5.4.0 e Python 3 do Homebrew já disponíveis. Os scripts usam HOME e DOCKER_CONFIG exclusivos. Não use o contexto padrão ou comandos Docker avulsos.

## Inicialização

```sh
sh prepare
sh start-vm
./lab doctor
./lab up
./lab status
./lab test
```

Use prepare na primeira configuração. Ele cria segredos aleatórios apenas em ambiente novo. A pasta .local tem acesso restrito ao proprietário. A VM recebe apenas .local/share como compartilhamento de projeto. Os arquivos são legíveis dentro da VM dedicada para que os serviços sem privilégios consigam montá-los. Não compartilhe a VM nem versione .local ou .l. A VM usa 2 CPUs, 4 GiB de memória e disco de dados de 30 GiB além do disco de sistema. A criação e o build podem baixar dependências públicas.

Com a VM já ativa, comece por doctor. Ele verifica o socket, o motor e a configuração Compose em modo silencioso. Aguarde up terminar antes de testar. Abra http://127.0.0.1:4173 e confira API, banco e worker. O painel consulta /api/health a cada 15 segundos. O worker atualiza o banco a cada 5 segundos. O serviço migrate deve terminar com código 0.

## Recuperação sem apagar dados

- Para parar, execute `./lab stop`. Para retomar, execute `./lab up && ./lab test`. O volume forgeia-lab_pgdata permanece associado à VM. Persistência após reinício não substitui backup.
- Se faltar o socket após reiniciar o Mac, execute `sh start-vm` e `./lab doctor`. Se o endpoint divergir ou o disco não estiver presente, pare e solicite correção. Não recrie a VM.
- Se faltar um segredo, interrompa e recupere o original de uma cópia local autorizada. Não gere outro sobre um banco existente. Não exiba o conteúdo dos arquivos.
- Se a porta estiver ocupada, confira `lsof -nP -iTCP:4173 -sTCP:LISTEN`. Não encerre serviços alheios. Se migrate falhar ou a tela continuar indisponível, confira `./lab status` e solicite correção antes de avançar. Não remova volumes nem altere tabelas manualmente.

## Conferência de persistência

Em um subshell, rode antes e depois de stop e up. O UUID deve permanecer idêntico e o horário deve avançar.

```sh
( . ./engine.sh
  docker compose exec -T db psql -U postgres -d lab -c 'SELECT id, beat FROM heartbeat'
)
```

Os Dockerfiles usam índices oficiais fixados por SHA-256, com variante Linux ARM64. A API e o worker compartilham o mesmo build. O lock Python contém hashes dos wheels Linux ARM64 para Python 3.12. O build web usa npm ci e package-lock.json. O proxy atende GET /api/health e POST de sessão e catálogo da Etapa 03.

## Conferência do catálogo

Abra http://127.0.0.1:4173 e escolha Ana no seletor de simulação. Em Atividades selecione #28 e #32 e expanda Módulo para comparar versões, hashes e aprovação. Veja o alerta no topo. Em Busca procure Lua Azul e depois Sol Verde. Apenas a primeira deve retornar fonte. Histórico mostra as fontes e a lacuna.

Para repetir manualmente, abra uma atividade, envie em DNA um limite de módulo diferente, marque Crítica e troque para Carla. Confira o documento pendente, informe o motivo e aprove. Volte para Ana e abra outra atividade. Compare as duas e exporte os pacotes. Eva e Bruno pertencem a Boreal.

Execute ./lab test para saúde, RLS e conflito transacional sem persistir o conflito. O comando python3 tests/catalog.py adiciona atividades, nova versão de módulo, aprovação e eventos fictícios permanentes. Use apenas quando desejar outra rodada e não houver revisão pendente nem conflito no cenário. Nenhum teste limpa o histórico.

## Etapa 04 | Minha fila

Use ./lab up para aplicar as migrações 0003 e 0004 e carregar apenas demandas ausentes. O script de carga usa as mesmas transições da API. A execução não restaura o estado inicial de demandas já alteradas. Use ./lab test para validar comandos com rollback, autorização pelo proxy e isolamento. Para a conferência adicional do DOM com as fixtures iniciais, execute node tests/queue.mjs. Esse teste usa o jsdom 26.1.0 já disponível em .local/render neste laboratório.

Em http://127.0.0.1:4173 escolha Ana, Minha fila e D01. Compare v1 e v2, veja a evidência e abra Aprovar, Devolver ou Rejeitar. O registro só ocorre após confirmar com motivo e evidência. A troca de perfil inicia outra sessão. Em Lia, abra Backlog e D02 para ler QA-02. D03 aguarda a publicação de D02. D04 exige edição da regra. Para cadastrar, use Nova demanda e um código livre como D05. Dependências são códigos separados por vírgulas.

Se a fila indicar versão desatualizada, use Atualizar e compare antes de decidir de novo. Em caso de falha de rede, repetir o envio do mesmo formulário sem mudar os campos preserva a chave. Reabrir a ação gera outra chave. Não altere o histórico diretamente.

## Etapa 05 | Trabalhos locais

Execute ./lab up, ./lab status e ./lab test. Em http://127.0.0.1:4173 escolha Lia, Backlog e D01. Em Agentes simulados, expanda o histórico do Analista. A primeira reserva expirou, a segunda produziu a entrevista. Abra D04 para ler a pergunta. Responder em Regras abre a edição do backlog. A confirmação cria versão nova, preserva a pergunta anterior e requer nova solicitação. Para apenas conferir, não confirme a edição.

Use Lia ou Davi para pausar, retomar e cancelar trabalhos disponíveis. O cancelamento é terminal para aquela chave. Davi pode selecionar emergência ou reprocessar falhas esgotadas. Em caso de interrupção, use ./lab up e aguarde expiração e espera antes de reprocessar. A fila não precisa ser limpa. O painel atualiza enquanto há reservas ou trabalhos em fila. Para propostas de Conhecimento, selecione Ana em Aurora ou Eva em Boreal, envie o rascunho e use Carla ou Bruno, respectivamente, para revisar na aba DNA.

Com fila ociosa e sem rascunho de módulo pendente, execute ./lab test-jobs. Esse ensaio usa rollback. Para as quatro fixtures desta etapa use também os comandos abaixo.

```sh
( . ./engine.sh; python3 tests/recovery.py )
node tests/jobs.mjs
```

O primeiro script interrompe e reinicia o worker real somente na primeira execução sem análise de D01. Nas seguintes, confere a evidência persistida e a deduplicação. Requer D01 v2 e D04 v1 intactas. O segundo usa jsdom já disponível em .local/render para examinar a interface sem gravar respostas.
