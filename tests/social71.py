"""Etapa 71 · Kit de Social & Conteúdo. Executar dentro da API de simulação:
docker exec -i forgeia33-simulation-api-1 python - < tests/social71.py
"""
import base64, io, json, os, re, uuid
from datetime import date, timedelta
from email.utils import parseaddr
from fastapi import HTTPException
from PIL import Image
from admin import manage, Operation
from catalog import connect, dict_row
import image63, kits57, social71, video64

tag = uuid.uuid4().hex[:6]
A, K = social71.AREA, kits57.AREA
FIX = social71.FIX
OUT = '/tmp/social71'
os.makedirs(OUT, exist_ok=True)


def call(area, actor, op='list', project='Aurora', **args):
    with connect() as conn:
        c = conn.cursor(row_factory=dict_row)
        view = manage(c, project, actor, Operation(area=area))
        if op == 'list':
            return view
        return manage(c, project, actor, Operation(area=area, op=op, args=args, expected=view.get('version', 0)))


soc = lambda actor, op='list', **a: call(A, actor, op, **a)
kit = lambda actor, op='list', **a: call(K, actor, op, **a)
img = lambda actor, op='list', **a: call(image63.AREA, actor, op, **a)
vid = lambda actor, op='list', **a: call(video64.AREA, actor, op, **a)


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
        kit('Ana' if cur['author'] != 'Ana' else 'Davi', 'approve', type=kind, id=id)
    kit('Davi' if cur['author'] != 'Davi' else 'Ana', 'activate', type=kind, id=id)
    return item(kind, id)


# 1. Rascunhos, agentes exclusivos, avaliação antes do envio e aprovação por pessoas distintas.
seed = soc('Lia', 'setup')
agents = soc('Ana', 'agents')
main, review = seed['main'], seed['review']
for sid in main['skills'] + review['skills']:
    if item('skill', sid)['status'] == 'Rascunho':
        ev = soc('Lia', 'evaluate', id=sid)
        assert ev['passed'] and ev['tests'] >= 2, ev
if item('persona', main['persona'])['status'] == 'Rascunho':
    kit('Lia', 'submit', type='persona', id=main['persona'])
    refused(lambda: kit('Lia', 'approve', type='persona', id=main['persona']), 403, 'Autoaprovação')
    refused(lambda: kit('Rui', 'approve', type='persona', id=main['persona']), 403)
ids = dict(skill=main['skills'] + review['skills'], tool=item('kit', main['kit'])['tools'], persona=[main['persona'], review['persona']])
for kind, values in ids.items():
    for x in values:
        assert activate(kind, x)['status'] == 'Ativo', (kind, x)
for k in (main['kit'], review['kit']):
    assert activate('kit', k)['status'] == 'Ativo'
    assert item('kit', k)['approver'] != item('kit', k)['author']
kit('Ana', 'assign', type='kit', persona=main['persona'], kit=main['kit'], scope='organização', mode='conceder')
kit('Ana', 'assign', type='kit', persona=review['persona'], kit=review['kit'], scope='organização', mode='conceder')
kit('Ana', 'assign', type='agent', agent=agents['bia'], persona=main['persona'])
kit('Ana', 'assign', type='agent', agent=agents['tereza'], persona=review['persona'])
st = soc('Ana')
assert st['status']['kit']['status'] == 'Ativo' and st['status']['agent']['effective']['persona_name'] == 'Bia'
assert st['reviewer']['agent']['effective']['persona_name'] == 'Tereza'
assert item('persona', main['persona'])['human'] == 'Lia' and item('persona', review['persona'])['human'] == 'Carla'
assert len(st['status']['skills']) == 6 and all(s['evaluation'] and s['evaluation']['passed'] for s in st['status']['skills'])
names = set(st['status']['agent']['effective']['tool_names'])
assert set(social71.KIT_TOOLS) <= names, names
tools = {x['name']: x for x in kit('Ana')['items']['tool'] if x['status'] != 'Revogado'}
for n in social71.KIT_TOOLS:
    t = tools[n]
    assert t['risk'] in kits57.RISKS and t['input']['type'] == 'object' and t['output']['type'] == 'object' and t['scopes'] and t['cost'] and t['origin'] and t['license']
    assert t['limits']['calls_per_minute'] >= 1 and t['approver'] and t['approver'] != t['author'], t
