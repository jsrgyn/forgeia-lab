"""Etapa 93 · integração contínua (testa cada mudança), entrega contínua (pacote pronto para aprovação) e implantação por política (desligada).
Os testes rodam no serviço tools67: contêiner sem rede, sem privilégios e sem credenciais."""
import ast,base64,difflib,io,json,re,time,zipfile
import evo,telemetry,react136
from catalog import digest,require
import ambiente

AREA='Integração e entrega contínuas'
STAGES={'compilar':'Compila todos os arquivos','testes':'Executa os testes no contêiner isolado','cobertura':'Mede linhas do projeto e do código alterado','qualidade':'Regras objetivas de código','regressao_ia':'Exige resultado válido quando a IA mudou','pacote':'Gera pacote determinístico','aprovacao':'Aguarda decisão humana'}
DEFAULT=[dict(id=k,tipo=k,depende=d) for k,d in (('compilar',[]),('testes',['compilar']),('cobertura',['testes']),('qualidade',['compilar']),('regressao_ia',['compilar']),('pacote',['testes','cobertura','qualidade','regressao_ia']),('aprovacao',['pacote']))]
# Mudança em qualquer componente gera outra revisão: resultado anterior deixa de valer sem precisar ser apagado.
PARTS=['prompt','modelo','parametros','ferramentas','roteamento','embeddings','segmentacao','recuperacao','reranking']
CI,OPSX='Integração contínua','Reconciliação GitOps'
def _(o,m,p,b=None):return dict(operation=o,method=m,path=p,body=b)
CONNECTORS={
 'GitHub Actions':(CI,[_('disparar','POST','/repos/{dono}/{repo}/actions/workflows/{fluxo}/dispatches',{'ref':'main'}),_('ler situação','GET','/repos/{dono}/{repo}/actions/runs/{id}'),_('cancelar','POST','/repos/{dono}/{repo}/actions/runs/{id}/cancel'),_('ler logs','GET','/repos/{dono}/{repo}/actions/runs/{id}/logs')]),
 'GitLab CI/CD':(CI,[_('disparar','POST','/api/v4/projects/{id}/pipeline',{'ref':'main'}),_('ler situação','GET','/api/v4/projects/{id}/pipelines/{pipeline}'),_('cancelar','POST','/api/v4/projects/{id}/pipelines/{pipeline}/cancel'),_('ler logs','GET','/api/v4/projects/{id}/jobs/{job}/trace')]),
 'Jenkins':(CI,[_('disparar','POST','/job/{nome}/buildWithParameters'),_('ler situação','GET','/job/{nome}/{numero}/api/json'),_('cancelar','POST','/job/{nome}/{numero}/stop'),_('ler logs','GET','/job/{nome}/{numero}/consoleText')]),
 'Forgejo Actions':(CI,[_('disparar','POST','/api/v1/repos/{dono}/{repo}/actions/workflows/{fluxo}/dispatches',{'ref':'main'}),_('ler situação','GET','/api/v1/repos/{dono}/{repo}/actions/tasks'),_('cancelar',None,None),_('ler logs',None,None)]),
 'Azure DevOps':(CI,[_('disparar','POST','/{org}/{projeto}/_apis/pipelines/{id}/runs?api-version=7.1',{}),_('ler situação','GET','/{org}/{projeto}/_apis/pipelines/{id}/runs/{execucao}?api-version=7.1'),_('cancelar','PATCH','/{org}/{projeto}/_apis/build/builds/{execucao}?api-version=7.1',{'status':'cancelling'}),_('ler logs','GET','/{org}/{projeto}/_apis/build/builds/{execucao}/logs?api-version=7.1')]),
 'Tekton':(CI,[_('disparar','POST','/apis/tekton.dev/v1/namespaces/{ns}/pipelineruns',{'kind':'PipelineRun'}),_('ler situação','GET','/apis/tekton.dev/v1/namespaces/{ns}/pipelineruns/{nome}'),_('cancelar','PATCH','/apis/tekton.dev/v1/namespaces/{ns}/pipelineruns/{nome}',{'spec':{'status':'Cancelled'}}),_('ler logs','GET','/api/v1/namespaces/{ns}/pods/{pod}/log')]),
 'Argo CD':(OPSX,[_('disparar','POST','/api/v1/applications/{nome}/sync',{}),_('ler situação','GET','/api/v1/applications/{nome}'),_('cancelar','DELETE','/api/v1/applications/{nome}/operation'),_('ler logs','GET','/api/v1/applications/{nome}/logs')]),
 'Flux CD':(OPSX,[_('disparar','PATCH','/apis/kustomize.toolkit.fluxcd.io/v1/namespaces/{ns}/kustomizations/{nome}',{'metadata':{'annotations':{'reconcile.fluxcd.io/requestedAt':'{agora}'}}}),_('ler situação','GET','/apis/kustomize.toolkit.fluxcd.io/v1/namespaces/{ns}/kustomizations/{nome}'),_('cancelar','PATCH','/apis/kustomize.toolkit.fluxcd.io/v1/namespaces/{ns}/kustomizations/{nome}',{'spec':{'suspend':True}}),_('ler logs',None,None)])}
