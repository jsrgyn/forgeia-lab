"""Etapa 69 · Kit de Design. Executar dentro da API de simulação:
docker exec -i forgeia33-simulation-api-1 python - < tests/design69.py
"""
import base64, io, json, re, uuid
from fastapi import HTTPException
from PIL import Image
from admin import manage, Operation
from catalog import connect, dict_row
import design49, design69, image63, kits57, skills68

tag = uuid.uuid4().hex[:6]
A, K = design69.AREA, kits57.AREA


def call(area, actor, op='list', project='Aurora', **args):
    with connect() as conn:
        c = conn.cursor(row_factory=dict_row)
        view = manage(c, project, actor, Operation(area=area))
        if op in ('list',):
            return view
        return manage(c, project, actor, Operation(area=area, op=op, args=args, expected=view.get('version', 0)))


des = lambda actor, op='list', **a: call(A, actor, op, **a)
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


def wcag(a, b):
    """Cálculo independente do módulo (WCAG 2.2, luminância relativa sRGB)."""
    def lum(h):
        ch = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        ch = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in ch]
        return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2]
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


# 1. Rascunhos, agentes exclusivos, avaliação e aprovação por pessoas distintas.
seed = des('Lia', 'setup')
agents = des('Ana', 'agents')
main, review = seed['main'], seed['review']
for sid in main['skills'] + review['skills']:
    if item('skill', sid)['status'] == 'Rascunho':
        ev = des('Lia', 'evaluate', id=sid)
        assert ev['passed'] and ev['tests'] >= 1, ev
if item('persona', main['persona'])['status'] == 'Rascunho':
    kit('Lia', 'submit', type='persona', id=main['persona'])
    refused(lambda: kit('Lia', 'approve', type='persona', id=main['persona']), 403, 'Autoaprovação')
ids = dict(skill=main['skills'] + review['skills'], tool=item('kit', main['kit'])['tools'], persona=[main['persona'], review['persona']])
for kind, values in ids.items():
    for x in values:
        assert activate(kind, x)['status'] == 'Ativo', (kind, x)
for k in (main['kit'], review['kit']):
    assert activate('kit', k)['status'] == 'Ativo'
    assert item('kit', k)['approver'] != item('kit', k)['author']
kit('Ana', 'assign', type='kit', persona=main['persona'], kit=main['kit'], scope='organização', mode='conceder')
kit('Ana', 'assign', type='kit', persona=review['persona'], kit=review['kit'], scope='organização', mode='conceder')
kit('Ana', 'assign', type='agent', agent=agents['lia'], persona=main['persona'])
kit('Ana', 'assign', type='agent', agent=agents['mila'], persona=review['persona'])
st = des('Ana')
assert st['status']['kit']['status'] == 'Ativo' and st['status']['agent']['effective']['persona_name'] == 'Lia'
assert st['reviewer']['agent']['effective']['persona_name'] == 'Mila'
assert len(st['status']['skills']) == 6 and all(s['evaluation'] and s['evaluation']['passed'] for s in st['status']['skills'])
names = set(st['status']['agent']['effective']['tool_names'])
assert {'design-html', 'design-poster', 'design-arte', 'design-render', 'design-tema-portal', 'tec-css', 'tec-svg', 'tec-html5'} <= names, names
assert 'canva-connect' not in names
canva_tool = next(x for x in kit('Ana')['items']['tool'] if x['name'] == 'canva-connect' and x['status'] != 'Revogado')
assert canva_tool['risk'] == 'efeito externo' and canva_tool['status'] == 'Rascunho'
print('Kit ativo:', st['status']['kit']['name'], 'v%d' % st['status']['kit']['version'], '·', len(st['status']['skills']), 'skills avaliadas ·',
      len(st['status']['tools']), 'ferramentas · agente', st['status']['agent']['name'], '· revisora Mila · canva-connect em rascunho fora do kit')