for n in ('instagram-graph-api', 'linkedin-posts-api', 'x-api-v2', 'youtube-data-api'):
    assert tools[n]['risk'] == 'efeito externo' and tools[n]['status'] == 'Rascunho' and n not in names
print('Kit ativo:', st['status']['kit']['name'], 'v%d' % st['status']['kit']['version'], '·', len(st['status']['skills']), 'skills avaliadas ·',
      len(st['status']['tools']), 'ferramentas · agente', st['status']['agent']['name'], '· revisora Tereza · 4 APIs de redes em rascunho fora do kit')

# 2. Pauta: prática manipulativa recusada e registrada só com hash e tamanho; termo proibido pelo guia de marca recusado.
bad = 'Últimas 3 unidades! Corra que acaba em 10 minutos.'
r = soc('Lia', 'pauta', mensagem=bad)
assert r['status'] == 422 and {'PP-01', 'PP-02'} <= {p['id'] for p in r['praticas']}, r
rec = soc('Ana')['refusals'][0]
assert rec['id'] == r['id'] and rec['texto_tamanho'] == len(bad) and 'unidades' not in json.dumps(rec, ensure_ascii=False)
refused(lambda: soc('Lia', 'pauta', mensagem='Um método milagroso para a horta.'), 422, 'milagroso')
refused(lambda: soc('Carla', 'pauta'), 403, 'autoria')
print('Pauta:', r['refused'], '· termo "milagroso" recusado pelo guia de marca')

# 3. Pauta → rascunho (agente com ferramentas do kit).
d = soc('Lia', 'pauta')
refused(lambda: soc('Ana', 'generate', id=d['id']), 403)
g = soc('Lia', 'generate', id=d['id'])
assert g['stage'] == 'Rascunho' and all(g['draft_check'][k] for k in ('calendario', 'carrossel', 'video', 'ebook', 'emails')), g['draft_check']
assert g['draft_check']['fora_da_marca'], 'o rascunho do agente deveria trazer "kit DIY" fora do glossário'
refused(lambda: soc('Lia', 'produce', id=d['id'], pieces=[]), 409, 'revisão linguística')

# 4. Revisão linguística da 62: sugestões, rejeição com motivo, guia de marca bloqueia e segunda rodada aceita tudo.
pv = soc('Lia', 'linguistic', id=d['id'], preview=True)
cats = {s['category'] for s in pv['sugestoes']}
assert {'Acentuação', 'Glossário'} <= cats, cats
assert any(s['before'] == 'voce' and s['after'] == 'você' for s in pv['sugestoes']) and any(s['before'] == 'kit DIY' for s in pv['sugestoes'])
gl = next(s for s in pv['sugestoes'] if s['category'] == 'Glossário')
refused(lambda: soc('Lia', 'linguistic', id=d['id'], rejeitar=[dict(texto=gl['texto'], inicio=gl['start'])]), 422, 'motivo')
refused(lambda: soc('Carla', 'linguistic', id=d['id']), 403, 'autoria')
l1 = soc('Lia', 'linguistic', id=d['id'], rejeitar=[dict(texto=gl['texto'], inicio=gl['start'], motivo='Nome comercial do produto')])
assert l1['stage'] == 'Revisado (62)' and l1['linguistica']['pendentes'] == 0 and len(l1['linguistica']['rejeitadas']) == 1
refused(lambda: soc('Lia', 'produce', id=d['id'], pieces=['x']), 409, 'Guia de marca')
l2 = soc('Lia', 'linguistic', id=d['id'])
L = l2['linguistica']
assert L['rodadas'] == 2 and L['pendentes'] == 0 and not L['rejeitadas'] and L['total'] >= 1 and L['por_categoria'].get('Glossário') == 1, L
draft = soc('Lia', 'files', id=d['id'])['draft']
texts = json.dumps(draft, ensure_ascii=False)
assert 'voce' not in texts and 'tambem' not in texts and 'kit DIY' not in texts and 'kit faça você mesmo' in texts
print(f"Revisão 62: {pv['textos']} textos distintos, {len(pv['sugestoes'])} sugestões ({', '.join(sorted(cats))}); rodada 1 com glossário rejeitado → produção recusada pelo guia de marca;",
      f"rodada 2 aceita tudo, {L['pendentes']} pendências")

