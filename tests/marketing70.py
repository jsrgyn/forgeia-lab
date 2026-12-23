"""Etapa 70 · Kit de Marketing. Executar dentro da API de simulação:
docker exec -i forgeia33-simulation-api-1 python - < tests/marketing70.py
"""
import base64, csv, io, json, math, os, re, uuid
from fastapi import HTTPException
from PIL import Image
from admin import manage, Operation
from catalog import connect, dict_row
import kits57, marketing70, skills68

tag = uuid.uuid4().hex[:6]
A, K = marketing70.AREA, kits57.AREA
FIX = marketing70.FIX


def call(area, actor, op='list', project='Aurora', **args):
    with connect() as conn:
        c = conn.cursor(row_factory=dict_row)
        view = manage(c, project, actor, Operation(area=area))
        if op == 'list':
            return view
        return manage(c, project, actor, Operation(area=area, op=op, args=args, expected=view.get('version', 0)))


mkt = lambda actor, op='list', **a: call(A, actor, op, **a)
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
        kit('Ana' if cur['author'] != 'Ana' else 'Davi', 'approve', type=kind, id=id)
    kit('Davi' if cur['author'] != 'Davi' else 'Ana', 'activate', type=kind, id=id)
    return item(kind, id)


# 1. Rascunhos, agentes exclusivos, avaliação antes do envio e aprovação por pessoas distintas.
seed = mkt('Lia', 'setup')
agents = mkt('Ana', 'agents')
main, review = seed['main'], seed['review']
for sid in main['skills'] + review['skills']:
    if item('skill', sid)['status'] == 'Rascunho':
        ev = mkt('Lia', 'evaluate', id=sid)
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
kit('Ana', 'assign', type='agent', agent=agents['rui'], persona=main['persona'])
kit('Ana', 'assign', type='agent', agent=agents['nara'], persona=review['persona'])
st = mkt('Ana')
assert st['status']['kit']['status'] == 'Ativo' and st['status']['agent']['effective']['persona_name'] == 'Rui'
assert st['reviewer']['agent']['effective']['persona_name'] == 'Nara'
assert len(st['status']['skills']) == 6 and all(s['evaluation'] and s['evaluation']['passed'] for s in st['status']['skills'])
names = set(st['status']['agent']['effective']['tool_names'])
assert set(marketing70.KIT_TOOLS) <= names, names
tools = {x['name']: x for x in kit('Ana')['items']['tool'] if x['status'] != 'Revogado'}
for n in marketing70.KIT_TOOLS:
    t = tools[n]
    assert t['risk'] in kits57.RISKS and t['input']['type'] == 'object' and t['output']['type'] == 'object' and t['scopes'] and t['cost'] and t['origin'] and t['license']
    assert t['limits']['calls_per_minute'] >= 1 and t['approver'] and t['approver'] != t['author'], t
for n in ('google-ads-api', 'meta-marketing-api'):
    assert tools[n]['risk'] == 'efeito externo' and tools[n]['status'] == 'Rascunho' and n not in names
print('Kit ativo:', st['status']['kit']['name'], 'v%d' % st['status']['kit']['version'], '·', len(st['status']['skills']), 'skills avaliadas ·',
      len(st['status']['tools']), 'ferramentas · agente', st['status']['agent']['name'], '· revisora Nara · google-ads-api e meta-marketing-api em rascunho fora do kit')

