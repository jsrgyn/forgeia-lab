"""Etapa 68 · Kit de Programação. Executar dentro da API de simulação:
docker exec -i forgeia33-simulation-api-1 python - < tests/devkit68.py
"""
import base64, time, uuid
from fastapi import HTTPException
from admin import manage, Operation
from catalog import connect, dict_row
import devkit68, kits57, qa50

tag = uuid.uuid4().hex[:6]
A, K = devkit68.AREA, kits57.AREA


def call(area, actor, op='list', project='Aurora', **args):
    with connect() as conn:
        c = conn.cursor(row_factory=dict_row)
        view = manage(c, project, actor, Operation(area=area))
        if op == 'list':
            return view
        return manage(c, project, actor, Operation(area=area, op=op, args=args, expected=view['version']))


dev = lambda actor, op='list', **a: call(A, actor, op, **a)
kit = lambda actor, op='list', **a: call(K, actor, op, **a)


def refused(fn, status, text=''):
    try:
        fn()
    except HTTPException as e:
        assert e.status_code == status and text in str(e.detail), (e.status_code, e.detail)
        return e.detail
    raise AssertionError('esperava recusa ' + text)


def item(kind, id):
    return next(x for x in kit('Ana')['items'][kind] if x['id'] == id)


def activate(kind, id):
    """Fluxo da 57: autor envia, outra pessoa aprova, uma terceira ativa."""
    cur = item(kind, id)
    if cur['status'] == 'Ativo':
        return cur
    if cur['status'] == 'Rascunho':
        kit(cur['author'], 'submit', type=kind, id=id)
    if item(kind, id)['status'] == 'Em revisão':
        approver = 'Ana' if cur['author'] != 'Ana' else 'Davi'
        kit(approver, 'approve', type=kind, id=id)
    kit('Davi' if cur['author'] != 'Davi' else 'Ana', 'activate', type=kind, id=id)
    return item(kind, id)


# 1. Rascunhos do kit, agentes exclusivos e aprovação por pessoas distintas.
seed = dev('Lia', 'setup')
agents = dev('Ana', 'agents')
main, review = seed['main'], seed['review']
commit_id = next(x['id'] for x in kit('Ana')['items']['skill'] if x['name'] == 'mensagem-de-commit' and x['id'] in main['skills'])

# Skill Creator: avaliação reprova a v1 (limite 40), o envio é recusado; a v2 corrigida passa.
skill = item('skill', commit_id)
if skill['status'] != 'Ativo':
    if skill.get('params', {}).get('limite') == 72:  # rodada anterior já corrigiu: volta a reproduzir a reprovação
        kit('Lia', 'edit', type='skill', id=commit_id, data=dict(params=dict(limite=40)))
    bad = dev('Lia', 'evaluate', id=commit_id)
    assert not bad['passed'] and bad['score'] == 0, bad
    assert bad['results'][0]['output']['tamanho'] == 40
    refused(lambda: kit('Lia', 'submit', type='skill', id=commit_id), 422, 'reprovada')
    kit('Lia', 'edit', type='skill', id=commit_id, data=dict(params=dict(limite=72)))
    good = dev('Lia', 'evaluate', id=commit_id)
    assert good['passed'] and good['version'] == bad['version'] + 1, good
    print(f'Skill Creator: mensagem-de-commit v{bad["version"]} reprovada (0%, assunto cortado em 40), envio recusado; v{good["version"]} aprovada 100%')

for sid in main['skills'] + review['skills']:
    if item('skill', sid)['status'] == 'Rascunho':
        ev = dev('Lia', 'evaluate', id=sid)
        assert ev['passed'], ev
if item('persona', main['persona'])['status'] == 'Rascunho':
    kit('Lia', 'submit', type='persona', id=main['persona'])
    refused(lambda: kit('Lia', 'approve', type='persona', id=main['persona']), 403, 'Autoaprovação')
ids = dict(skill=main['skills'] + review['skills'], tool=item('kit', main['kit'])['tools'], persona=[main['persona'], review['persona']])
for kind, values in ids.items():
    for x in values:
        assert activate(kind, x)['status'] == 'Ativo', (kind, x)
for k in (main['kit'], review['kit']):
    assert activate('kit', k)['status'] == 'Ativo'
