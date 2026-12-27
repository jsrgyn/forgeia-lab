"""Etapa 94 · pipeline em representação canônica, editável por YAML ou diagrama. O YAML é dado: nunca é executado."""
import itertools,json,re
import evo,ci93
from catalog import digest,require

AREA='Pipelines'
TYPES=dict(ci93.STAGES,publicar='Implantação por política (desligada neste ciclo)')
TOP={'versao','nome','parametros','limites','segredos','cobertura','etapas'};STEP={'id','tipo','depende','quando','matriz','permite_falha','segredos'}
GATES=('testes','cobertura','qualidade','regressao_ia')
STD=[dict(id=n['id'],tipo=n['tipo'],depende=n['depende']) for n in ci93.DEFAULT]
def tpl(name,**k):return dict(versao=1,nome=name,parametros={'minimo':80},limites=dict(minutos=5,paralelos=2),segredos=[],cobertura=dict(projeto='${minimo}',alterado='${minimo}'),etapas=[dict(n,**k.get(n['id'],{})) for n in STD])
TEMPLATES={'Integração por commit e PR':tpl('padrao'),'Testes em várias versões':tpl('matriz',testes={'matriz':{'python':['3.11','3.13']}}),'Entrega com publicação controlada':dict(tpl('entrega'),etapas=STD+[dict(id='publicar',tipo='publicar',depende=['aprovacao'],quando='commit')])}


def parse(text):
    """YAML → dado, lido no contêiner isolado. Âncora, tag e chave repetida são recusadas para não haver leitura ambígua."""
    import tech67
    require(isinstance(text,str) and 0<len(text)<=16000,413,'YAML até 16 mil caracteres');bare=re.sub(r'"[^"\n]*"|\'[^\'\n]*\'','""',text);notes=len(re.findall(r'(?m)(?:^|\s)#.*$',bare));body=re.sub(r'(?m)(^|\s)#.*$',r'\1',bare)
    require(not re.search(r'(?m)(?:^|[\s\[,:-])[&*][A-Za-z0-9_]|(?:^|\s)!|^\s*<<\s*:',body),422,'Âncoras, apelidos e tags não são suportados');r=tech67.sidecar('YAML',text);bad=[f"linha {f['line']}: {f['message']}" for f in r['findings'] if f['level']=='error' and not re.search('trailing|indentation|too many|new line|spaces',f['message'])]
    require(isinstance(r.get('data'),dict) and not bad,422,'YAML inválido'+(': '+'; '.join(bad[:3]) if bad else ''));return r['data'],notes
def scalar(v):
    if isinstance(v,bool):return 'true' if v else 'false'
    if isinstance(v,(int,float)):return str(v)
    return v if re.fullmatch(r'[A-Za-zÀ-ÿ_][\wÀ-ÿ/-]*',v) and v.lower() not in ('true','false','yes','no','null','on','off','y','n') else json.dumps(v,ensure_ascii=False)
def dump(d):
    """Forma única: a mesma estrutura gera sempre o mesmo texto."""
    o=[f"versao: {d['versao']}",'nome: '+scalar(d['nome'])]
    for k in ('parametros','limites','cobertura'):
        if d.get(k):o+=[k+':']+[f'  {n}: {scalar(v)}' for n,v in sorted(d[k].items())]
    if d.get('segredos'):o+=['segredos:']+[l for s in d['segredos'] for l in ('  - nome: '+scalar(s['nome']),'    ref: '+scalar(s['ref']))]
    o.append('etapas:')
    for s in d['etapas']:
        o+=['  - id: '+scalar(s['id']),'    tipo: '+scalar(s['tipo'])]
        if s.get('depende'):o.append('    depende: ['+', '.join(map(scalar,s['depende']))+']')
        if s.get('quando'):o.append('    quando: '+scalar(s['quando']))
        if s.get('matriz'):o+=['    matriz:']+[f"      {k}: [{', '.join(map(scalar,v))}]" for k,v in sorted(s['matriz'].items())]
        if s.get('permite_falha'):o.append('    permite_falha: true')
        if s.get('segredos'):o.append('    segredos: ['+', '.join(map(scalar,s['segredos']))+']')
    return '\n'.join(o)+'\n'