SAMPLE={'frete.py':'def frete(peso, distancia):\n    if peso <= 0:\n        raise ValueError("peso inválido")\n    if distancia > 100:\n        return 20 + peso\n    return 10 + peso\n',
 'test_frete.py':'import unittest\nfrom frete import frete\n\n\nclass T(unittest.TestCase):\n    def test_perto(self):\n        self.assertEqual(frete(2, 10), 12)\n\n    def test_longe(self):\n        self.assertEqual(frete(2, 200), 22)\n\n    def test_invalido(self):\n        with self.assertRaises(ValueError):\n            frete(0, 1)\n'}


def clean_files(files,technology=''):
    if technology:return react136.limpa(files)
    require(isinstance(files,dict) and 1<=len(files)<=7 and all(isinstance(k,str) and re.fullmatch(r'[a-z_][a-z0-9_]{0,30}\.py',k) and isinstance(v,str) and len(v)<=12000 for k,v in files.items()) and sum(map(len,files.values()))<=40000,422,'Envie de 1 a 7 arquivos Python, até 40 KB no total');return files
def normalize(provider,p):
    """Evento de cada provedor → formato único. Fixture local; assinatura do provedor é conferida antes, na entrada de webhooks."""
    try:
        if provider in ('GitHub Actions','Forgejo Actions'):
            if 'pull_request' in p:return dict(kind='pr',branch=p['pull_request']['head']['ref'],commit=p['pull_request']['head']['sha'],target=p['pull_request']['base']['ref'])
            return dict(kind='commit',branch=p['ref'].removeprefix('refs/heads/'),commit=p['after'],target='')
        if provider=='GitLab CI/CD':
            if p['object_kind']=='merge_request':return dict(kind='pr',branch=p['object_attributes']['source_branch'],commit=p['object_attributes']['last_commit']['id'],target=p['object_attributes']['target_branch'])
            return dict(kind='commit',branch=p['ref'].removeprefix('refs/heads/'),commit=p['checkout_sha'],target='')
        if provider=='Azure DevOps':
            r=p['resource']
            if p['eventType'].startswith('git.pullrequest'):return dict(kind='pr',branch=r['sourceRefName'].removeprefix('refs/heads/'),commit=r['lastMergeSourceCommit']['commitId'],target=r['targetRefName'].removeprefix('refs/heads/'))
            return dict(kind='commit',branch=r['refUpdates'][0]['name'].removeprefix('refs/heads/'),commit=r['refUpdates'][0]['newObjectId'],target='')
    except (KeyError,TypeError,AttributeError,IndexError):require(False,422,'Evento sem os campos esperados')
    require(False,422,'Este conector não envia commit ou PR')


LIVRE=('files',)  # código-fonte: o conferidor de segredos dele é o da tecnologia


# ---------- Etapas executáveis ----------
COVER='''import atexit,json,os,sys,threading,unittest
hit={}
here=os.path.dirname(os.path.abspath(__file__))
def tr(f,e,a):
    n=f.f_code.co_filename
    if os.path.dirname(n)!=here:return None
    if e=="line":hit.setdefault(os.path.basename(n),set()).add(f.f_lineno)
    return tr
sys.settrace(tr)
def load_tests(loader,tests,pattern):
    return loader.loadTestsFromName("@")
atexit.register(lambda:(sys.settrace(None),print("COV"+json.dumps({k:sorted(v) for k,v in hit.items()}))))
'''
def executable(source):
    """Linhas com código, pelas tabelas de linhas do compilador."""
    out=set();todo=[compile(source,'<x>','exec',dont_inherit=True)]
    while todo:
        c=todo.pop();out|={l for _,_,l in c.co_lines() if l};todo+=[k for k in c.co_consts if hasattr(k,'co_code')]
    return out