kit('Ana', 'assign', type='kit', persona=main['persona'], kit=main['kit'], scope='organização', mode='conceder')
kit('Ana', 'assign', type='kit', persona=review['persona'], kit=review['kit'], scope='organização', mode='conceder')
kit('Ana', 'assign', type='agent', agent=agents['teo'], persona=main['persona'])
kit('Ana', 'assign', type='agent', agent=agents['ada'], persona=review['persona'])
st = dev('Ana')
assert st['status']['kit']['status'] == 'Ativo' and st['status']['agent']['effective']['persona_name'] == 'Téo'
assert st['reviewer']['agent']['effective']['persona_name'] == 'Ada'
assert all(s['evaluation'] and s['evaluation']['passed'] for s in st['status']['skills'])
assert {'dev-tdd', 'dev-webtest', 'tec-shell', 'tec-git'} <= set(st['status']['agent']['effective']['tool_names'])
print('Kit ativo:', st['status']['kit']['name'], 'v%d' % st['status']['kit']['version'], '·', len(st['status']['skills']), 'skills avaliadas ·',
      len(st['status']['tools']), 'ferramentas · agente', st['status']['agent']['name'], '· revisora Ada')

# 2. Documentação pela versão fixada (comportamento do Context7).
v1 = dev('Rui', 'docs', pacote='aurora-sdk', consulta='buscar cliente', lock='aurora-sdk==1.4.0')
v2 = dev('Rui', 'docs', pacote='aurora-sdk', consulta='buscar cliente', lock='aurora-sdk==2.0.0')
assert v1['versao'] == '1.4.0' and v1['entradas'][0] == 'cliente.buscar(codigo)' and not any('obter' in x for x in v1['entradas']), v1
assert v2['versao'] == '2.0.0' and 'clientes.obter(id)' in v2['entradas'] and not any('buscar(' in x for x in v2['entradas']), v2
refused(lambda: dev('Rui', 'docs', pacote='aurora-sdk', consulta='x', lock='aurora-sdk==3.1.0'), 404, 'sem documentação')
refused(lambda: dev('Rui', 'docs', pacote='aurora-sdk', consulta='x', lock='boreal-ui==0.9.1'), 422, 'sem versão fixada')
c7 = dev('Rui', 'context7', pacote='aurora-sdk', consulta='buscar cliente')
assert [r['params']['name'] for r in c7['requests']] == ['resolve-library-id', 'query-docs'] and c7['sent'] is False
print('Documentação: 1.4.0 → cliente.buscar; 2.0.0 → clientes.obter; 3.1.0 sem índice recusada; Context7 MCP só contrato, não enviado')

# 3. Memória entre conversas: proposta, aprovação por outra pessoa, nova sessão, isolamento, esquecimento e expiração.
refused(lambda: dev('Lia', 'memory_propose', eventos=['contato ana@exemplo.invalid'], session='s1'), 422, 'Dado pessoal')
m = dev('Lia', 'memory_propose', eventos=['código de cliente ' + tag + ' validado por regex C000', 'teste verde'], session='sessão A ' + tag)
assert not any(x['id'] == m['id'] for x in dev('Rui', 'memory_search', query='código cliente ' + tag, session='B')['memories'])
refused(lambda: dev('Lia', 'memory_approve', id=m['id']), 403, 'diferente')
dev('Rui', 'memory_approve', id=m['id'])
hit = dev('Carla', 'memory_search', query='código cliente ' + tag, session='sessão B ' + tag)['memories']
assert hit and hit[0]['id'] == m['id'] and tag in hit[0]['summary'] and hit[0]['session'] == 'sessão A ' + tag, hit
assert not call(A, 'Bia', 'memory_search', project='Boreal', query='código cliente ' + tag)['memories']
gone = dev('Ana', 'memory_forget', id=m['id'])
assert gone['deleted_rows'] == 1 and gone['status'] == 'Esquecida'
assert not any(x['id'] == m['id'] for x in dev('Carla', 'memory_search', query='código cliente ' + tag)['memories'])
refused(lambda: dev('Rui', 'memory_approve', id=m['id']), 404)
short = dev('Lia', 'memory_propose', eventos=['memória curta ' + tag], session='C', ttl_minutes=1)
dev('Rui', 'memory_approve', id=short['id'])
assert dev('Carla', 'memory_search', query='memória curta ' + tag)['memories']
time.sleep(61)
assert not dev('Carla', 'memory_search', query='memória curta ' + tag)['memories']
print('Memória: dado pessoal recusado, invisível antes da aprovação, recuperada em nova sessão, Boreal isolado, esquecida (1 linha apagada) e expirada após 1 minuto')