def canonical(d):
    """Normaliza e lista erros. Campo desconhecido é erro, para nada sumir em silêncio."""
    err=[];need=lambda ok,m:err.append(m) if not ok else None;need(isinstance(d,dict),'O arquivo precisa ser um mapa')
    if err:return None,err
    err+=[f'Campo não suportado: {k}' for k in sorted(set(d)-TOP)];need(d.get('versao')==1,'versao precisa ser 1');need(isinstance(d.get('nome'),str) and re.fullmatch('[a-z][a-z0-9-]{2,39}',d.get('nome') or ''),'nome: minúsculas, números e hífen')
    par=d.get('parametros') or {};lim=d.get('limites') or {};cov=d.get('cobertura') or {};sec=d.get('segredos') or [];steps=d.get('etapas')
    for n,v in (('parametros',par),('limites',lim),('cobertura',cov)):
        if not isinstance(v,dict):return None,err+[f'{n} precisa ser um mapa']
    need(all(isinstance(v,(int,str,bool)) and len(str(v))<=200 for v in par.values()),'parametros aceita texto curto e número inteiro')
    if not isinstance(steps,list) or not steps or len(steps)>30 or not all(isinstance(s,dict) and isinstance(s.get('id'),str) and isinstance(s.get('tipo'),str) for s in steps):return None,err+['etapas: de 1 a 30, cada uma com id e tipo']
    if not isinstance(sec,list) or not all(isinstance(s,dict) and set(s)=={'nome','ref'} and all(isinstance(v,str) for v in s.values()) for s in sec):return None,err+['segredos: lista com nome e ref']
    need(all(re.fullmatch('cofre:[a-z0-9/-]{3,60}',s['ref']) for s in sec),'segredo precisa ser referência no formato cofre:nome')
    lim=dict(minutos=5,paralelos=2)|lim;err+=[f'Limite não suportado: {k}' for k in set(lim)-{'minutos','paralelos'}];need(type(lim['minutos']) is int and 1<=lim['minutos']<=10,'minutos: de 1 a 10');need(type(lim['paralelos']) is int and 1<=lim['paralelos']<=4,'paralelos: de 1 a 4')
    cov=dict(projeto=80,alterado=80)|cov;err+=[f'Cobertura não suportada: {k}' for k in set(cov)-{'projeto','alterado'}];value={}
    for k,v in cov.items():
        m=re.fullmatch(r'\$\{(\w+)\}',v) if isinstance(v,str) else None
        if m and m[1] not in par:err.append(f'Parâmetro ausente: {m[1]}');continue
        value[k]=par[m[1]] if m else v;need(type(value[k]) is int and 50<=value[k]<=100,f'cobertura {k}: inteiro de 50 a 100')
    out=[];ids=[s['id'] for s in steps];need(len(set(ids))==len(ids),'id de etapa repetido')
    for s in steps:
        i=s['id'];err+=[f'{i}: campo não suportado: {k}' for k in sorted(set(s)-STEP)];need(re.fullmatch('[a-z][a-z0-9_-]{1,30}',i),f'{i}: id inválido');need(s['tipo'] in TYPES,f"{i}: tipo desconhecido {s['tipo']}");dep=s.get('depende') or [];dep=[dep] if isinstance(dep,str) else dep
        if not isinstance(dep,list) or not all(isinstance(v,str) for v in dep):err.append(f'{i}: depende precisa ser lista');dep=[]
        err+=[f'{i}: depende de etapa inexistente {v}' for v in dep if v not in ids];need(s.get('quando') in (None,'','commit','pr'),f'{i}: quando aceita commit ou pr');mx=s.get('matriz') or {}
        if not isinstance(mx,dict) or not all(isinstance(v,list) and v and all(isinstance(k,str) and len(k)<=20 for k in v) for v in mx.values()):err.append(f'{i}: matriz precisa de listas de texto entre aspas');mx={}
        n=1
        for v in mx.values():n*=len(v)
        need(n<=12,f'{i}: matriz com {n} combinações, máximo 12');need(not s.get('permite_falha') or s['tipo']=='qualidade',f'{i}: só qualidade aceita permite_falha');use=s.get('segredos') or [];need(isinstance(use,list) and all(v in [k['nome'] for k in sec] for v in use),f'{i}: segredo não declarado')
        need(not use or (s['tipo'] in ('pacote','publicar') and s.get('quando')=='commit'),f'{i}: segredo só em pacote ou publicar, com quando: commit. Código de PR não recebe credencial')
        o=dict(id=i,tipo=s['tipo'],depende=list(dict.fromkeys(dep)))
        for k,v in (('quando',s.get('quando')),('matriz',mx),('permite_falha',s.get('permite_falha') is True),('segredos',use)):
            if v:o[k]=v
        out.append(o)
    c=dict(versao=1,nome=d.get('nome'),parametros=par,limites=lim,segredos=sec,cobertura=cov,etapas=out)
    if err:return c,err
    by={s['id']:s for s in out};left=list(out);done=[]
    while left:
        ready=[s for s in left if set(s['depende'])<=set(done)]
        if not ready:return c,['Ciclo entre etapas: '+', '.join(s['id'] for s in left)]
        done+=[s['id'] for s in ready];left=[s for s in left if s not in ready]
    def before(i):
        seen=set();todo=list(by[i]['depende'])
        while todo:
            k=todo.pop()
            if k not in seen:seen.add(k);todo+=by[k]['depende']
        return {by[k]['tipo'] for k in seen}
    approvals=[s for s in out if s['tipo']=='aprovacao'];need(approvals,'Falta etapa de aprovação')
    for s in out:
        # Etapa condicional seria pulada em parte dos eventos; por isso nenhum controle aceita condição.
        need(not s.get('quando') or s['tipo'] in ('pacote','publicar'),f"{s['id']}: etapa de controle não aceita condição")
        if s['tipo']=='pacote':err+=[f"{s['id']}: precisa depender de {g}" for g in GATES if g not in before(s['id'])]
        if s['tipo']=='aprovacao':need('pacote' in before(s['id']),f"{s['id']}: aprovação precisa vir depois do pacote")
        if s['tipo']=='publicar':need('aprovacao' in before(s['id']),f"{s['id']}: publicação sem aprovação anterior")
    c['_valores']=value;return c,err