def execute(files,test,base,need,run_tests=True):
    """Devolve o resultado de cada etapa técnica. Exceção do serviço vira indisponível, nunca aprovado."""
    import tech67
    r={};mods=[f for f in files if f!=test+'.py']
    try:
        for n,s in files.items():compile(s,n,'exec',dont_inherit=True)
        r['compilar']=dict(status='passou',log=f'{len(files)} arquivo(s) sem erro de sintaxe')
    except (SyntaxError,ValueError) as e:return dict(compilar=dict(status='falhou',log=f'{n}: linha {getattr(e,"lineno","?")}: {getattr(e,"msg",e)}'))
    t=None
    try:
        if run_tests:t=tech67.sidecar('tdd',json.dumps(dict(files={**files,'cobertura_ci.py':COVER.replace('@',test)},test='cobertura_ci',message='ci')))
    except Exception as e:r['testes']=dict(status='indisponível',log='Executor isolado indisponível: '+type(e).__name__)
    if t is not None:
        cases=t.get('cases',[]);count={k:sum(c['status']==k for c in cases) for k in ('passou','falhou','pulado')};text=t['run']['stderr']
        r['testes']=dict(status='passou' if t['ok'] else 'sem teste' if 'Ran 0 tests' in text else 'falhou',log=evo.mask(text[-1800:]),cases=cases[:60],count=count,python=re.sub(r'.*Python ([0-9.]+).*',r'\1',t.get('linter','')),junit=t.get('junit','')[:20000],seconds=t['run']['seconds'])
        m=re.search(r'COV(\{.*\})',t['run']['stdout'])
        if m:
            hit={k:set(v) for k,v in json.loads(m[1]).items()};total=done=cnew=cdone=0;miss={}
            for f in mods:
                want=executable(files[f]);got=hit.get(f,set())&want;total+=len(want);done+=len(got);lost=sorted(want-got);lost and miss.update({f:lost[:40]})
                a,b=(base or {}).get(f,'').splitlines(),files[f].splitlines();new={j+1 for tag,_,_,j1,j2 in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if tag in ('replace','insert') for j in range(j1,j2)}&want;cnew+=len(new);cdone+=len(new&got)
            pct=lambda x,y:round(100*x/y,1) if y else None;p,q=pct(done,total),pct(cdone,cnew);bad=[f'projeto {p}% abaixo de {need["projeto"]}%'] if p is None or p<need['projeto'] else [];bad+=[f'código alterado {q}% abaixo de {need["alterado"]}%'] if q is not None and q<need['alterado'] else []
            r['cobertura']=dict(status='falhou' if bad else 'passou',project=p,changed=q,lines=[done,total],changed_lines=[cdone,cnew],missing=miss,log='; '.join(bad) or f'projeto {p}% ({done}/{total}) · alterado '+(f'{q}% ({cdone}/{cnew})' if q is not None else 'sem linha nova'))
        else:r['cobertura']=dict(status='indisponível',log='Sem medição: os testes não terminaram')
    issues=[]
    for f in mods:
        for n in ast.walk(ast.parse(files[f])):
            if isinstance(n,ast.ExceptHandler) and (n.type is None or all(isinstance(b,ast.Pass) for b in n.body)):issues.append(dict(rule='exceção silenciosa',file=f,line=n.lineno,level='alta'))
            if isinstance(n,ast.Call) and getattr(n.func,'id','') in ('eval','exec'):issues.append(dict(rule='execução dinâmica',file=f,line=n.lineno,level='alta'))
            if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
                size=n.end_lineno-n.lineno+1;branch=1+sum(isinstance(k,(ast.If,ast.For,ast.While,ast.ExceptHandler,ast.BoolOp,ast.IfExp)) for k in ast.walk(n))
                if size>80 or branch>15:issues.append(dict(rule='função longa ou ramificada',file=f,line=n.lineno,level='média'))
    r['qualidade']=dict(status='falhou' if any(i['level']=='alta' for i in issues) else 'passou',issues=issues[:50],log=f'{len(issues)} achado(s)')
    return r
