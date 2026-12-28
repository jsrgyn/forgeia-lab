# Etapa 80 · Documentação e verificação

A base de trabalho é 5cbcabb, com correções de histórico em 50ed099 e f9f0a04, e coleta de processos do serviço de documentos em 07f791c. A publicação foi substituída por validação local conforme autorização do usuário. Consulte o [relatório final](relatorio-final.md), o [índice por função](../manuais-anteriores/README.md), as [habilidades](matriz-habilidades.md) e o [inventário](../manuais-anteriores/30-inventario.md).

## Roteiro de conferência

1. Na raiz confirmada, leia o [início rápido](../manuais-anteriores/README-raiz.md). Confira o contexto pelo engine.sh e o nome do motor antes de executar qualquer comando da pilha.
2. Prepare uma pasta vazia sob .local/tmp com mktemp e extraia o conteúdo versionado. O exemplo abaixo usa o ambiente provisionado do laboratório. Os scripts de operação conferem o caminho físico da raiz e não devem ser modificados para aceitar outra raiz.
3. Execute os testes em série. Para o navegador use a identificação de dez caracteres impressa pela campanha. Substitua a variável campanha no terminal. A ponte local deve estar ativa.
4. Confira no índice as entradas de 01 a 30, verifique os exemplos JSON e os vínculos para cada menu. Em caso de falha de versão, atualize e confira o diário antes de repetir. Para reverter uma alteração documental, restaure a redação anterior em uma nova revisão. A correção de código da 71 está separada.

```sh
. ./engine.sh
docker info --format '{{.Name}}'
copia=$(mktemp -d "$root/.local/tmp/conferencia80.XXXXXX")
git archive HEAD | tar -xf - -C "$copia"
sed "s|tests/|$copia/tests/|g" "$copia/tests/regression79.sh" | sh
sed "s|tests/campaign79.py|$copia/tests/campaign79.py|;s|Path('tests'|Path('$copia/tests'|" "$copia/tests/campaign79.sh" | sh
node tests/tela79.mjs "$campanha"
docker exec -i forgeia33-simulation-api-1 python -Bu - < "$copia/tests/history71.py"
```

As substituições acima apenas apontam os testes à árvore limpa. Os dados são do laboratório existente. Não foi inicializada outra VM. Os perfis usam destinos sintéticos nos testes de contrato. O perfil de produção não foi iniciado.

## Exemplos de validação offline

Para validar apenas o contrato de configuração, execute o bloco na raiz versionada. Ele usa identificadores fictícios em memória, sem abrir banco, rede, motor ou perfil. Os 12 casos negativos variam a porta ou o destino, um campo por vez.

```sh
python3 -B - <<'PY'
from apps.api.environment32 import PORTS, validate
for name, port in PORTS.items():
    e = dict(FORGEIA_ENV=name, FORGEIA_PORT=str(port), FORGEIA_NETWORK='internal',
             FORGEIA_ENSAIO='ciclo', FORGEIA_SIMULATION='local' if name=='simulation' else '',
             FORGEIA_TARGET=name+'-'+'a'*32)
    assert validate(e)==e['FORGEIA_TARGET']
    for other, wrong in PORTS.items():
        if other==name:
            continue
        for change in [dict(FORGEIA_PORT=str(wrong)), dict(FORGEIA_TARGET=other+'-'+'a'*32)]:
            try:
                validate({**e, **change})
            except ValueError:
                continue
            raise AssertionError((name, other))
    print(name, 'OK')
PY
```

Para conferir os contratos expostos na simulação, use o portal na porta 4232 e o cliente de demonstração em rede privada. O exemplo não salva material de autenticação.

```sh
curl -fsS http://127.0.0.1:4232/api/v1/openapi.json | python3 -c 'import sys,json; assert "/api/v1/{project}/kit-run" in json.load(sys.stdin)["paths"]'
curl -fsS http://127.0.0.1:4232/api/v1/asyncapi.json | python3 -c 'import sys,json; assert "kit" in json.load(sys.stdin)["channels"]'
cat examples/sdk78.py tests/worker78.py | docker exec -i forgeia33-simulation-worker-1 python -B -
```