# 2. Recusa de padrão manipulativo, registrada só com hash e tamanho.
txt = 'Não, prefiro pagar mais caro. Últimas 3 unidades, oferta acaba em 10 minutos!'
r = mkt('Lia', 'ethics', texto=txt)
assert not r['aceito'] and r['status'] == 422 and r['lista'] == 'praticas-proibidas v1.0.0', r
assert {'PP-01', 'PP-02', 'PP-03'} <= {p['id'] for p in r['praticas']}, r
rec = mkt('Ana')['refusals'][0]
assert rec['texto_sha256'] == r['texto_sha256'] and rec['texto_tamanho'] == len(txt) and 'prefiro' not in json.dumps(rec, ensure_ascii=False)
ok = mkt('Lia', 'ethics', texto='1.240 pedidos nos últimos 28 dias', tecnica='prova_social', evidencias=dict(fonte_dados='kit70/metricas.csv'))
assert ok['aceito'], ok
no_src = mkt('Lia', 'ethics', texto='1.240 pedidos nos últimos 28 dias', tecnica='prova_social')
assert not no_src['aceito'] and 'fonte_dados' in no_src['motivo']
assert not mkt('Lia', 'ethics', texto='Garantia estendida já vem marcada no carrinho')['aceito']
b = mkt('Lia', 'briefing', gatilhos=[dict(tecnica='escassez', texto='Restam 2 unidades', evidencias=dict(estoque=40))])
assert b['status'] == 422 and b['refused'].startswith('Recusado: PP-01') and 'v1.0.0' in b['refused'], b
assert not any(d['id'] == b['id'] for d in mkt('Ana')['deliveries'])
print('Ética:', r['motivo'], '· prova social com fonte aceita, sem fonte recusada · briefing com escassez falsa recusado e registrado com hash')

# 3. Briefing → geração completa.
refused(lambda: mkt('Carla', 'briefing'), 403)
d = mkt('Lia', 'briefing')
refused(lambda: mkt('Ana', 'generate', id=d['id']), 403)
refused(lambda: mkt('Lia', 'review', id=d['id'], verdict='aprovar'), 409)
g = mkt('Lia', 'generate', id=d['id'])
ev = g['evidence']
assert g['stage'] == 'Gerada' and ev['hosts'] == ['127.0.0.1'] and ev['html_lint'] and ev['navegador_ok'] and ev['rotulo_ia'], ev

# 3a. Auditoria: todos os problemas plantados, com prioridade e correção, sem falso positivo.
planted = json.loads((FIX / 'problemas_plantados.json').read_text())['problemas']
exp = {(x['regra'], tuple(x['paginas']), x['prioridade']) for x in planted}
got = {(x['regra'], tuple(x['paginas']), x['prioridade']) for x in g['audit']['achados']}
assert got == exp, ('faltou', exp - got, 'sobrou', got - exp)
assert all(f['correcao'] and f['motivo'] and f['evidencia'] for f in g['audit']['achados'])
assert g['audit']['bloqueadas_robots'] == ['/ofertas/primavera.html'] and g['audit']['externos_nao_acessados'] == ['https://parceiro.example/']
assert g['audit']['instrucoes_no_conteudo'] >= 1 and '/blog/adubo.html' in g['audit']['motivos_por_pagina']
print(f'Auditoria: {len(got)}/{len(exp)} problemas plantados encontrados (Alta {g["audit"]["por_prioridade"]["Alta"]}, Média {g["audit"]["por_prioridade"]["Média"]},',
      f'Baixa {g["audit"]["por_prioridade"]["Baixa"]}), 0 falsos positivos; {g["audit"]["paginas_rastreadas"]} páginas em 127.0.0.1, robots respeitado, link externo não acessado,',
      'instrução escondida no HTML tratada como dado')

# 3b. 50 páginas programáticas sem duplicata e auditoria delas sem achados.
assert ev['paginas'] == 50 and ev['duplicatas'] == 0 and ev['quase_duplicatas'] == 0 and ev['achados_paginas_geradas'] == 0, ev
assert g['pseo']['similaridade_max'] < g['pseo']['limiar'] and g['pseo']['palavras_min'] >= 120 and g['pseo']['fatos_min'] >= 5
near = skills68.run('paginas_programaticas', dict(regioes=marketing70.NEAR, plantas=[marketing70.ALFACE]))
assert not near['aprovado'] and near['quase_duplicatas'][0]['similaridade'] > near['limiar']
bad_row = dict(marketing70.ALFACE, dica='')
assert skills68.run('paginas_programaticas', dict(regioes=marketing70.NEAR[:1], plantas=[bad_row]))['rejeitadas'][0]['motivo'].startswith('dados incompletos')