def package(files,name,version):
    """Zip determinístico: mesma entrada, mesmo digest."""
    b=io.BytesIO();mods={k:v for k,v in files.items() if not k.startswith('test')};manifest=json.dumps(dict(nome=name,versao=version,arquivos={k:digest(v) for k,v in sorted(mods.items())}),ensure_ascii=False,sort_keys=True,indent=1)
    with zipfile.ZipFile(b,'w') as z:
        for k,v in sorted([*mods.items(),('MANIFESTO.json',manifest)]):z.writestr(zipfile.ZipInfo(k,(2026,1,1,0,0,0)),v)
    import hashlib
    return 'sha256:'+hashlib.sha256(b.getvalue()).hexdigest(),b.getvalue()


# ---------- Projetos, eventos e execuções ----------
def project(x):
    x.check('Editar');files=x.args.get('files') or SAMPLE;files=clean_files(files);test=x.text('test',34) if x.args.get('test') else 'test_frete';require(test+'.py' in files,422,'Módulo de teste ausente')
    return dict(id=x.save('projeto',dict(name=x.text('name',60,3),files=files,sha=digest(files),test=test,branches=x.many('branches') or ['*'],coverage=dict(projeto=x.num('coverage',50,100,80),alterado=x.num('changed',50,100,80)),runner='tools67',environments=['laboratório'],state='Ativo'),'cadastrar projeto')['id'])
def sign_event(x):
    """Emissor local: assina commit ou PR com a chave do perfil, como um provedor faria."""
    x.check('Editar');p=x.get('projeto',x.text('id',20));files=clean_files(x.args.get('files') or p['files'],p.get('technology'));e=dict(project=p['id'],kind=x.pick('type',['commit','pr']),branch=x.text('branch',80),target=x.args.get('target') or 'main',files=files,delivery=x.args.get('delivery') or evo.new(),provider='Local')
    return dict(event=e,signature=evo.sign(evo.encode(e)))
def receive(x):
    """Identidade antes de conteúdo; entrega repetida devolve a mesma execução."""
    x.check('Executar');e=x.args.get('event');require(isinstance(e,dict) and set(e)=={'project','kind','branch','target','files','delivery','provider'} and e['kind'] in ('commit','pr') and all(isinstance(e[k],str) and 0<len(e[k])<=80 for k in ('project','branch','target','delivery','provider')),422,'Evento inválido')
    require(isinstance(x.args.get('signature'),str) and evo.verify(evo.encode(e),x.args['signature'],evo.ENV),403,'Assinatura do evento não confere');p=x.get('projeto',e['project']);key=digest([e['provider'],e['delivery']]);seen=x.items('entrega').get(key)
    if seen:
        require(seen['hash']==digest(e),409,'Mesma entrega com conteúdo diferente');return dict(execucao=seen['run'],repetido=True)
    import fnmatch
    files=clean_files(e['files'],p.get('technology'))
    if not any(fnmatch.fnmatchcase(e['branch'],b) for b in p['branches']):x.save('entrega',dict(id=key,hash=digest(e),run=None),'evento fora do filtro');return dict(execucao=None,motivo='Ramificação fora do filtro')
    tie=react136.vinculo(x,p) if p.get('technology') else {};flow=pipeline(x,p['id'],p.get('technology'));run=x.save('execucao',dict(tie,target=p['id'],name=p['name'],event=e['kind'],branch=e['branch'],into=e['target'],files=files,sha=digest(files),state='Na fila',stages={},pipeline=flow['version'],nodes=flow['nodes'],need=flow['coverage'] or p['coverage'],delivery=e['delivery'],trace=telemetry.current()),'enfileirar',livre=LIVRE)
    x.save('entrega',dict(id=key,hash=digest(e),run=run['id']),'receber evento');x.after.append(lambda pr=x.project,a=x.actor,i=run['id'],t=run['trace']:work(pr,a,i,t));return dict(execucao=run['id'],repetido=False)
def push(x):
    """Atalho da tela: emite, assina e recebe pelo mesmo caminho verificado."""
    y=sign_event(x);x.args=y;return receive(x)
def pipeline(x,ident,technology=''):
    """Pipeline publicado na etapa 94; sem um, vale a sequência padrão completa. React e React Native têm sequência fixa."""
    if technology:return dict(version=0,nodes=react136.NOS[technology],coverage=None)
    f=next((p for p in x.items('pipeline','Pipelines').values() if p['target']==ident and p.get('active')),None) if 'Pipelines' in evo.MODULES else None
    return dict(version=f['active'],nodes=f['published']['etapas'],coverage=f['published'].get('cobertura')) if f else dict(version=0,nodes=DEFAULT,coverage=None)