# 5. Imagens da 63: peça sem aprovação recusada; três peças aprovadas por Davi entram no carrossel.
briefs = ['Folhas de manjericão em tons de mar ' + tag, 'Vasos de barro e sol da manhã ' + tag, 'Regador e gotas sobre a terra ' + tag]
pieces = [img('Lia', 'create', brief=b, person=False, rights='Própria')['id'] for b in briefs]
for p in pieces:  # paleta verde da 63, próxima do tema menta do guia de marca
    img('Lia', 'edit', id=p, instruction='usar floresta')
refused(lambda: soc('Lia', 'produce', id=d['id'], pieces=pieces), 403, 'sem aprovação')
for p in pieces:
    img('Davi', 'approve', id=p)
refused(lambda: soc('Ana', 'produce', id=d['id'], pieces=pieces), 403)
pr = soc('Lia', 'produce', id=d['id'], pieces=pieces)
ev = pr['evidence']
assert pr['stage'] == 'Produzida' and ev['markdown_lint'] and ev['marca_ok'] and ev['rotulo_ia'] and ev['praticas_proibidas'] == 0, ev

# 5a. Calendário de 30 dias conferido de forma independente contra estratégia e limites versionados.
strategy = json.loads((FIX / 'estrategia.json').read_text())
limits = json.loads((FIX / 'limites_redes.json').read_text())
items = draft['calendario']['itens']
start = date.fromisoformat(draft['calendario']['inicio'])
assert [i['data'] for i in items] == [(start + timedelta(days=k)).isoformat() for k in range(30)] and len({i['data'] for i in items}) == 30
for p in strategy['pilares']:
    n = sum(i['pilar'] == p['id'] for i in items)
    assert abs(n - p['peso'] * 30) <= strategy['tolerancia_pilar'], (p['id'], n)
assert {i['funil'] for i in items} == {'Topo', 'Meio', 'Fundo'} and ev['maior_sequencia_pilar'] <= 2
field = {'instagram': 'legenda', 'linkedin': 'texto', 'x': 'texto', 'youtube': 'descricao'}
for i in items:
    net = limits['redes'][i['rede']]
    assert i['formato'] in net['formatos'] and len(i['legenda']) <= net['campos'][field[i['rede']]]['max_caracteres'], i
    assert len(i['hashtags']) <= 5 and i['rotulo'] == social71.LABEL
assert {i['peca'] for i in items if i['peca']} == {'carrossel', 'video', 'ebook'}
assert 'sem conferência automática com a fonte' in limits['conferencia'].casefold() and limits['data_de_conferencia'] == '2026-12-23'
print(f"Calendário: 30 dias de {items[0]['data']} a {items[-1]['data']}, pilares {ev['por_pilar']}, funil {ev['por_funil']}, redes {ev['por_rede']},",
      f"no máximo {ev['maior_sequencia_pilar']} dias seguidos do mesmo pilar; markdownlint aprovou a exportação")