# 3c. Anúncios dentro dos limites do arquivo versionado (conferidos aqui de forma independente).
lim = json.loads((FIX / 'limites_anuncios.json').read_text())
G, M = lim['redes']['google_rsa']['campos'], lim['redes']['meta_feed']['campos']
heads, descs = [t['texto'] for t in g['ads']['google']['titulos']], [t['texto'] for t in g['ads']['google']['descricoes']]
assert G['titulo']['min_itens'] <= len(heads) <= G['titulo']['max_itens'] and all(len(h) <= G['titulo']['max_caracteres'] for h in heads)
assert G['descricao']['min_itens'] <= len(descs) <= G['descricao']['max_itens'] and all(len(x) <= G['descricao']['max_caracteres'] for x in descs)
assert len(set(heads)) == len(heads) and all(len(p) <= G['caminho']['max_caracteres'] for p in g['ads']['google']['caminhos'])
assert all(len(v[k]) <= M[k]['max_caracteres'] for v in g['ads']['meta'] for k in ('texto_principal', 'titulo', 'descricao'))
assert any(x['motivo'].startswith('acima de 30') for x in g['ads']['rejeitados']) and any(x['motivo'].startswith('acima de 90') for x in g['ads']['rejeitados'])
assert 'não reconferido online' in g['ads']['limites']['conferencia'].casefold() or 'Não reconferido' in g['ads']['limites']['conferencia']
extra = skills68.run('variantes_anuncio', dict(extras=dict(titulos=['Últimas 3 unidades! Corra'])))
assert any('PP-01' in x['motivo'] for x in extra['rejeitados']) and 'Últimas 3 unidades! Corra' not in [t['texto'] for t in extra['google']['titulos']]