def work(project_,actor,ident,trace=''):
    """O trabalho em fila continua o trace do pedido."""
    with telemetry.resume(trace,'pipeline'):_work(project_,actor,ident)
def _work(project_,actor,ident):
    """Fora da trava: reserva, executa no contêiner e grava. Cancelamento durante a execução prevalece."""
    def reserve(x):
        r=x.get('execucao',ident)
        if r['state']!='Na fila':return None
        import gov116
        # Escopo parado: continua na fila e segue uma vez na retomada.
        if gov116.blocked(x.c,x.project,x.actor,tool=AREA):return None
        x.save('execucao',dict(r,state='Executando',started=time.time()),'iniciar',livre=LIVRE);p=x.get('projeto',r['target']);return r,p
    got=evo.within(project_,actor,AREA,reserve)
    if not got:return
    r,p=got;kinds={n['tipo'] for n in r['nodes']}
    tech=r.get('technology')
    try:res=react136.executa(tech,r['files']) if tech else execute(r['files'],p['test'],p['files'],r['need'],bool(kinds&{'testes','cobertura'}))
    except Exception as e:res=dict([('sintaxe' if tech else 'compilar',dict(status='indisponível',log='Falha do executor: '+type(e).__name__))])
    def finish(x):
        q=x.get('execucao',ident)
        if q['state']!='Executando':return
        if res.get('_guarda'):react136.guarda(x,ident,res['_guarda'])
        out={};state='Aguardando aprovação';ok=lambda n:all(out.get(d,{}).get('status') in ('passou','não se aplica','passou com ressalva') for d in n['depende'])
        for n in order(q['nodes']):
            t=n['tipo']
            if n.get('quando') and n['quando']!=q['event']:s=dict(status='não se aplica',log='Condição: somente '+n['quando'])
            elif not ok(n):s=dict(status='bloqueada',log='Etapa anterior não passou')
            elif t=='regressao_ia':s=ia_gate(x,p['id'])
            elif t=='pacote':d,_b=package(q['files'],p['name'],q['sha'][:12]);s=dict(status='passou',digest=d,log=d)
            elif t=='aprovacao':s=dict(status='aguardando',log='Decisão humana pendente')
            elif t=='nativa':s=dict(status='pendente',log=react136.NATIVA)
            elif t=='publicar':s=dict(status='bloqueada',log='Implantação automática desligada pela política deste ciclo')
            else:s=res.get(t,dict(status='indisponível',log='Etapa sem resultado'))
            # Versões pedidas na matriz e ausentes do executor não contam como testadas.
            want=[v for v in (n.get('matriz') or {}).get('python',[]) if not (res.get('testes',{}).get('python') or '').startswith(v+'.')]
            if t=='testes' and want and s['status']=='passou':s=dict(s,status='indisponível',log='Sem executor para Python '+', '.join(want)+f" · executado em {s['python']}")
            if n.get('permite_falha') and s['status']=='falhou':s=dict(s,status='passou com ressalva')
            out[n['id']]=dict(s,tipo=t)
        failed=[k for k,v in out.items() if v['status'] in ('falhou','indisponível','sem teste')]
        if failed:state='Indisponível' if all(out[k]['status']=='indisponível' for k in failed) else 'Reprovada'
        elif not any(v['tipo']=='aprovacao' for v in out.values()):state='Concluída'
        x.save('execucao',dict(q,state=state,stages=out,failed=failed,digest=next((v['digest'] for v in out.values() if 'digest' in v),None),finished=time.time(),seconds=round(time.time()-q['started'],2)),'concluir',livre=LIVRE)
    evo.within(project_,actor,AREA,finish)
def order(nodes):
    done=[];left=list(nodes)
    while left:
        ready=[n for n in left if all(d in [k['id'] for k in done] for d in n['depende'])];require(ready,422,'Ciclo entre etapas');done+=ready;left=[n for n in left if n not in ready]
    return done
def cancel(x):
    x.check('Executar');r=x.get('execucao',x.text('id',20));require(r['state'] in ('Na fila','Executando','Aguardando aprovação'),409,'Execução já encerrada');x.save('execucao',dict(r,state='Cancelada',cancelled=x.actor),'cancelar',livre=LIVRE)