def split(c):c=dict(c);v=c.pop('_valores',{});return c,v


def store(x,p,c,author_action,comments=0,text=None):
    v=(p or {}).get('version',0)+1;h=((p or {}).get('history',[])+[dict(version=v,by=x.actor,at=evo.now(),spec=c,hash=digest(c),action=author_action)])[-30:]
    return x.save('pipeline',dict(p or dict(active=None,published=None),target=p['target'] if p else x.args['target'],name=c['nome'],version=v,spec=c,hash=digest(c),history=h,comments=comments,text=text or dump(c),author=x.actor),author_action)
def current(x):
    p=x.get('pipeline',x.text('id',20));require(x.num('base',0,99999)==p['version'],409,f"O pipeline está na v{p['version']}: atualize antes de salvar");return p
def save_yaml(x):
    x.check('Editar');d,notes=parse(x.args.get('yaml'));c,err=canonical(d);require(not err,422,'; '.join(err[:6]));c,_=split(c);p=current(x) if x.args.get('id') else None
    if not p:require(not x.get('projeto',x.text('target',20),ci93.AREA).get('technology'),409,'Projeto React ou React Native tem sequência fixa de verificação');require(not any(q['target']==x.args['target'] for q in x.items('pipeline').values()),409,'O projeto já tem pipeline: edite o existente')
    q=store(x,p,c,'salvar YAML',notes,x.args['yaml']);return dict(id=q['id'],versao=q['version'],comentarios=notes)