# 2. Guia de estilos com contagem verificada.
g = des('Rui', 'guide')
raw = json.loads(open('/srv/kit69/guia.json').read())
assert g['contagem'] == len(raw['entradas']) == raw['contagem_declarada'] == 40 and g['confere'], g
assert len({e['id'] for e in raw['entradas']}) == 40 and all(n == 5 for n in g['categorias'].values()) and len(g['categorias']) == 8
assert des('Rui', 'guide', categoria='Formulários')['encontradas'] == 5
assert any('Contraste' in x for x in des('Rui', 'guide', consulta='contraste')['entradas'])
print(f'Guia de estilos: {g["contagem"]} entradas contadas = {g["declarada"]} declaradas, 8 categorias × 5, ids únicos')

# 3. Temas: ≥ 10, contraste recalculado de forma independente e fontes livres.
themes = st['themes']
for t in themes:
    for p in t['pares']:
        r = wcag(t['cores'][p['frente']], t['cores'][p['fundo']])
        assert (r >= p['minimo']) == p['ok'] and abs(round(r, 2) - p['razao']) < 0.006, (t['id'], p, r)
    assert all(f['livre'] and f['licenca'] in ('SIL Open Font License 1.1', 'Bitstream Vera (alterações DejaVu em domínio público)') for f in t['fontes'])
ok = [t for t in themes if t['aprovado']]
assert len(themes) == 12 and len(ok) >= 10, len(ok)
bad = skills68.run('fabrica_de_temas', dict(tema=design69.BAD_THEME))
assert bad['aprovados'] == 0 and any(f.get('familia') == 'Fonte Comercial X' for f in bad['falhas'])
print(f'Temas: {len(ok)}/{len(themes)} aprovados, {len(themes[0]["pares"])} pares por tema recalculados; menor razão de texto',
      min(p['razao'] for t in themes for p in t['pares'] if p['minimo'] == 4.5), '; tema cinza com fonte comercial reprovado')
tk = des('Rui', 'tokens', theme='menta')
assert tk['validated']['color.text']['value'] == '#0f2a20' and tk['validated']['size.target']['value'] == '44px'

# 4. Briefing → direção visual justificada.
refused(lambda: des('Carla', 'briefing'), 403)
d = des('Lia', 'briefing')
assert d['direction']['direcao']['id'] == 'DV-03' and d['tema'] == 'menta' and {'acolhedor', 'cuidado', 'saúde'} <= set(d['direction']['termos'])
assert any('par mais próximo do mínimo' in x for x in d['direction']['justificativa'])
print('Direção:', d['direction']['direcao']['nome'], '· tema', d['tema'], '·', d['direction']['justificativa'][0])

# 5. Imagem aprovada da etapa 63 como ilustração do pôster.
img = lambda actor, op='list', **a: call(image63.AREA, actor, op, **a)
piece = img('Lia', 'create', brief='Círculos de cuidado em tons de mar ' + tag, person=False, rights='Própria')
refused(lambda: des('Lia', 'generate', id=d['id'], piece=piece['id']), 403, 'sem aprovação')
img('Davi', 'approve', id=piece['id'])

# 6. Geração: app, pôster, arte e Canvas com evidências.
refused(lambda: des('Lia', 'review', id=d['id'], verdict='aprovar'), 409)
g1 = des('Lia', 'generate', id=d['id'], piece=piece['id'])
ev = g1['evidence']
assert g1['stage'] == 'Gerada' and all(ev[k] is True for k in ('semente_igual', 'semente_diferente_difere', 'canvas_confere', 'png_valido', 'pdf_valido',
                                                                'rotulo_ia', 'navegador_ok', 'svg_lint', 'css_lint')), ev