def decide(x):
    """Promoção exige evidência completa da mesma execução e pessoa diferente de quem enviou."""
    r=x.get('execucao',x.text('id',20));x.role('QA','Operações');require(r['state']=='Aguardando aprovação',409,'Execução sem evidência completa: '+(', '.join(r.get('failed') or []) or r['state']));x.independent(r);p=x.get('projeto',r['target']);require(not r.get('technology') or react136.ultima(x,p)['id']==r['id'],409,'Há revisão mais nova. Decida sobre ela')
    if x.pick('result',['aprovar','recusar'])=='recusar':x.save('execucao',dict(r,state='Recusada',decided=x.actor,note=x.text('note',400,3)),'recusar',livre=LIVRE);return
    require(ia_gate(x,p['id'])['status'] in ('passou','não se aplica'),409,'A regressão de IA deixou de valer')
    x.save('execucao',dict(r,state='Pacote aprovado',decided=x.actor,note=x.text('note',400,3)),'aprovar pacote',livre=LIVRE)
    if r['event']=='commit' and r['branch']=='main' or r['into']=='main':x.save('projeto',dict(p,files=r['files'],sha=r['sha']),'atualizar base',livre=LIVRE)
    return dict(pacote=r['digest'],entrega='pronto para implantação autorizada')
def detail(x):
    r=x.get('execucao',x.text('id',20));return {k:v for k,v in r.items() if k not in ('files','nodes','evo','kind')}|dict(arquivos=list(r['files']))
def download(x):
    r=x.get('execucao',x.text('id',20));require(r['state']=='Pacote aprovado',409,'Baixe somente pacote aprovado');p=x.get('projeto',r['target']);d,b=package(r['files'],p['name'],r['sha'][:12]);require(d==r['digest'],409,'Digest divergente');return dict(name=f"pacote-{r['sha'][:12]}.zip",content=base64.b64encode(b).decode(),info=dict(digest=d))


# ---------- Contrato de regressão de IA ----------
def candidate(x):
    x.check('Editar');parts=x.args.get('parts');require(isinstance(parts,dict) and set(parts)<=set(PARTS) and all(isinstance(v,str) and len(v)<=4000 for v in parts.values()),422,'Componentes inválidos: use '+', '.join(PARTS));scope=x.text('scope',60,3);old=x.items('candidato').get(scope);full={k:'' for k in PARTS}|(old or {}).get('parts',{})|parts;rev=digest(full);require(not old or old['revision']!=rev,409,'Nada mudou nesta versão')
    target=x.args.get('target') or (old or {}).get('target','');target and x.get('projeto',target);changed=[k for k in PARTS if full[k]!=((old or {}).get('parts') or {}).get(k,'')];x.save('candidato',dict(id=scope,scope=scope,target=target,parts=full,revision=rev,version=(old or {}).get('version',0)+1,active=(old or {}).get('active'),active_state=(old or {}).get('active_state',''),author=x.actor),'propor candidato');return dict(revisao=rev,mudou=changed,situacao=ia_decision(x,scope)['motivo'])
def record_result(x,scope,revision,suite,metrics,limits,status,source,days=30):
    """Porta única de resultados. `executor` só é usado pelo avaliador da etapa 105."""
    require(status in ('concluído','indisponível') and source in ('fixture','executor') and isinstance(metrics,dict) and isinstance(limits,dict) and limits and all(type(v) in (int,float) for v in [*metrics.values(),*limits.values()]),422,'Resultado inválido')
    bad=[f'{k}: {metrics.get(k,"sem medição")} (mínimo {v})' for k,v in limits.items() if k not in metrics or metrics[k]<v] if status=='concluído' else ['avaliador indisponível']
    return x.save('resultado',dict(schema='forgeia.regressao-ia/1',scope=scope,revision=revision,suite=suite,metrics=metrics,limits=limits,status=status,source=source,decision='aprovado' if not bad else 'reprovado' if status=='concluído' else 'indisponível',reasons=bad,valid_until=time.time()+days*86400),'registrar regressão de IA',AREA)