# 5b. Carrossel com as três imagens aprovadas da 63.
f = soc('Lia', 'files', id=d['id'], video=True)
assert f['same'] and len(f['cards']) == 5 and [x['id'] for x in f['imagens63']] == pieces
pieces63 = {x['id']: x for x in img('Ana')['pieces']}
assert all(r['hash'] == pieces63[r['id']]['approved_hash'] for r in f['imagens63'])
car = draft['carrossel']
lim = limits['redes']['instagram']['campos']
assert lim['carrossel']['min_itens'] <= len(car['slides']) <= lim['carrossel']['max_itens'] and len(car['legenda']) <= lim['legenda']['max_caracteres']
for k, raw in enumerate(f['cards']):
    png = base64.b64decode(raw)
    im = Image.open(io.BytesIO(png))
    assert png.startswith(b'\x89PNG') and im.size == (1080, 1080)
    open(f'{OUT}/card-{k + 1}.png', 'wb').write(png)
assert social71.pecas_sociais(dict(slides=[dict(titulo='Card', texto='x')] * 11), {})['dentro_limites'] is False

# 5c. Roteiro e vídeo local da 64.
jobs = {j['id']: j for j in vid('Ana')['jobs']}
job = jobs[ev['video_job']]
assert job['status'] == 'Concluído' and job['scenes'] == draft['video']['cenas'] and job['duration'] == 25 and job['profile'] == '9:16' and not job['published']
mp4 = base64.b64decode(f['video']['mp4'])
assert mp4[4:8] == b'ftyp' and __import__('hashlib').sha256(mp4).hexdigest() == job['hash'] == f['video']['hash']
info = social71.mp4_info(mp4)
kinds = {t['tipo']: t for t in info['faixas']}
assert abs(info['duracao_s'] - 25) <= 0.25 and kinds['vide']['codec'] == 'avc1' and kinds['soun']['codec'] == 'mp4a' and (kinds['vide']['largura'], kinds['vide']['altura']) == (270, 480)
assert f['video']['srt'].count('-->') == 5 and all(s in f['video']['srt'] for s in draft['video']['cenas'])
open(f'{OUT}/video.mp4', 'wb').write(mp4)
open(f'{OUT}/video-capa.png', 'wb').write(base64.b64decode(f['video']['thumbnail']))
print(f"Carrossel: 5 cards 1080×1080 com 3 imagens aprovadas da 63 (hash conferido), legenda {len(car['legenda'])} ≤ {lim['legenda']['max_caracteres']} ·",
      f"Vídeo 64 {job['id'][:8]}: {info['duracao_s']} s, H.264 270×480 + AAC, 5 legendas SRT, {len(mp4)} bytes")

# 5d. E-book em PDF pelo LibreOffice da 66.
pdf = base64.b64decode(f['pdf'])
pages = len(re.findall(rb'/Type\s*/Page\b(?!s)', pdf))
assert pdf.startswith(b'%PDF-') and pdf.rstrip().endswith(b'%%EOF') and pages == f['pdf_info']['paginas'] >= 5, (pages, f['pdf_info'])
assert f['pdf_info']['valido'] and f['pdf_info']['rotulo'] and 'LibreOffice' in f['pdf_info']['produtor'] and f['pdf_info']['caracteres'] > 1500
assert all(x.startswith('Liberation') or x == 'OpenSymbol' for x in f['pdf_info']['fontes']), f['pdf_info']['fontes']
open(f'{OUT}/ebook.pdf', 'wb').write(pdf)
print(f"E-book: PDF {f['pdf_info']['bytes']} bytes, {pages} páginas, {f['pdf_info']['caracteres']} caracteres extraídos por pypdf, fontes {', '.join(f['pdf_info']['fontes'])}, produtor {f['pdf_info']['produtor']}")