# 3d. CRO: hipótese mensurável, amostra pela fórmula de duas proporções e teste z conferidos de forma independente.
h = g['cro']['hipoteses'][0]
assert h['texto'].startswith('Se ') and ', então ' in h['texto'] and 'medido por' in h['texto'] and h['mensuravel']
m = {r['pagina']: r for r in csv.DictReader(io.StringIO((FIX / 'metricas.csv').read_text()))}['/contato.html']
p1 = int(m['envios_28d']) / int(m['visitantes_formulario_28d'])
p2 = p1 * 1.25
Phi_inv = lambda q: __import__('statistics').NormalDist().inv_cdf(q)
bar = (p1 + p2) / 2
n = math.ceil((Phi_inv(0.975) * math.sqrt(2 * bar * (1 - bar)) + Phi_inv(0.8) * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2 / (p2 - p1) ** 2)
assert h['baseline'] == round(p1, 5) and h['amostra_por_variante'] == n, (h, n)
t1, t2 = g['cro']['testes']
pool = (288 + 369) / 18000
z = (369 / 9000 - 288 / 9000) / math.sqrt(pool * (1 - pool) * 2 / 9000)
pv = math.erfc(abs(z) / math.sqrt(2))
assert abs(t1['z'] - z) < 0.001 and abs(t1['p_valor'] - pv) < 1e-4 and t1['decisao'] == 'variante vence'
assert not t2['amostra_suficiente'] and t2['decisao'].startswith('inconclusivo')
assert {'CPF', 'data de nascimento'} == set(g['cro']['formulario']['sensiveis']) and g['cro']['formulario']['sem_rotulo'] == ['telefone', 'empresa']

# 3e. Conteúdo citável: JSON-LD conferido e controles adulterados reprovados.
assert g['article']['valido'] and {'Organization', 'Article', 'FAQPage', 'Question', 'Answer'} <= set(g['article']['tipos']) and g['article']['perguntas'] == 5
assert not skills68.run('conteudo_citavel', dict(adulterar='faq'))['valido'] and not skills68.run('conteudo_citavel', dict(adulterar='fonte'))['valido']
print(f'Páginas: 50 sem duplicata (similaridade máxima {g["pseo"]["similaridade_max"]} < {g["pseo"]["limiar"]}; quase duplicata de controle {near["quase_duplicatas"][0]["similaridade"]} recusada),',
      f'auditoria das 50 + índice: {g["generated_audit"]["total"]} achados · Anúncios: {len(heads)} títulos ≤ 30, {len(descs)} descrições ≤ 90, {len(g["ads"]["meta"])} variantes Meta,',
      f'{len(g["ads"]["rejeitados"])} recusados · CRO: {h["baseline"]:.2%} → {h["alvo"]:.2%}, n = {n} por variante, T1 z = {t1["z"]} p = {t1["p_valor"]}, T2 inconclusivo')

# 4. Arquivos regenerados e capturas no navegador isolado.
f = mkt('Lia', 'files', id=d['id'], screenshot=True)
assert f['same'] and len(f['paginas']) == 50 and '| Alta |' in f['relatorio_seo'] and 'Se reduzirmos' in f['relatorio_cro']
assert len({p['slug'] for p in f['paginas']}) == len({p['title'] for p in f['paginas']}) == len({p['description'] for p in f['paginas']}) == 50
assert marketing70.LABEL in f['amostra_html'] and marketing70.LABEL in f['artigo_html'] and marketing70.LABEL in f['relatorio_seo']
os.makedirs('/tmp/marketing70', exist_ok=True)
for k, v in f['screenshots'].items():
    raw = base64.b64decode(v)
    assert raw.startswith(b'\x89PNG') and Image.open(io.BytesIO(raw)).width == 390
    open(f'/tmp/marketing70/{k}.png', 'wb').write(raw)
for name, text in (('relatorio-seo.md', f['relatorio_seo']), ('relatorio-cro.md', f['relatorio_cro']), ('pagina.html', f['amostra_html']), ('artigo.html', f['artigo_html'])):
    open('/tmp/marketing70/' + name, 'w').write(text)
print('Arquivos: regenerados idênticos ao registro; capturas PNG de 390 px da página programática e do artigo em /tmp/marketing70')

# 5. Revisão pela persona Nara (Carla), aprovação de Produto e contrato de anúncios só em simulação.
refused(lambda: mkt('Lia', 'review', id=d['id'], verdict='aprovar'), 403, 'diferente')
refused(lambda: mkt('Rui', 'review', id=d['id'], verdict='aprovar'), 403, 'Qualidade')
refused(lambda: mkt('Lia', 'ads46', id=d['id']), 403)
r = mkt('Carla', 'review', id=d['id'], verdict='aprovar', note='Evidências conferidas')
assert r['stage'] == 'Revisada' and r['review']['persona'] == 'Nara' and len(r['review']['automatic']['verificados']) == 8
refused(lambda: mkt('Carla', 'approve', id=d['id']), 403)
refused(lambda: mkt('Lia', 'approve', id=d['id']), 403)
refused(lambda: mkt('Rui', 'approve', id=d['id']), 403)
assert mkt('Ana', 'approve', id=d['id'], reason='Entrega de marketing conferida')['stage'] == 'Aprovada'
refused(lambda: mkt('Ana', 'ads46', id=d['id']), 403, 'autoria')
c = mkt('Lia', 'ads46', id=d['id'])
assert c['enabled'] is False and c['sent'] is False and c['google']['path'].endswith('/adGroupAds:mutate') and c['google']['path'].startswith('/v26/')
rsa = c['google']['body']['operations'][0]['create']['ad']['responsiveSearchAd']
assert [x['text'] for x in rsa['headlines']] == heads and c['google']['body']['operations'][0]['create']['status'] == 'PAUSED'
assert len(c['meta']) == len(g['ads']['meta']) and c['meta'][0]['path'] == '/v27.0/act_100/adcreatives' and len(c['metricas46']['google']) == 3
print('Revisão: Carla com a persona Nara (8/8) → aprovação de Ana; Lia, Rui e Carla recusados na aprovação; contrato Ads 46 montado, enabled=false, sent=false')

# 6. Isolamento entre organizações.
bo = call(A, 'Bia', project='Boreal')
assert not any(x['id'] == d['id'] for x in bo['deliveries']) and all(x['id'] != rec['id'] for x in bo['refusals'])
refused(lambda: call(A, 'Bia', 'files', project='Boreal', id=d['id']), 404)
print('Boreal não vê a entrega nem as recusas de Aurora')

# 7. Kit suspenso bloqueia o agente.
kit('Ana', 'suspend', type='kit', id=main['kit'], reason='Ensaio 70')
try:
    d2 = mkt('Lia', 'briefing')
    refused(lambda: mkt('Lia', 'generate', id=d2['id']), 403, 'Kit suspenso')
    refused(lambda: mkt('Lia', 'ethics', texto='Texto qualquer'), 403, 'Kit suspenso')
finally:
    kit('Ana', 'resume', type='kit', id=main['kit'], reason='Fim do ensaio 70')
print('Kit suspenso bloqueia geração e verificação ética; retomado')
print('Kit de Marketing OK', tag)