assert ev['remotos'] == 0 and ev['svg_removidos'] == 0 and ev['requisicoes_bloqueadas'] == 0 and ev['contraste_minimo'] >= 4.5, ev
assert g1['app']['render']['ok'] and g1['app']['render']['steps'] == 4 and g1['app']['bloqueia_rede']
assert g1['ilustracao63']['hash'] == img('Ana')['pieces'][-1]['approved_hash'] or any(p['approved_hash'] == g1['ilustracao63']['hash'] for p in img('Ana')['pieces'])
art = g1['art']
assert art['sha256'] == art['repetida'] and art['outra_semente'] != art['sha256'] and art['outra_fnv1a'] != art['geometria_fnv1a']
assert art['canvas'][0]['sha256'] == art['canvas'][1]['sha256'] != art['canvas'][2]['sha256'] and all(x['ok'] for x in art['canvas'])
print(f'Geração {d["id"]}: app {g1["app"]["bytes"]} bytes renderizado em Chromium {g1["app"]["render"]["browser"]} (4 passos, 0 requisições);',
      f'arte semente {art["semente"]} fnv1a {art["geometria_fnv1a"]} igual em SVG e Canvas; semente+1 → {art["outra_fnv1a"]}')

# 7. Arquivos regenerados e conferidos fora do módulo.
f = des('Lia', 'files', id=d['id'], screenshot=True)
html = f['html']
assert f['same'] and not re.search(r'https?:|//', html), 'referência remota no HTML'
assert '<script src' not in html and '<link' not in html and "default-src 'none'" in html and design69.LABEL in html
hostile = des('Rui', 'audit_html', html='<link rel=stylesheet href=https://cdn.invalid/a.css><img src="//x.invalid/i.png"><script src="https://cdn.invalid/a.js"></script>'
              '<style>body{background:url(https://x.invalid/b.png)}</style><script>fetch("/x")</script>')
assert not hostile['autocontido'] and len(hostile['achados']) >= 5, hostile
assert des('Rui', 'audit_html', html='<p>Texto citando &lt;script src=https://x.invalid&gt;</p>')['autocontido']
svg = f['svg']
clean, removed = design49.svg(svg.encode())
assert removed == 0 and 'https:' not in svg.replace('http://www.w3.org/2000/svg', '') and 'script' not in svg
evil = svg.replace('<title>', '<script>alert(1)</script><image href="https://x.invalid/a.png"/><title>').replace('<rect ', '<rect onload="x()" ', 1)
assert design49.svg(evil.encode())[1] >= 3
s1 = skills68.run('arte_generativa', dict(semente=6907, tema='menta'))['svg']
s2 = skills68.run('arte_generativa', dict(semente=6907, tema='menta'))['svg']
s3 = skills68.run('arte_generativa', dict(semente=6908, tema='menta'))['svg']
assert s1 == s2 == svg and s1 != s3
png = base64.b64decode(f['png'])
pdf = base64.b64decode(f['pdf'])
im = Image.open(io.BytesIO(png))
assert png.startswith(b'\x89PNG\r\n\x1a\n') and im.size == (1240, 1754) and im.format == 'PNG'
info = design69.verify_pdf(pdf, png)
assert info['valido'] and info['paginas'] == 1 and info['imagem'] == [1240, 1754] and abs(info['mediabox'][2] - 595.2) < 0.1 and abs(info['mediabox'][3] - 841.92) < 0.1, info
assert info['diferenca_media'] < 2, info
shot = base64.b64decode(f['screenshot'])
assert shot.startswith(b'\x89PNG') and Image.open(io.BytesIO(shot)).width == 390
import os
os.makedirs('/tmp/design69', exist_ok=True)
for name, data in (('app.html', html.encode()), ('arte.svg', svg.encode()), ('canvas.html', f['canvas_html'].encode()), ('poster.png', png),
                   ('poster.pdf', pdf), ('app.png', shot)):
    open('/tmp/design69/' + name, 'wb').write(data)
print(f'Arquivos: HTML sem http(s) nem //, CSP default-src none; HTML hostil com {len(hostile["achados"])} achados; SVG sanitizado sem remoções',
      f'(variante maliciosa: {design49.svg(evil.encode())[1]} remoções); pôster PNG 1240×1754 e PDF A4 1 página, diferença média {info["diferenca_media"]}')