def visual(x):
    """O diagrama altera etapas e ligações; matriz, segredos e demais campos do YAML são mantidos pelo id."""
    x.check('Editar');p=current(x);require(not p['comments'],409,f"O YAML tem {p['comments']} comentário(s) que o diagrama não guarda. Edite por YAML ou use “Normalizar” para removê-los");d=x.args.get('diagram');require(isinstance(d,dict) and isinstance(d.get('nodes'),list) and isinstance(d.get('edges'),list),422);old={s['id']:s for s in p['spec']['etapas']};steps=[];ids={}
    for n in d['nodes']:
        require(isinstance(n,dict) and isinstance(n.get('label'),str),422);ids[n['id']]=n['label'].strip()
    for n in d['nodes']:
        keep=dict(old.get(n['id'],{}));keep.update(id=ids[n['id']],tipo=n.get('type'),depende=[ids.get(e['from'],'?') for e in d['edges'] if e['to']==n['id']],quando=(n.get('quando') or '').strip());steps.append(keep)
    require(not any(e.get('back') for e in d['edges']),422,'Pipeline não aceita devolução');c,err=canonical(dict(p['spec'],etapas=steps));require(not err,422,'; '.join(err[:6]));c,_=split(c);gone=[i for i in old if i not in [n['id'] for n in d['nodes']]];q=store(x,p,c,'editar diagrama')
    return dict(versao=q['version'],etapas_removidas=gone,campos_perdidos=[f'{i}: {k}' for i in gone for k in old[i] if k not in ('id','tipo','depende')])
def normalize(x):
    x.check('Editar');p=current(x);q=store(x,p,p['spec'],'normalizar YAML');return dict(versao=q['version'],comentarios_removidos=p['comments'])
def restore(x):
    x.check('Editar');p=current(x);h=next((h for h in p['history'] if h['version']==x.num('version',1,99999)),None);require(h,404,'Versão fora do histórico');return dict(versao=store(x,p,h['spec'],f"restaurar v{h['version']}")['version'])
def publish(x):
    """Outra pessoa publica a versão exata; reduzir cobertura exige Qualidade."""
    p=current(x);x.role('Engenharia','QA');x.independent(p);c,err=canonical(p['spec']);require(not err,422,'; '.join(err));c,v=split(c);old=(p['published'] or {}).get('cobertura') or x.get('projeto',p['target'],ci93.AREA)['coverage'];lower=[k for k in v if v[k]<old[k]];require(not lower or x.job=='QA',403,'Reduzir cobertura exige a Qualidade: '+', '.join(f'{k} {old[k]}% → {v[k]}%' for k in lower))
    x.save('pipeline',dict(p,active=p['version'],published=dict(c,cobertura=v,hash=p['hash']),publisher=x.actor),'publicar v'+str(p['version']));return dict(ativo=p['version'],cobertura=v)
def compare(x):
    p=x.get('pipeline',x.text('id',20));h={i['version']:i['spec'] for i in p['history']};a,b=x.num('from',1,99999),x.num('to',1,99999);require(a in h and b in h,404,'Versão fora do histórico');import difflib;return dict(diferenca='\n'.join(difflib.unified_diff(dump(h[a]).splitlines(),dump(h[b]).splitlines(),f'v{a}',f'v{b}',lineterm='')) or 'Sem diferença')
def simulate(x):
    p=x.get('pipeline',x.text('id',20));ev=x.pick('event',['commit','pr'],'commit');out=[];left=list(p['spec']['etapas']);done=[];cap=p['spec']['limites']['paralelos'];w=0
    while left:
        ready=[s for s in left if set(s['depende'])<=set(done)];jobs=[]
        for s in ready:
            if s.get('quando') and s['quando']!=ev:out.append(dict(rodada='—',etapa=s['id'],situacao='não se aplica'));continue
            m=s.get('matriz') or {};jobs+=[(s['id'],', '.join(f'{k}={v}' for k,v in zip(sorted(m),c))) for c in itertools.product(*[m[k] for k in sorted(m)])]
        for i in range(0,len(jobs),cap):
            w+=1;out+=[dict(rodada=w,etapa=e+(f' ({k})' if k else ''),situacao='executaria') for e,k in jobs[i:i+cap]]
        done+=[s['id'] for s in ready];left=[s for s in left if s not in ready]
    return dict(evento=ev,rodadas=w,plano=out,efeito='simulação: nada foi executado')
