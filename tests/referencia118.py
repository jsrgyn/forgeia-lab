"""Gera docs/manuais/referencia-operacoes.md a partir das telas que o servidor entrega a cada função.
O botão que alterna entre Ativar e Desativar entra com os dois nomes, seja qual for o estado no momento.
Uso: python3 -B tests/referencia118.py [--conferir]   (depois de `. ./engine.sh`, com a simulação no ar)"""
import json,os,re,subprocess,sys
from pathlib import Path
root=Path('/Volumes/Dados/johnathansilvaresende/projetos/my/forgeia-lab');out=root/'docs/manuais/referencia-operacoes.md'
if Path.cwd()!=root or os.getenv('DOCKER_CONTEXT')!='colima-forgeia-lab':raise SystemExit('Use . ./engine.sh na raiz exclusiva')
INSIDE='''
import importlib,json,re,backlog,evo
from fastapi import HTTPException
def walk(v):
    if isinstance(v,dict):
        if 'op' in v and 'title' in v:yield v
        for k in v.values():yield from walk(k)
    elif isinstance(v,list):
        for k in v:yield from walk(k)
clean=lambda t:re.sub(r'\\b(?=[a-z0-9]*[0-9])(?=[a-z0-9]*[a-f])[a-f0-9]{5,12}\\b','…',str(t))
def hint(k):
    O=k.get('options') or [];v=k.get('value')
    if O and all(isinstance(o,str) for o in O) and len(O)<=10 and not any(re.search(r'[a-f0-9]{5}|[0-9]{3}',o) or ' · ' in o for o in O):return ' / '.join(O)
    if k.get('type')=='checkbox':return 'marcar'
    if O:return 'lista'
    if isinstance(v,(int,float)) and not isinstance(v,bool) or isinstance(v,str) and v and len(v)<25 and '\\n' not in v and not re.search(r'[a-f0-9]{8}',v):return 'padrão '+str(v)
    return {'date':'data','textfile':'arquivo','file':'arquivo'}.get(k.get('type'),'')
with evo.connect() as db:
    backlog.context(db.cursor(row_factory=evo.dict_row),'Aurora','Ana');JOBS=dict(evo.access.jobs('Aurora'))
res={}
for area,mod in evo.MODULES.items():
    m=importlib.import_module(mod);ops={};sections=[];who=[];doc=(m.__doc__ or '').strip().splitlines()
    for person,job in JOBS.items():
        if person=='Agente':continue
        try:v=evo.call('Aurora',person,area)
        except HTTPException:continue
        if 'sections' not in v:break   # Biblioteca SQL tem tela e guia próprios
        who.append(job)
        for s in v['sections']:
            if clean(s['title']) not in sections:sections.append(clean(s['title']))
        for f in walk(v['sections']):
            if f['title'][:1].islower():continue   # nome de item, não de botão
            o=ops.setdefault(f['op'],dict(title='Ativar / Desativar' if f['op']=='switch' and f['title'] in ('Ativar','Desativar') else clean(f['title']),jobs=[],fields=[],confirm=bool(f.get('confirm'))));job in o['jobs'] or o['jobs'].append(job)
            for k in f.get('fields',[]):
                if k['name'] not in [q[0] for q in o['fields']]:o['fields'].append([k['name'],clean(k.get('label') or k['name']),k.get('type','text'),bool(k.get('optional')),hint(k)])
    if who:res[area]=dict(module=mod,doc=doc[0] if doc else '',intro=v.get('intro',''),who=who,sections=sections,ops=ops,reads=list(getattr(m,'READS',())),every=sorted(m.OPS))
print(json.dumps(res,ensure_ascii=False))
'''
r=subprocess.run(['docker','exec','-i','forgeia33-simulation-api-1','python','-Bu','-'],input=INSIDE,capture_output=True,text=True,timeout=170)
if r.returncode:raise SystemExit(r.stderr[-1500:])
data=json.loads(r.stdout.strip().splitlines()[-1]);jobs=['Autoria','Produto','Engenharia','QA','Operações'];cell=lambda t:str(t).replace('|','\\|').replace('\n',' ')
L=['# Referência de operações','','Módulos com formulários descritos pelo servidor. As outras telas têm os campos no próprio guia.','','Gerada a partir do que o servidor mostra a cada função na simulação. Refaça com `. ./engine.sh; python3 -B tests/referencia118.py`; não edite à mão.','',
 'Abra pelo menu lateral ou digite o nome do módulo na busca do topo. Na simulação, a fábrica Aurora tem Lia (Autoria), Ana (Produto), Rui (Engenharia), Carla (QA) e Davi (Operações).','',
 'Campo com asterisco é obrigatório. "Consulta" não grava. A lista de quem vê a operação é a da tela; o servidor confere a permissão de novo ao executar. Algumas só aparecem quando existe um item na situação certa. Entre parênteses estão as opções ou o valor que já vem preenchido.','']
for a,d in data.items():
    L+=[f'## {a}','',d['intro'] or re.sub(r'^Etapas? [\d e–-]+ · ','',d['doc']),'','Seções: '+', '.join(re.sub(r' · \d+$','',s) for s in d['sections'])+'.','','| Operação | Quem vê | Campos | Efeito |','|---|---|---|---|']
    for k,o in d['ops'].items():
        who='todos' if set(o['jobs'])==set(jobs) else ', '.join(j for j in jobs if j in o['jobs']);F='<br>'.join(dict.fromkeys(l+('' if opt else '*')+(f' ({h})' if h else '') for _,l,_,opt,h in o['fields'])) or '—';L.append(f"| {cell(o['title'])} | {who} | {cell(F)} | {'consulta' if k in d['reads'] else 'grava, pede confirmação' if o['confirm'] else 'grava'} |")
    miss=[k for k in d['every'] if k not in d['ops']]
    if miss:L+=['','Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: '+', '.join(f'`{k}`' for k in miss)+'.']
    L.append('')
text='\n'.join(L)
if '--conferir' in sys.argv:
    have=out.read_text();part=lambda a:have.split(f'## {a}\n',1)[-1].split('\n## ',1)[0];gone=[a for a in data if f'## {a}\n' not in have];new=[f"{a}: {o['title']}" for a,d in data.items() for o in d['ops'].values() if f"| {cell(o['title'])} |" not in part(a)];assert not gone and not new,(gone,new[:20]);print('Referência cobre',len(data),'módulos')
else:out.write_text(text);print(len(data),'módulos',sum(len(d['ops']) for d in data.values()),'operações com tela',sum(len(d['every']) for d in data.values()),'no servidor');print({a:[k for k in d['every'] if k not in d['ops']] for a,d in data.items() if len(d['every'])>len(d['ops'])})