def fixture(x):
    """Resultado sintético para ensaiar o contrato. Só na simulação e sempre identificado."""
    ambiente.only_trial();x.role('QA');c=x.get('candidato',x.text('scope',60));r=record_result(x,c['scope'],x.args.get('revision') or c['revision'],dict(id='fixture',version=1),x.args.get('metrics') or {'acerto':x.num('score',0,1,1.0,float)},x.args.get('limits') or {'acerto':.9},x.pick('status',['concluído','indisponível'],'concluído'),'fixture',x.num('days',-1,90,30));return dict(decisao=r['decision'],motivos=r['reasons'])
def ia_decision(x,scope):
    c=x.items('candidato',AREA).get(scope);require(c,404,'Candidato inexistente');rs=[r for r in x.items('resultado',AREA).values() if r['scope']==scope];mine=[r for r in rs if r['revision']==c['revision']];r=mine[-1] if mine else None
    why='Resultado é de outra revisão' if rs and not r else 'Sem resultado de regressão' if not r else 'Resultado vencido' if r['valid_until']<time.time() else '; '.join(r['reasons']) if r['decision']!='aprovado' else ''
    return dict(ok=not why,motivo=why or 'Aprovado para esta revisão',source=r['source'] if r else '',revision=c['revision'])
def ia_gate(x,target):
    mine=[c for c in x.items('candidato',AREA).values() if c['target']==target and c['active']!=c['revision']]
    if not mine:return dict(status='não se aplica',log='Nenhum candidato de IA pendente neste projeto')
    d=[(c['scope'],ia_decision(x,c['scope'])) for c in mine];bad=[f"{s}: {v['motivo']}" for s,v in d if not v['ok']];return dict(status='falhou' if bad else 'passou',log='; '.join(bad) or 'Regressão válida para '+', '.join(s for s,_ in d))
def activate(x):
    c=x.get('candidato',x.text('scope',60));x.role('Produto','Operações');x.independent(c);d=ia_decision(x,c['scope']);require(d['ok'],409,d['motivo']);state='Ativo' if d['source']=='executor' else 'Ativo em ensaio (fixture)';x.save('candidato',dict(c,active=c['revision'],active_state=state),'ativar revisão');return dict(estado=state)
def preview(x):
    c=x.get('candidato',x.text('scope',60));x.check('Executar');return dict(revisao=c['revision'],uso='prévia isolada',ativo=False,componentes={k:v[:120] for k,v in c['parts'].items() if v})
def contract(x):
    n=x.pick('connector',list(CONNECTORS));o=next((k for k in CONNECTORS[n][1] if k['operation']==x.args.get('operation')),None);require(o,422);require(o['method'],409,'Operação sem interface confirmada neste conector');return dict(conector=n,funcao=CONNECTORS[n][0],pedido=o,situacao='Contrato local: nada foi enviado')
def event_sample(x):return normalize(x.pick('connector',list(CONNECTORS)),x.args.get('payload'))