def export(x):
    import base64
    p=x.get('pipeline',x.text('id',20));return dict(name=p['name']+'.yaml',content=base64.b64encode(p['text'].encode()).decode(),info=dict(versao=p['version'],hash=p['hash']))


def diagram(c):
    level={};left=list(c['etapas'])
    while left:
        ready=[s for s in left if set(s['depende'])<=set(level)];n=max([level[d] for s in ready for d in s['depende']]+[-1])
        for s in ready:level[s['id']]=max([level[d] for d in s['depende']]+[-1])+1
        left=[s for s in left if s not in ready]
    row={};nodes=[]
    for s in c['etapas']:l=level[s['id']];y=row.get(l,0);row[l]=y+1;nodes.append(dict(id=s['id'],type=s['tipo'],label=s['id'],quando=s.get('quando') or '',x=20+l*170,y=24+y*84))
    return dict(nodes=nodes,edges=[{'from':d,'to':s['id'],'label':'','back':False} for s in c['etapas'] for d in s['depende']])
def view(x):
    F=evo.field;P={p['id']:p for p in x.items('projeto',ci93.AREA).values()};used={p['target'] for p in x.items('pipeline').values()};cards=[]
    for p in sorted(x.items('pipeline').values(),key=lambda p:p['at'],reverse=True)[:500]:
        e=dict(id=p['id']);b=dict(e,base=p['version']);k=json.dumps(p['spec']['etapas'],ensure_ascii=False);extra=[f"{s['id']}: "+', '.join(f'{k}={v}' for k,v in s.items() if k in ('matriz','permite_falha','segredos')) for s in p['spec']['etapas'] if set(s)&{'matriz','permite_falha','segredos'}]
        cards.append(evo.card(p['name']+' · '+P.get(p['target'],{}).get('name','projeto'),f"v{p['version']} por {p['author']} · ativa "+(f"v{p['active']}" if p['active'] else 'padrão'),p['comments'] and f"{p['comments']} comentário(s) no YAML: o diagrama fica bloqueado para não perdê-los",*(['Mantidos fora do diagrama: '+'; '.join(extra)] if extra else []),badge='Publicado' if p['active']==p['version'] else 'Rascunho',key=p['id'],widget=dict(name='Fluxo',title=p['name'],diagram=diagram(p['spec']),types=list(TYPES),fields=[dict(name='quando',label='Quando (commit, pr ou vazio)')],op='visual',extra=b,states=['Rascunho'],back=False,readOnly=bool(p['comments'])),code=p['text'],
            actions=[evo.action('simulate','Simular commit',event='commit',**e),evo.action('simulate','Simular PR',event='pr',**e),evo.action('export','Baixar YAML',**e),*([evo.action('normalize','Normalizar e remover comentários',True,**b)] if p['comments'] else []),*([evo.action('publish','Publicar',True,**b)] if p['active']!=p['version'] and x.job in ('Engenharia','QA') and p['author']!=x.actor else [])],
            forms=[evo.form('yaml','Editar YAML',F('yaml','YAML','textarea',value=p['text'],rows=18),extra=b),evo.form('compare','Comparar versões',F('from','De','number',value=max(1,p['version']-1)),F('to','Até','number',value=p['version']),extra=e),evo.form('restore','Restaurar versão',F('version','Versão','number',value=max(1,p['version']-1)),extra=b)]))
    return dict(title=AREA,intro='YAML e diagrama editam o mesmo pipeline. A publicação exige outra pessoa.',sections=[evo.section(f'Pipelines · {len(cards)}',cards=cards),
        evo.section('Novo pipeline',open=not cards,forms=[evo.form('yaml','Criar a partir de '+n,F('target','Projeto','text',[dict(id=i,name=p['name']) for i,p in P.items() if i not in used]),F('yaml','YAML','textarea',value=dump(t),rows=18)) for n,t in TEMPLATES.items()]),
        evo.section('Tipos de etapa',open=False,table=evo.table(['Tipo','O que faz'],[[k,v] for k,v in TYPES.items()]))])


OPS={'yaml':save_yaml,'visual':visual,'normalize':normalize,'restore':restore,'publish':publish,'compare':compare,'simulate':simulate,'export':export}
READS=('compare','simulate','export')
