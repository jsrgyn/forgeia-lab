# 121 · Homologação e produção nascem vazias

Fase 1 · Depende de: 120 · Pedidos 1 e 10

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
4. **Instância nova com volume próprio.** Crie um comando em `sh lab32` que prepara uma geração vazia do perfil, com volume e marcador de destino novos, e mantém a anterior parada e recuperável. Ele exige confirmação digitada, cópia validada e perfil explícito. Mostre como voltar.
5. **Aplicação à homologação.** Com a cópia da 119 conferida, prepare a geração vazia da homologação. Não a coloque no lugar da atual ainda: a troca acontece no fim da etapa 124, quando houver login.
6. **Instância descartável para testes.** Um comando cria homologação ou produção vazia com nome, porta em loopback, rede e volume próprios, e a remove por rótulo. Siga o cuidado das instâncias efêmeras existentes. Só pode remover o que ele mesmo criou.
7. **Estado vazio em toda tela.** Percorra os módulos com o banco vazio. Nenhuma tela pode quebrar, ficar em branco ou mostrar exemplo.
8. **Faixa do ambiente.** Simulação informa "dados de exemplo". As outras informam o ambiente, sem parecer aviso de erro.

## Pronto quando

- Consulta direta ao banco de homologação e de produção novos mostra zero fábricas, usuários, agentes, demandas, documentos, bases, memórias e conexões.
- Busca nas respostas da API desses ambientes não encontra nome de pessoa nem de fábrica de exemplo.
- A simulação continua com os exemplos e a regressão passa.
- O volume antigo da homologação está intacto, com a mesma contagem registrada na 119, e o retorno a ele foi ensaiado na instância descartável.
- Todas as rotas de leitura respondem com o banco vazio, sem erro 500.
- Rodar a semente fora da simulação é recusado por teste.

## Commit

`feat(ambientes): [121] iniciar homologação e produção vazias e isolar exemplos na simulação`
