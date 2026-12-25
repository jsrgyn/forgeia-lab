"""Etapa 122 · disponibilidade em um só lugar: nenhuma comparação de ambiente fora da tabela e todo módulo declarado nela.
Uso: python3 -B tests/ambiente122.py"""
import ast,os,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];API=ROOT/'apps/api';sys.path.insert(0,str(API))
# Tabela, sementes e configuração de partida (porta, cookie, destino do banco e entrada de produção).
START={'ambiente.py','environment32.py','catalog.py','operations33.py','access.py','offline37.py','db.py'}
NAMES={'simulation','staging','production'}
def reads_env(node):
    """ENV, modulo.ENV, os.getenv('FORGEIA_ENV') ou os.environ['FORGEIA_ENV']."""
    return any(isinstance(n,ast.Name) and n.id in ('ENV','env') or isinstance(n,ast.Attribute) and n.attr=='ENV' or isinstance(n,ast.Constant) and n.value=='FORGEIA_ENV' for n in ast.walk(node))
found=[]
for f in [*API.glob('*.py'),*(ROOT/'apps/worker').glob('*.py')]:
    if f.name in START:continue
    for n in ast.walk(ast.parse(f.read_text())):
        if isinstance(n,ast.Compare) and any(reads_env(x) for x in (n.left,*n.comparators)) and any(isinstance(k,ast.Constant) and k.value in NAMES for x in (n.left,*n.comparators) for k in ast.walk(x)):found.append(f'{f.relative_to(ROOT)}:{n.lineno}')
assert not found,('compare com ambiente.py',found)
# Todo módulo do menu e da API está na tabela, e a tabela não tem módulo morto.
import ambiente
areas={re.search(r"^AREA ?= ?'([^']+)'",f.read_text(),re.M)[1] for f in API.glob('*.py') if re.search(r"^AREA ?= ?'",f.read_text(),re.M)}-{'Assistentes MCP','Promoções'}|{'Estrutura','Recuperação'}
menu=re.search(r'^const modules=\{(.*?)\}\s*$',(ROOT/'apps/web/Admin.jsx').read_text(),re.S|re.M)[1]
areas|={a or b for a,b in re.findall(r"(?:'([^']+)'|(\b[A-ZÀ-Ú]\w+)):\w+",menu.split('Evo])),',1)[1])}
assert areas==set(ambiente.MODULES),(areas-set(ambiente.MODULES),set(ambiente.MODULES)-areas)
for k,m in ambiente.MODULES.items():
    assert set(m.envs)<=set(ambiente.ALL) and ambiente.SIM in m.envs and (not m.service or m.service in ambiente.SERVICES),k
    assert m.envs==ambiente.ALL or m.reason and m.needs,(k,'sem motivo ou pré-requisito')
ESSENTIAL='''Estrutura|Pessoas e acesso|Pessoas e agentes|Biblioteca de personas|Skills|Biblioteca|Orquestração|Designer|Conhecimento · RAG|Conhecimento e RAG|Memórias|Memória e provas
Biblioteca editorial|Artefatos e versões|Fábrica ao vivo|Observabilidade de IA|IA · Conexões|Governança e emergência|Recuperação'''.replace('\n','|').split('|')
assert all(ambiente.MODULES[k].envs==ambiente.ALL for k in ESSENTIAL)
# Fora da simulação, operação e campo de ensaio são recusados e somem da tela.
class Refused(Exception):pass
import types
def require(ok,status=403,message=''):
    if not ok:raise Refused(status,message)
sys.modules['catalog']=types.SimpleNamespace(require=require)
def refused(fn):
    try:fn()
    except Refused as e:return e.args
    raise AssertionError('aceitou')
for env in ('staging','production'):
    ambiente.ENV=env
    for area,op in ambiente.TRIALS:assert refused(lambda:ambiente.screen(area,op,{}))[0]==403
    for field in ambiente.FIELDS:assert refused(lambda:ambiente.screen('Pipelines','x',{field:1}))[0]==403
    ambiente.screen('Pipelines','x',dict(clock='',fault=None))
    page=ambiente.clean('Observabilidade de IA',dict(forms=[dict(op='collector',fields=[]),dict(op='trial',fields=[dict(name='fault',type='text'),dict(name='base',type='text',value='coletor local')])]))
    assert [f['op'] for f in page['forms']]==['trial'] and page['forms'][0]['fields']==[dict(name='base',type='text',value='')]
    shut=ambiente.modules();assert 'Kit de Marketing' in shut and all(d['reason'] and d['needs'] for d in shut.values())
    code,text=refused(lambda:ambiente.gate('Kit de Marketing'));assert code==409 and 'só existe na simulação' in text
ambiente.ENV='simulation';ambiente.up=lambda s:True;assert ambiente.modules()=={}
print(f'ambiente122 OK · {len(areas)} módulos declarados, {len(ambiente.TRIALS)} operações de ensaio')