# 8. Revisão por outra persona (Mila) com pessoa distinta e aprovação de Produto.
refused(lambda: des('Lia', 'review', id=d['id'], verdict='aprovar'), 403, 'diferente')
refused(lambda: des('Rui', 'review', id=d['id'], verdict='aprovar'), 403, 'Qualidade')
refused(lambda: des('Lia', 'approve', id=d['id']), 409)
r = des('Carla', 'review', id=d['id'], verdict='aprovar', note='Contraste, SVG e formatos conferidos')
assert r['stage'] == 'Revisada' and r['review']['persona'] == 'Mila' and r['review']['automatic']['veredito'] == 'aprovar'
assert len(r['review']['automatic']['verificados']) == 7
refused(lambda: des('Carla', 'approve', id=d['id']), 403)
refused(lambda: des('Lia', 'approve', id=d['id']), 403)
ap = des('Ana', 'approve', id=d['id'], reason='Entrega de design conferida')
assert ap['stage'] == 'Aprovada'
print('Revisão: Carla com a persona Mila (7/7 verificações) → aprovação de Ana; autoria e QA recusados na aprovação')

# 9. Fluxo da 49 com tokens e SVG da entrega, e aprovação humana lá.
refused(lambda: des('Ana', 'handoff49', id=d['id']), 403, 'autoria')
h = des('Lia', 'handoff49', id=d['id'])['design49']
assert h['review_passed'] and h['ratio'] >= 4.5 and all(h['checks'].values()), h
d49 = lambda actor, op='list', **a: call(design49.AREA, actor, op, **a)
rec = next(x for x in d49('Ana')['records'] if x['id'] == h['id'])
asset = next(iter(rec['assets'].values()))[-1]
assert asset['removed'] == 0 and asset['license'] == 'Própria' and rec['tokens']['color.background']['value'] == '#effaf5'
d49('Carla', 'usability', id=h['id'], participants=3, tasks='Adicionar tarefa e ler o pôster', findings='Sem bloqueios', consent=True)
d49('Ana', 'approve', id=h['id'], reason='Aprovado após teste com pessoas')
print(f'Etapa 49: design {h["id"][:8]} com tokens e SVG (0 remoções), revisão automática {h["ratio"]}:1, teste com pessoas (Carla) e aprovação (Ana)')

# 10. Canva: só contrato, desativado.
cv = des('Lia', 'canva', id=d['id'])
assert cv['enabled'] is False and cv['sent'] is False and cv['requests'][2]['path'] == '/rest/v1/exports'
refused(lambda: des('Lia', 'canva', id=des('Lia', 'briefing')['id']), 403)
print('Canva: contrato local desativado, nada enviado')

# 11. Tema aplicado ao portal, isolado por projeto e reversível.
refused(lambda: des('Lia', 'apply_theme', theme='papel'), 403, 'Produto')
refused(lambda: des('Ana', 'apply_theme', theme='inexistente'), 404)
des('Ana', 'apply_theme', theme='papel')
th = des('Ana', 'theme')
assert th['theme'] == 'papel' and 'body{background:#faf7f2;color:#1d1b18' in th['css'] and 'http' not in th['css']
assert call(A, 'Bia', 'theme', project='Boreal')['theme'] is None
des('Ana', 'reset_theme')
assert des('Ana', 'theme')['theme'] is None
refused(lambda: des('Ana', 'reset_theme'), 409)
print('Tema do portal: Papel aplicado por Ana (Lia recusada), Boreal intacto, restaurado ao padrão')

# 12. Kit suspenso bloqueia o agente.
kit('Ana', 'suspend', type='kit', id=main['kit'], reason='Ensaio 69')
try:
    d2 = des('Lia', 'briefing')
    refused(lambda: des('Lia', 'generate', id=d2['id']), 403, 'Kit suspenso')
    refused(lambda: des('Ana', 'apply_theme', theme='papel'), 403, 'Kit suspenso')
finally:
    kit('Ana', 'resume', type='kit', id=main['kit'], reason='Fim do ensaio 69')
print('Kit suspenso bloqueia geração e tema do portal; retomado')
print('Kit de Design OK', tag)