# 6. Revisão pela persona Tereza (Carla), aprovação de Produto e agendamento simulado por Operações.
refused(lambda: soc('Lia', 'review', id=d['id'], verdict='aprovar'), 403, 'diferente')
refused(lambda: soc('Rui', 'review', id=d['id'], verdict='aprovar'), 403, 'Qualidade')
rv = soc('Carla', 'review', id=d['id'], verdict='aprovar', note='Evidências conferidas')
assert rv['stage'] == 'Revisada' and rv['review']['persona'] == 'Tereza' and len(rv['review']['automatic']['verificados']) == 9
for who in ('Carla', 'Lia', 'Rui'):
    refused(lambda: soc(who, 'approve', id=d['id']), 403)
refused(lambda: soc('Davi', 'schedule', id=d['id']), 409, 'aprovada')
assert soc('Ana', 'approve', id=d['id'], reason='Pacote de conteúdo conferido')['stage'] == 'Aprovada'
refused(lambda: soc('Ana', 'schedule', id=d['id']), 403, 'Operações')
refused(lambda: soc('Lia', 'schedule', id=d['id']), 403)
sc = soc('Davi', 'schedule', id=d['id'])
assert sc['stage'] == 'Agendada' and sc['schedule']['total'] == 30 and sc['schedule']['publicados'] == 0
f2 = soc('Davi', 'files', id=d['id'])
ct = f2['contratos']
assert ct['enabled'] is False and ct['sent'] is False and {r['rede'] for r in ct['requests']} == {'instagram', 'youtube', 'linkedin', 'x'}
ig = next(r for r in ct['requests'] if r['rede'] == 'instagram')['chamadas']
assert ig[-1]['path'] == '/{ig-user-id}/media_publish' and len(ig) == 5 + 2
assert vid('Ana')['jobs'] and {j['id']: j for j in vid('Ana')['jobs']}[job['id']]['status'] == 'Aprovado'
print('Revisão: Carla com a persona Tereza (9/9) → aprovação de Ana; Lia, Rui e Carla recusados; Davi agendou 30 itens em simulação (0 publicados),',
      'aprovou o vídeo na 64; contratos Instagram/YouTube/LinkedIn/X montados com enabled=false e sent=false')

# 7. Sequência de cinco e-mails: segmentação, consentimento, entrega na caixa local da 44 e descadastro testado.
# Cada repetição precisa preservar todos os descadastros anteriores.
optout = 'L02' + tag
social71.CONTACTS = [dict(x, id=optout) if x['id'] == 'L02' else x for x in social71.CONTACTS]
refused(lambda: soc('Lia', 'enroll', id=d['id']), 403, 'Operações')
s = soc('Davi', 'enroll', id=d['id'])
assert sorted(s['consent']) == ['L01', optout, 'L03'] and len(s['queue']) == 15
om = {x['id']: x['motivo'] for x in s['omitidos']}
assert om['L04'] == 'sem consentimento' and om['L05'].startswith('segmento') and om['L06'].startswith('gatilho'), om
t1 = soc('Davi', 'tick', sequence=s['id'], dia=2)
assert t1['entregues'] == 5, t1
seq = next(x for x in soc('Davi')['sequences'] if x['id'] == s['id'])
got = [q for q in seq['queue'] if q['estado'].startswith('Entregue')]
assert sorted((q['contato'], q['email']) for q in got) == [('L01', 1), ('L01', 2), (optout, 1), (optout, 2), ('L03', 1)]
for q in got:
    h = q['capturado']['headers']
    assert parseaddr(h['To'])[1] == 'caixa@example.invalid' and h['List-Unsubscribe-Post'] == 'List-Unsubscribe=One-Click' and q['capturado']['tls']
    assert h['X-ForgeIA-Contato'] == q['contato'] and social71.LABEL in q['capturado']['texto'] and social71.LABEL == h['X-ForgeIA-Rotulo']
    link = re.search(r'<(https://descadastro\.example\.invalid/u/[^>]+)>', h['List-Unsubscribe']).group(1)
    assert link in q['capturado']['texto'] and 'lead0' not in json.dumps(q, ensure_ascii=False)