# 4. Demanda: plano, teste vermelho, depuração, verde, revisão por outra persona e QA da 50.
d = dev('Lia', 'demand')
assert d['stage'] == 'Plano aguardando aprovação' and d['docs']['versao'] == '1.4.0' and len(d['plan']['testes']) == 4
refused(lambda: dev('Lia', 'approve_plan', id=d['id']), 403)
refused(lambda: dev('Lia', 'red', id=d['id']), 409, 'Aprove o plano')
dev('Rui', 'approve_plan', id=d['id'])
red = dev('Lia', 'red', id=d['id'])
assert red['stage'] == 'Teste vermelho' and all(x['status'] == 'falhou' for x in red['red']['cases']) and len(red['red']['cases']) == 4
first = dev('Lia', 'implement', id=d['id'], candidate='primeira')
assert first['stage'] == 'Depuração' and sorted(first['debug']['failed']) == ['test_recusa_espacos', 'test_recusa_minuscula'], first['debug']
green = dev('Lia', 'implement', id=d['id'], candidate='corrigida')
assert green['stage'] == 'Teste verde' and all(x['status'] == 'passou' for x in green['green']['cases'])
assert len(green['green']['sha']) == 40 and green['green']['sha'] != red['red']['sha']
refused(lambda: dev('Lia', 'review', id=d['id'], verdict='aprovar'), 403)
refused(lambda: dev('Carla', 'review', id=d['id'], verdict='aprovar'), 403, 'Engenharia')
dev('Rui', 'review', id=d['id'], verdict='aprovar', note='Regex sem normalização conforme critério')
refused(lambda: dev('Rui', 'qa', id=d['id']), 403, 'Qualidade')
done = dev('Carla', 'qa', id=d['id'])
assert done['stage'] == 'Aprovado por QA' and done['qa']['release'] == 'Liberável para a janela semanal', done
gates = {g['sha']: g for g in call(qa50.AREA, 'Carla')['gates']}
assert green['green']['sha'] in gates
print(f'Demanda {d["id"]}: plano (Rui) → vermelho 4/4 → depuração 2 falhas → verde {green["green"]["sha"][:10]} → revisão Rui/Ada → QA Carla liberável')

# 5. Webapp testing com Playwright no navegador isolado e captura.
shot = dev('Lia', 'webtest', id=d['id'], valor='C001', esperado='Código válido')
png = base64.b64decode(shot['screenshot'])
assert shot['ok'] and png.startswith(b'\x89PNG') and shot['size'] > 5000 and len(shot['steps']) == 4, {k: v for k, v in shot.items() if k != 'screenshot'}
miss = dev('Lia', 'webtest', id=d['id'], valor='c001', esperado='Código válido')
assert not miss['ok'] and miss['findings'], 'o teste precisa falhar quando a página recusa'
inv = dev('Lia', 'webtest', id=d['id'], valor='c001', esperado='Código inválido')
assert inv['ok']
open('/tmp/webtest68.png', 'wb').write(png)
print(f'Playwright: Chromium {shot["browser"]}, 4 passos, captura PNG {shot["size"]} bytes; valor minúsculo falha a expectativa errada e passa a correta')

# 6. Permissão pelo kit: suspenso, o agente não executa.
kit('Ana', 'suspend', type='kit', id=main['kit'], reason='Ensaio 68')
try:
    d2 = dev('Lia', 'demand')
    dev('Rui', 'approve_plan', id=d2['id'])
    refused(lambda: dev('Lia', 'red', id=d2['id']), 403, 'Kit suspenso')
    refused(lambda: dev('Lia', 'webtest', id=d2['id']), 403, 'Kit suspenso')
finally:
    kit('Ana', 'resume', type='kit', id=main['kit'], reason='Fim do ensaio 68')
print('Kit suspenso bloqueia TDD e navegador do agente; retomado')
print('Kit de Programação OK', tag)
