# 121 · Homologação e produção nascem vazias

Fase 1 · Depende de: 120 · Pedidos 1, 10 e 27

## Objetivo

A simulação mostra a plataforma funcionando com exemplos. Homologação e produção abrem sem nenhum cadastro de negócio, prontas para o administrador.

## Ponto de partida

- `profiles32.py` roda `fixtures.py` e `backfill.py` em simulação e homologação. Só produção pula.
- As migrações `catalog.py`, `queue_members.py` e `selection.py` inserem Aurora e Boreal em homologação.
- `roster()` injeta quatro agentes na leitura, em qualquer perfil. Outros módulos podem ter exemplos embutidos: use o inventário da 119.
- O volume atual da homologação tem dados do usuário e não pode ser apagado.

## Construir

1. **Pasta única de sementes da simulação.** Mova para ela tudo o que é exemplo: pessoas, fábricas, demandas, regras, agentes, personas de pessoas fictícias e estrutura. A carga é idempotente e se recusa a rodar fora da simulação.
2. **O que é essencial em toda instância**, sempre como **Padrão da plataforma** e somente leitura: perfis, ações, funções no processo, tipos de estrutura, estados, catálogo de profissões e modelos que o administrador pode copiar. Catálogo não é registro: nada aparece como criado, ativo ou com responsável.
3. **Migrações sem dados de exemplo.** Em banco novo de homologação e produção não entra pessoa nem fábrica. Uma instalação já migrada não perde nada.
4. **Subir mantendo ou subir zerado.** O comando de subida ganha o parâmetro `--zerar`:

   | Comando, com `FORGEIA_ENV=staging` | Efeito |
   |---|---|
   | `sh lab32 up` | Aplica a versão e as migrações e **mantém todos os cadastros**. É o padrão |
   | `sh lab32 up --zerar` | Apaga a base da homologação e sobe outra, sem nenhum registro, pronta para um convite novo |

   Regras do `--zerar`:
   - Vale para homologação e para a instância descartável. Produção e simulação recusam, com explicação.
   - Mostra antes o ambiente, o volume e quantas fábricas, usuários, agentes e demandas serão apagados. Só segue se a pessoa digitar `ZERAR HOMOLOGACAO` em terminal interativo. Não há opção para pular a confirmação.
   - Faz e testa uma cópia com `recovery38` antes de apagar. Se a cópia falhar, nada é apagado. No fim, mostra a referência da cópia e o comando para recuperar.
   - Confere contexto, projeto Compose, nome e rótulo do volume e marcador de destino. Para os serviços, remove somente os volumes de dados desse perfil, cria marcador novo, aplica as migrações e confere a saúde. Certificados, chaves de recuperação e cópias permanecem.
   - Se falhar depois de apagar, repetir o comando termina a criação. Uma base pela metade não é apresentada como pronta.
   - A base nova é uma instância nova: sessões antigas não valem e o convite único volta a estar disponível.
   - `profiles32.py` aceita hoje uma ação só: argumento desconhecido ou em ação errada é recusado, nunca ignorado.
5. **Homologação do usuário.** O agente não executa `--zerar` nela, em nenhuma etapa. Quem decide e digita é o usuário, a partir do fim da etapa 124, quando houver login.
6. **Instância descartável para testes.** Um comando cria homologação ou produção vazia com nome, porta em loopback, rede e volume próprios, e a remove por rótulo. Siga o cuidado das instâncias efêmeras existentes. Só pode remover o que ele mesmo criou.
7. **Estado vazio em toda tela.** Percorra os módulos com o banco vazio. Nenhuma tela pode quebrar, ficar em branco ou mostrar exemplo.
8. **Faixa do ambiente.** Simulação informa "dados de exemplo". As outras informam o ambiente, sem parecer aviso de erro.

## Pronto quando

- Consulta direta ao banco de homologação e de produção novos mostra zero fábricas, usuários, agentes, demandas, documentos, bases, memórias e conexões.
- Busca nas respostas da API desses ambientes não encontra nome de pessoa nem de fábrica de exemplo.
- A simulação continua com os exemplos e a regressão passa.
- Na instância descartável: criar cadastros, subir sem o parâmetro e encontrar tudo; subir com `--zerar` e encontrar zero registros; recuperar a cópia em destino isolado com inventário igual.
- `--zerar` não apaga nada quando: a confirmação está errada, não há terminal, a cópia falha, o destino diverge, o perfil é produção ou simulação.
- Durante e depois do ensaio, os volumes de simulação, produção e homologação do usuário estão intactos, com a contagem registrada na 119.
- Todas as rotas de leitura respondem com o banco vazio, sem erro 500.
- Rodar a semente fora da simulação é recusado por teste.

## Commit

`feat(ambientes): [121] iniciar homologação e produção vazias e permitir subir zerado`