l02 = next(q for q in got if q['contato'] == optout and q['email'] == 2)
token = re.search(r'/u/([^>]+)>', l02['capturado']['headers']['List-Unsubscribe']).group(1)
forged = token[:-4] + ('0000' if not token.endswith('0000') else '1111')
refused(lambda: soc('Ana', 'unsubscribe', token=forged), 404)
refused(lambda: call(A, 'Bia', 'unsubscribe', project='Boreal', token=token), 404)
u = soc('Ana', 'unsubscribe', token=token)
assert u == dict(contato=optout, descadastrado=True, cancelados=3, repetido=False), u
assert soc('Ana', 'unsubscribe', token=token)['repetido'] is True
t2 = soc('Davi', 'tick', sequence=s['id'], dia=20)
assert t2['entregues'] == 7 and t2['fila'] == 0, t2
seq = next(x for x in soc('Davi')['sequences'] if x['id'] == s['id'])
per = {}
for q in seq['queue']:
    if q['estado'].startswith('Entregue'):
        per.setdefault(q['contato'], []).append(q['email'])
assert per == {'L01': [1, 2, 3, 4, 5], optout: [1, 2], 'L03': [1, 2, 3, 4, 5]}, per
assert all(q['estado'] == 'Cancelado' and q['motivo'].startswith('Descadastro') for q in seq['queue'] if q['contato'] == optout and q['email'] > 2)
assert all(q['dia_envio'] <= 2 for q in seq['queue'] if q['contato'] == optout and q.get('dia_envio') is not None)
assert optout in soc('Davi')['suppressed']
s2 = soc('Davi', 'enroll', id=d['id'])
assert optout not in s2['consent'] and {x['id']: x['motivo'] for x in s2['omitidos']}[optout] == 'descadastrado anteriormente'
for q in seq['queue']:
    if q['estado'].startswith('Entregue'):
        open(f"{OUT}/email-{q['contato']}-{q['email']}.txt", 'w').write(json.dumps(q['capturado']['headers'], ensure_ascii=False, indent=1) + '\n\n' + q['capturado']['texto'])
open(f'{OUT}/calendario.md', 'w').write(f['calendario_md'])
print('E-mails: L01, L02 e L03 inscritos; L04 sem consentimento, L05 fora do segmento e L06 com outro gatilho omitidos; dia 2 → 5 entregas na caixa local (TLS, List-Unsubscribe',
      'One-Click); L02 descadastrou pelo token do e-mail 2 (3 envios cancelados; token adulterado e token em Boreal recusados; clique repetido idempotente);',
      'dia 20 → 7 entregas; L02 recebeu só 2 de 5 e ficou na supressão da próxima inscrição')

# 8. Isolamento entre organizações.
bo = call(A, 'Bia', project='Boreal')
assert not any(x['id'] == d['id'] for x in bo['deliveries']) and not any(x['id'] == s['id'] for x in bo['sequences']) and optout not in bo['suppressed']
assert all(x['id'] != rec['id'] for x in bo['refusals'])
refused(lambda: call(A, 'Bia', 'files', project='Boreal', id=d['id']), 404)
print('Boreal não vê entrega, sequência, supressão nem recusas de Aurora')

# 9. Kit suspenso bloqueia o agente.
kit('Ana', 'suspend', type='kit', id=main['kit'], reason='Ensaio 71')
try:
    d2 = soc('Lia', 'pauta')
    refused(lambda: soc('Lia', 'generate', id=d2['id']), 403, 'Kit suspenso')
    refused(lambda: soc('Davi', 'tick', sequence=s2['id'], dia=0), 403, 'Kit suspenso')
finally:
    kit('Ana', 'resume', type='kit', id=main['kit'], reason='Fim do ensaio 71')
print('Kit suspenso bloqueia geração e envio da sequência; retomado')
print('Kit de Social & Conteúdo OK', tag, d['id'], s['id'])