def view(x):
    F=evo.field;P=sorted(x.items('projeto').values(),key=lambda p:p['created'],reverse=True)[:500];R=sorted(x.items('execucao').values(),key=lambda r:r['created'],reverse=True)[:500];O=[dict(id=p['id'],name=p['name']) for p in P if not p.get('technology')];W=[dict(id=p['id'],name=f"{p['name']} · {p['technology']}") for p in P if p.get('technology')];base=next((p['files'] for p in P if not p.get('technology')),None);cards=[]
    for r in R:
        e=dict(id=r['id']);acts=[evo.action('detail','Ver detalhes e logs',**e)]
        if r['state'] in ('Na fila','Executando','Aguardando aprovação') and x.can('Executar'):acts.append(evo.action('cancel','Cancelar',True,**e))
        if r['state']=='Pacote aprovado':acts.append(evo.action('download','Baixar pacote',**e))
        if r.get('technology') and r['stages']:acts.append(evo.action('arquivos','Baixar arquivos da atividade',**e))
        cards.append(evo.card(f"{r['name']} · {r['event']} em {r['branch']}",f"Revisão {r['sha'][:12]} · pipeline {'v'+str(r['pipeline']) if r['pipeline'] else 'padrão'} · por {r['author']}",r.get('technology') and f"{r['technology']} · demanda {r['demand']} · atividade {r['job']} · feita por {r['agent']['name']} ({r['agent']['code']})",r.get('digest') and 'Pacote '+r['digest'][:23]+'…',badge=r['state'],key=r['id'],actions=acts,table=evo.table(['Etapa','Situação','Motivo'],[[k,v['status'],v['log'].strip().splitlines()[-1][:160] if v['log'].strip() else ''] for k,v in react136.feitas(r)]) if r['stages'] else None,
            forms=[evo.form('decide','Decidir promoção',F('result','Decisão','text',['aprovar','recusar']),F('note','Motivo'),extra=e)] if r['state']=='Aguardando aprovação' and x.job in ('QA','Operações') and r['author']!=x.actor else []))
    return dict(title=AREA,intro='Integração testa cada mudança. Entrega deixa o pacote pronto para aprovação. A implantação automática está desligada.',sections=[
        evo.section(f'Execuções · {len(cards)}',cards=cards),
        evo.section('Projetos',open=False,forms=[evo.form('push','Simular commit ou PR' if ambiente.trial() else 'Enviar mudança',F('id','Projeto','text',O),F('type','Evento','text',['commit','pr']),F('branch','Ramificação',value='main'),F('files','Arquivos em JSON (opcional: usa a base)','json',optional=True,value=json.dumps(base,ensure_ascii=False,indent=1) if base else '')),*([evo.form('mudar','Enviar mudança em projeto React',F('id','Projeto','text',W),F('type','Evento','text',['commit','pr'],'pr'),F('branch','Ramificação',value='mudanca'),F('path','Arquivo',optional=True,help='Exemplo: src/telas/Lista.tsx. Deixe em branco para verificar o projeto como está.'),F('content','Conteúdo novo do arquivo','textarea',rows=12,optional=True),F('remove','Retirar este arquivo','checkbox'))] if W else []),evo.form('project','Cadastrar projeto',F('name','Nome'),F('files','Arquivos em JSON','json',value=json.dumps(SAMPLE,ensure_ascii=False,indent=1)),F('test','Módulo de teste',value='test_frete'),F('branches','Ramificações aceitas',value='*'),F('coverage','Cobertura mínima do projeto (%)','number',value=80),F('changed','Cobertura mínima do código alterado (%)','number',value=80))],cards=[evo.card(p['name'],f"Base {p['sha'][:12]} · ramificações {', '.join(p['branches'])} · executor {p['runner']}",f"{p['technology']} · demanda {p['demand']} · {len(p['files'])} arquivos" if p.get('technology') else f"Cobertura mínima: projeto {p['coverage']['projeto']}%, alterado {p['coverage']['alterado']}%",badge=p['state'],key=p['id']) for p in P]),
        evo.section('Regressão de IA','Mudar qualquer componente cria outra revisão e exige novo resultado.',open=False,forms=[evo.form('candidate','Propor versão',F('scope','Escopo'),F('target','Projeto','text',O,optional=True),F('parts','Componentes alterados','json',value='{"prompt":"Responda com a fonte"}')),*([evo.form('fixture','Registrar resultado sintético',F('scope','Escopo'),F('score','Acerto de 0 a 1','number',value=.95),F('status','Situação','text',['concluído','indisponível'],'concluído'))] if x.job=='QA' and ambiente.trial() else [])],
            cards=[evo.card(c['scope'],f"v{c['version']} · revisão {c['revision'][:12]}",ia_decision(x,c['scope'])['motivo'],badge=(c['active_state'] if c['active']==c['revision'] else 'Candidato'),key=c['id'],actions=[evo.action('preview','Prévia isolada',scope=c['scope']),evo.action('activate','Ativar',True,scope=c['scope'])]) for c in evo.novos(x.items('candidato').values())]),
        evo.section('Conectores por operação','Nenhuma conta externa foi conectada neste ambiente.',open=False,forms=[evo.form('contract','Ver pedido',F('connector','Conector','text',list(CONNECTORS)),F('operation','Operação','text',['disparar','ler situação','cancelar','ler logs']))],table=evo.table(['Conector','Função','Disparar','Situação','Cancelar','Logs','Verificado em conta real'],[[k,v[0],*['contrato local' if o['method'] else 'não confirmado' for o in v[1]],'não'] for k,v in CONNECTORS.items()]))])


OPS={'mudar':react136.mudar,'arquivos':react136.arquivos,'project':project,'sign':sign_event,'receive':receive,'push':push,'cancel':cancel,'decide':decide,'detail':detail,'download':download,'candidate':candidate,'fixture':fixture,'activate':activate,'preview':preview,'contract':contract,'event':event_sample}
READS=('sign','arquivos','detail','download','preview','contract','event')
