"""Etapa 113 · construtor de relatórios e painéis. Não há SQL: a definição escolhe fontes, colunas e fórmulas de uma lista.
O acesso é o de quem lê, no momento da leitura. Relatório compartilhado não leva junto a permissão de quem criou."""
import ast,base64,copy,statistics as st,time
from datetime import datetime,timedelta
import evo,metr113 as M,pdf113,people,sla102
from catalog import digest,require
import ambiente

AREA='Relatórios e painéis';GRAIN=['dia','semana','mês'];OP=['igual','diferente','contém','maior que','menor que','preenchido','vazio','últimos dias'];CHART=['nenhum','barras','linha','indicador'];FORMAT=['PDF','XLSX','CSV'];EVERY={'diária':1,'semanal':7,'mensal':30};MAXROWS=500;CACHE={};TTL=60
FUN={'soma':lambda v:sum(v),'media':lambda v:sum(v)/len(v) if v else None,'mediana':lambda v:st.median(v) if v else None,'p95':lambda v:M.quantile(v,.95),'minimo':lambda v:min(v) if v else None,'maximo':lambda v:max(v) if v else None}


# ---------- Fórmulas ----------
def compile_(text,cols):
    """Só contas, números e funções da lista. Nome desconhecido, atributo ou chamada fora dela é recusado."""
    require(isinstance(text,str) and 0<len(text)<=200,422,'Fórmula de 1 a 200 caracteres')
    try:t=ast.parse(text,mode='eval').body
    except (SyntaxError,ValueError,RecursionError):require(False,422,'Fórmula inválida: '+text[:60])
    require(sum(1 for _ in ast.walk(t))<=60,422,'Fórmula longa demais');by={c['name']:c for c in cols}
    def go(n):
        if isinstance(n,ast.Constant) and type(n.value) in (int,float) and abs(n.value)<=1e9:return lambda R:n.value
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.USub):f=go(n.operand);return lambda R:None if (v:=f(R)) is None else -v
        if isinstance(n,ast.BinOp) and type(n.op) in (ast.Add,ast.Sub,ast.Mult,ast.Div):
            a,b,o=go(n.left),go(n.right),type(n.op)
            def calc(R):
                p,q=a(R),b(R)
                # Denominador zero é ausência de dado.
                if p is None or q is None or o is ast.Div and q==0:return None
                return p+q if o is ast.Add else p-q if o is ast.Sub else p*q if o is ast.Mult else p/q
            return calc
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and not n.keywords:
            f=n.func.id;A=[a.id if isinstance(a,ast.Name) else a.value if isinstance(a,ast.Constant) and isinstance(a.value,str) else None for a in n.args];col=A[0] if A else None
            if f=='contagem' and not A:return len
            require(col in by and isinstance(n.args[0],ast.Name),422,f'Coluna desconhecida em {f}')
            if f=='distintos' and len(A)==1:return lambda R:len({r[col] for r in R if r[col] is not None})
            if f=='preenchidos' and len(A)==1:return lambda R:sum(r[col] is not None for r in R)
            if f=='contar_se' and len(A)==2 and isinstance(A[1],str):return lambda R:sum(r[col]==A[1] for r in R)
            require(f in FUN and len(A)==1,422,'Função desconhecida: '+f);require(by[col]['type']=='número',422,f'{f} exige coluna numérica');return lambda R:FUN[f]([r[col] for r in R if r[col] is not None])
        require(False,422,'Trecho não permitido na fórmula')
    return go(t)


# ---------- Definição ----------
def columns(b):
    S=M.SOURCES;require(b.get('source') in S,422,'Fonte desconhecida');C=list(S[b['source']]['cols'])
    if b.get('join'):
        require((b['source'],b['join']) in M.JOINS,422,'Relação não validada: ela repetiria linhas ou não existe');have={c['name'] for c in C};C+=[c for c in S[b['join']]['cols'] if c['name'] not in have]
    return C
def clean(d):
    require(isinstance(d,dict),422,'Definição inválida');s=lambda k,n,o=d:evo.mask(str(o.get(k) or ''))[:n].strip();B=d.get('blocks');require(isinstance(B,list) and 1<=len(B)<=6,422,'Use de 1 a 6 blocos');out=[]
    for b in B:
        require(isinstance(b,dict),422);C=columns(b);by={c['name']:c for c in C};dims=[]
        for g in (b.get('dims') or [])[:4]:
            g=g if isinstance(g,dict) else dict(col=g);require(g.get('col') in by,422,'Dimensão desconhecida');require(not g.get('grain') or g['grain'] in GRAIN and by[g['col']]['type']=='data',422,'Período só vale para data');dims.append(dict(col=g['col'],grain=g.get('grain') or ('dia' if by[g['col']]['type']=='data' else '')))
        ms=[]
        for m in (b.get('measures') or [])[:8]:require(isinstance(m,dict),422);compile_(m.get('expr'),C);ms.append(dict(name=s('name',40,m) or m['expr'][:40],expr=m['expr']))
        require(ms,422,'Inclua ao menos um cálculo');require(len({m['name'] for m in ms})==len(ms),422,'Dois cálculos com o mesmo nome');fs=[]
        for f in (b.get('filters') or [])[:8]:
            require(isinstance(f,dict) and f.get('col') in by and f.get('op') in OP,422,'Filtro inválido');v=f.get('value');t=by[f['col']]['type']
            if f['op'] in ('maior que','menor que','últimos dias'):
                try:v=float(v)
                except (TypeError,ValueError):require(False,422,'Filtro exige número')
                require(t==('data' if f['op']=='últimos dias' else 'número'),422,'Filtro incompatível com a coluna')
            elif f['op'] in ('igual','diferente','contém'):require(isinstance(v,(str,int,float)) and str(v)!='',422,'Informe o valor do filtro')
            fs.append(dict(col=f['col'],op=f['op'],value=v))
        p=b.get('pivot') or '';require(not p or p in by and p not in [g['col'] for g in dims] and by[p]['type']!='data' and dims,422,'Coluna da tabela dinâmica inválida');c=b.get('chart') or 'nenhum';require(c in CHART,422,'Gráfico inválido');out.append(dict(title=s('title',80,b) or M.SOURCES[b['source']]['label'],source=b['source'],join=b.get('join') or '',dims=dims,measures=ms,filters=fs,pivot=p,chart=c,total=b.get('total') is not False,limit=b.get('limit') if type(b.get('limit')) is int and 1<=b['limit']<=MAXROWS else 50))
    t=s('title',80);require(len(t)>=3,422,'Título de 3 a 80 caracteres');return dict(title=t,header=s('header',80),footer=s('footer',90),logo=d.get('logo') is not False,landscape=d.get('landscape') is True,blocks=out)


# ---------- Consulta ----------
def key_of(r,g):
    v=r[g['col']]
    if v is None:return 'sem dado'
    if g['grain']:return v.strftime('%Y-%m-%d') if g['grain']=='dia' else v.strftime('%G-S%V') if g['grain']=='semana' else v.strftime('%Y-%m')
    return v
def keep(r,f,now):
    v,o,w=r[f['col']],f['op'],f['value']
    if o=='preenchido':return v is not None
    if o=='vazio':return v is None
    if v is None:return False
    if o=='últimos dias':return now-timedelta(days=w)<=v<=now
    if o=='maior que':return v>w
    if o=='menor que':return v<w
    a,b=str(v).casefold(),str(w).casefold();return a==b if o=='igual' else a!=b if o=='diferente' else b in a
def rows_of(x,b,public=False,extra=()):
    R=M.load(x,b['source'],public);n=len(R)
    if b['join']:
        k=M.JOINS[b['source'],b['join']];J={};blank={c['name']:None for c in M.SOURCES[b['join']]['cols']}
        for r in M.load(x,b['join'],public):require(r[k] not in J,409,'A relação repetiria linhas: chave duplicada em '+b['join']);J[r[k]]=r
        R=[{**blank,**J.get(r[k],{}),**r} for r in R];require(len(R)==n,409,'A junção mudou a quantidade de linhas')
    now=datetime.now(people.tz());return [r for r in R if all(keep(r,f,now) for f in [*b['filters'],*extra])]
def rnd(v):return round(v,2) if type(v) is float else v
def run(x,b,public=False,extra=()):
    """Total calculado sobre todas as linhas, nunca pela soma de médias ou de arredondados."""
    C=columns(b);label={c['name']:c['label'] for c in C};R=rows_of(x,b,public,extra);F=[(m['name'],compile_(m['expr'],C)) for m in b['measures']];G={}
    for r in R:G.setdefault(tuple(key_of(r,g) for g in b['dims']),[]).append(r)
    if not b['dims'] and not G:G={():[]}
    time_first=bool(b['dims'] and b['dims'][0]['grain']);order=sorted(G,key=lambda k:tuple(map(str,k)) if time_first else (-len(G[k]),tuple(map(str,k))));cols=[label[g['col']]+(f" ({g['grain']})" if g['grain'] else '') for g in b['dims']]
    if b['pivot']:
        P=sorted({str(r[b['pivot']]) if r[b['pivot']] is not None else 'sem dado' for r in R});require(len(P)<=12,422,'A tabela dinâmica passa de 12 colunas');name,f=F[0];pv=lambda S,p:[r for r in S if (str(r[b['pivot']]) if r[b['pivot']] is not None else 'sem dado')==p];cols+=P+[name+' (total)'];rows=[[*k,*(rnd(f(pv(G[k],p))) if pv(G[k],p) else 0 if b['measures'][0]['expr']=='contagem()' else None for p in P),rnd(f(G[k]))] for k in order];total=['Total']+['']*(len(b['dims'])-1)+[rnd(f(pv(R,p))) for p in P]+[rnd(f(R))]
    else:cols+=[n for n,_ in F];rows=[[*k,*(rnd(f(G[k])) for _,f in F)] for k in order];total=(['Total']+['']*(len(b['dims'])-1) if b['dims'] else [])+[rnd(f(R)) for _,f in F]
    nd=len(b['dims']);cut=len(rows)>b['limit'];used=[g['col'] for g in b['dims']]+[c['name'] for c in C if any(c['name'] in m['expr'] for m in b['measures'])]
    return dict(title=b['title'],columns=cols,rows=rows[:b['limit']],total=total if b['total'] and b['dims'] else None,dims=nd,chart=b['chart'],groups=len(rows),cut=cut,sample=len(R),missing={label[k]:n for k in dict.fromkeys(used) if (n:=sum(r[k] is None for r in R))},masked=any(v==M.HIDDEN for r in rows for v in r[:nd]),updated=datetime.now(people.tz()).strftime('%d/%m/%Y %H:%M'))
def cached(x,b,public=False,extra=()):
    """Chave com organização, função, pessoa e versão dos dados: ninguém recebe resultado feito com outra permissão."""
    k=(str(x.org),x.project,evo.ENV,x.job,x.actor,x.version,public,digest([b,list(extra)]));h=CACHE.get(k)
    if h and h[0]>time.time():return dict(copy.deepcopy(h[1]),cached=True)
    if len(CACHE)>200:CACHE.clear()
    r=run(x,b,public,extra);CACHE[k]=(time.time()+TTL,copy.deepcopy(r));return dict(r,cached=False)


# ---------- Ciclo do relatório ----------
def version(x,rid,n):return x.get('versao',f'{rid}@{n}')
def write(x,rep,d,why,**k):
    n=rep['last']+1;rep=x.save('relatorio',dict(rep,last=n,name=d['title']),why);x.save('versao',dict(id=f"{rep['id']}@{n}",report=rep['id'],number=n,definition=d,hash=digest(d),state='Rascunho',author=x.actor,**k),why);return rep
def save_report(x):
    x.check('Editar');d=clean(x.args.get('definition'));i=x.args.get('id');rep=x.get('relatorio',str(i)) if i else x.save('relatorio',dict(name=d['title'],live=0,last=0,past=[]),'criar relatório');rep=write(x,rep,d,'gravar versão');return dict(id=rep['id'],versao=rep['last'])
def copy_report(x):
    x.check('Editar');r,v=visible(x,x.text('id',20));d=dict(v['definition'],title=('Cópia de '+v['definition']['title'])[:80]);n=write(x,x.save('relatorio',dict(name=d['title'],live=0,last=0,past=[]),'copiar relatório'),d,'copiar versão');return dict(id=n['id'])
def checks(x,d):
    """Conferência automática. Refaz a conta por outro caminho antes de comparar."""
    out=[];add=lambda n,ok,t:out.append(dict(item=n,situacao='ok' if ok else 'corrigir',detalhe=t))
    for b in d['blocks']:
        n=b['title'];S=M.SOURCES[b['source']]
        try:r=run(x,b)
        except Exception as e:add(n+' · definição',False,str(getattr(e,'detail',e))[:160]);continue
        add(n+' · definição e fonte',True,f"{S['label']}, responsável {S['owner']}, {len(b['measures'])} cálculo(s)");base=len([1 for r_ in M.load(x,b['source'])]);R=rows_of(x,dict(b,filters=[]));add(n+' · junção',len(R)==base,f'{base} linhas antes e {len(R)} depois')
        one=run(x,dict(b,dims=[],pivot='',measures=[dict(name='n',expr='contagem()')]));parts=sum(q[-1] for q in run(x,dict(b,pivot='',limit=MAXROWS,measures=[dict(name='n',expr='contagem()')]))['rows']);full=r['groups']<=MAXROWS;add(n+' · totais',not full or one['rows'][0][0]==parts==r['sample'],f"{r['sample']} linhas; soma dos grupos {parts}")
        add(n+' · nulos',True,'; '.join(f'{k}: {v} vazios' for k,v in r['missing'].items()) or 'nenhum vazio');add(n+' · fuso e arredondamento',True,f'{people.zone()}; duas casas só na exibição do resultado');add(n+' · atualização',True,'lida na consulta em '+r['updated']);add(n+' · legibilidade',len(r['columns'])<=10 and not r['cut'],f"{len(r['columns'])} colunas e {r['groups']} linhas"+(', com corte' if r['cut'] else ''))
        t=run(x,b,True);person={c['label'] for c in columns(b) if c['person']};leak=[c for i,c in enumerate(t['columns'][:t['dims']]) if c in person and any(q[i] not in (M.HIDDEN,'sem dado') for q in t['rows'])];add(n+' · acesso por linha e coluna',not leak,'pessoas mascaradas para quem não pode ver' if not leak else 'expõe '+', '.join(leak))
    return out
def submit(x):x.check('Editar');r=x.get('relatorio',x.text('id',20));v=version(x,r['id'],r['last']);require(v['state'] in ('Rascunho','Devolvida'),409,'Versão já enviada');x.save('versao',dict(v,state='Em revisão'),'enviar para revisão');return dict(conferencia=checks(x,v['definition']))
def qa(x):
    x.role('QA');r=x.get('relatorio',x.text('id',20));v=version(x,r['id'],r['last']);x.independent(v);require(v['state']=='Em revisão',409,'Versão fora de revisão');ok=x.pick('result',['aprovar','devolver'])=='aprovar';K=checks(x,v['definition']);bad=[k['item'] for k in K if k['situacao']!='ok'];require(not(ok and bad),409,'Corrija antes: '+', '.join(bad));x.save('versao',dict(v,state='Aprovada' if ok else 'Devolvida',checked=x.actor,note=x.text('note',300,3)),'revisar versão');return dict(conferencia=K)
def publish(x):
    x.role('Produto','Operações');r=x.get('relatorio',x.text('id',20));n=x.num('version',1,10**6,r['last']);v=version(x,r['id'],n);require(v['state'] in ('Aprovada','Publicada','Substituída'),409,'A versão precisa da aprovação de QA');require(v['hash']==digest(v['definition']),409,'A versão foi alterada')
    if r['live'] and r['live']!=n:o=version(x,r['id'],r['live']);x.save('versao',dict(o,state='Substituída'),'substituir versão')
    x.save('versao',dict(v,state='Publicada'),'publicar versão');x.save('relatorio',dict(r,live=n,past=[*r['past'],r['live']] if r['live'] and r['live']!=n else r['past']),'publicar relatório');return dict(publicada=n)
def rollback(x):r=x.get('relatorio',x.text('id',20));require(r['past'],409,'Não há versão publicada antes');n=r['past'][-1];x.args['version']=n;out=publish(x);r=x.get('relatorio',r['id']);x.save('relatorio',dict(r,past=r['past'][:-2]),'voltar versão');return dict(publicada=n)
def visible(x,rid,draft=False):
    r=x.get('relatorio',rid);x.check('Ler');n=r['last'] if draft or not r['live'] else r['live'];v=version(x,rid,n);require(v['state']=='Publicada' or v['author']==x.actor or x.job in ('QA','Produto'),403,'Relatório ainda não publicado');return r,v
def preview(x):
    d=clean(x.args.get('definition'));return dict(previa={f"{i}. {r['title']}":dict(registros=r['sample'],vazios=r['missing'] or 'nenhum',tabela=[dict(zip(r['columns'],q)) for q in r['rows'][:12]] or 'Sem linhas') for i,r in enumerate((run(x,b) for b in d['blocks']),1)})
def show(x):r,v=visible(x,x.text('id',20),x.args.get('draft') is True);return dict(relatorio=r['name'],versao=v['number'],blocos={f"{i}. {b['title']}":dict(tabela=[dict(zip(b['columns'],q)) for q in b['rows']+([b['total']] if b['total'] else [])] or 'Sem linhas',amostra=b['sample'],vazios=b['missing'] or 'nenhum',atualizado=b['updated']) for i,b in enumerate((cached(x,k) for k in v['definition']['blocks']),1)})


# ---------- Exportação e distribuição ----------
def render(x,d,fmt,name):
    B=[run(x,b) for b in d['blocks']];foot=lambda b:f"{b['sample']} registros · {b['updated']} · {people.zone()}"+(' · '+'; '.join(f'{k}: {n} vazios' for k,n in b['missing'].items()) if b['missing'] else '')+(f" · mostrando {len(b['rows'])} de {b['groups']} grupos" if b['cut'] else '')
    if fmt=='CSV':
        out=[]
        for b in B:out+=[[b['title']],b['columns'],*b['rows'],*([b['total']] if b['total'] else []),[foot(b)],[]]
        w=max(map(len,out));return name+'.csv',('\ufeff'+evo.to_csv(*(lambda L:(L[0],L[1:]))([r+['']*(w-len(r)) for r in out]))).encode()
    if fmt=='XLSX':return name+'.xlsx',evo.to_xlsx({f"{i} {b['title']}"[:28]:[b['columns'],*b['rows'],*([b['total']] if b['total'] else []),[],[foot(b)]] for i,b in enumerate(B,1)})
    return name+'.pdf',document(d,B,foot).bytes()
def document(d,B,foot):
    p=pdf113.Doc(d['title'],d['header'],d['footer'],d['logo'],d['landscape']);p.para(d['title'],16,True,8)
    for b in B:
        p.need(90);p.para(b['title'],11,True,2);n=b['dims'];data=[(' · '.join(map(str,r[:n])) or b['columns'][n],r[n]) for r in b['rows'] if type(r[n]) in (int,float)]
        if b['chart']=='indicador':
            for c,v in zip(b['columns'][n:],(b['total'] or b['rows'][0])[n:]):p.para(f'{c}: {pdf113.num(v)}',13,True,2)
        elif b['chart']!='nenhum' and data:p.para(b['columns'][n],8,False,2);p.bars(data[:12])
        if b['chart']!='indicador' or n:p.table(b['columns'],b['rows'],b['total'])
        p.para(foot(b),8,False,10)
    return p
def pack(x,v,fmt):n,c=render(x,v['definition'],fmt,'relatorio-'+v['report']+'-v'+str(v['number']));return dict(name=n,content=base64.b64encode(c).decode(),info=dict(versao=v['number'],sha256=__import__('hashlib').sha256(c).hexdigest(),acesso=f'{x.actor} · {x.job}'))
def levar(x):
    """O relatório publicado vai a um setor, e a leitura dele é entrega de uma equipe. Os números saem daqui, com o alcance de quem pede."""
    import percurso
    r,v=visible(x,x.text('id',20));linhas=[]
    for b in (cached(x,k) for k in v['definition']['blocks']):linhas+=[b['title'],' | '.join(map(str,b['columns'])),*[' | '.join('' if q is None else str(q) for q in l) for l in b['rows'][:40]]]
    return percurso.leva(x,'relatorio',f"{r['id']}@{v['number']}|{evo.now()[:10]}",'Leitura do relatório '+r['name'],('Escreva a leitura destes números, só com o que está aqui.\n'+'\n'.join(linhas))[:20000])
def export(x):x.check('Exportar');_,v=visible(x,x.text('id',20));return pack(x,v,x.pick('format',FORMAT,'PDF'))
def schedule(x):
    x.role('Produto','Operações');r=x.get('relatorio',x.text('id',20));require(r['live'],409,'Publique antes de distribuir');to=x.many('to',[p for p in evo.access.jobs(x.project) if p!='Agente']);require(to,422,'Escolha ao menos uma pessoa');e=x.pick('every',list(EVERY),'semanal');return dict(id=x.save('agenda',dict(report=r['id'],to=to,every=e,format=x.pick('format',FORMAT,'PDF'),next=time.time(),active=True),'agendar envio')['id'])
def unschedule(x):x.role('Produto','Operações');a=x.get('agenda',x.text('id',20));x.save('agenda',dict(a,active=False),'encerrar envio')
def as_person(x,who,fn):
    """Confere o acesso atual de cada destinatário e gera com a visão dele. Depois volta ao contexto de quem opera."""
    try:
        y=evo.Ctx(x.c,x.org,x.project,who,AREA,{},x.version,x.log);y.check('Ler');y.check('Exportar');return fn(y),''
    except Exception as e:
        if type(e).__name__!='HTTPException':raise
        return None,str(e.detail)[:160]
    finally:evo.backlog.context(x.c,x.project,x.actor)
def deliver(x):
    """Entrega vencida agora. Não guarda o arquivo: quem recebe baixa pelo portal, com nova conferência de acesso."""
    x.role('Produto','Operações');now=time.time()+(x.num('ahead',0,400*86400,0) if ambiente.trial() else 0);out=[]
    for a in list(x.items('agenda').values()):
        if not a['active'] or a['next']>now or x.args.get('id') and a['id']!=x.args['id']:continue
        r=x.get('relatorio',a['report'])
        for p in a['to']:
            ok,why=as_person(x,p,lambda y:digest(pack(y,visible(y,r['id'])[1],a['format'])['content']));e=x.save('entrega',dict(schedule=a['id'],report=r['id'],version=r['live'],to=p,format=a['format'],state='Disponível' if ok else 'Recusada',reason=why,hash=ok or ''),'distribuir relatório');out.append(dict(pessoa=p,situacao=e['state'],motivo=why))
            if ok:sla102.notice(x.of(sla102.AREA),'bi113'+e['id'],p,f"Relatório {r['name']} disponível em {AREA}",r['id'])
        x.save('agenda',dict(a,next=max(now,a['next'])+EVERY[a['every']]*86400),'marcar próximo envio')
    return dict(entregas=out or 'Nada vencido')
def receive(x):x.check('Exportar');e=x.get('entrega',x.text('id',20));require(e['to']==x.actor and e['state']=='Disponível',404,'Entrega indisponível');visible(x,e['report']);return pack(x,version(x,e['report'],e['version']),e['format'])


# ---------- Painéis ----------
def panel_save(x):
    x.check('Editar');W=x.args.get('widgets');require(isinstance(W,list) and 1<=len(W)<=12,422,'Use de 1 a 12 quadros');out=[]
    for w in W:
        require(isinstance(w,dict),422);r=x.get('relatorio',str(w.get('report')));require(r['live'],409,'Só relatório publicado entra no painel');v=version(x,r['id'],r['live']);b=w.get('block',0);require(type(b) is int and 0<=b<len(v['definition']['blocks']),422,'Bloco inexistente');require(w.get('width',1) in (1,2,3),422,'Largura de 1 a 3');out.append(dict(id=evo.new(),report=r['id'],block=b,width=w.get('width',1)))
    i=x.args.get('id');old=x.get('painel',str(i)) if i else None;require(not old or old['author']==x.actor or x.job=='Produto',403,'Só quem criou ou Produto altera');p=x.save('painel',dict(**({'id':old['id'],'author':old['author'],'created':old['created']} if old else {}),name=x.text('name',60,3),widgets=out,rev=(old or {}).get('rev',0)+1),'gravar painel');return dict(id=p['id'])
def panel_add(x):
    p=x.get('painel',x.text('id',20));r,b=x.text('block',30,3).split('#') if '#' in str(x.args.get('block')) else (None,None);require(r and b.isdigit(),422,'Escolha o bloco');x.args.update(name=p['name'],widgets=[dict(report=w['report'],block=w['block'],width=w['width']) for w in p['widgets']]+[dict(report=r,block=int(b),width=x.num('width',1,3,1))]);return panel_save(x)
def panel_move(x):
    """Mesma operação para arrastar e para os botões. A revisão evita sobrepor a mudança de outra pessoa."""
    x.check('Editar');p=x.get('painel',x.text('id',20));require(p['author']==x.actor or x.job=='Produto',403,'Só quem criou ou Produto altera');require(x.args.get('rev')==p['rev'],409,'O painel mudou. Atualize');W=list(p['widgets']);i=next((k for k,w in enumerate(W) if w['id']==x.args.get('widget')),None);require(i is not None,404,'Quadro inexistente');w=W.pop(i);w=dict(w,width=x.num('width',1,3,w['width']));W.insert(x.num('to',0,len(W),min(i,len(W))),w);x.save('painel',dict(p,widgets=W,rev=p['rev']+1),'mover quadro')
def panel(x,p,days=0,tv=False):
    """Filtro de período vale para todos os quadros cuja fonte tem data. Na TV toda pessoa sai mascarada e não há detalhamento."""
    out=[]
    for w in p['widgets']:
        r=x.items('relatorio').get(w['report']);v=r and r['live'] and version(x,r['id'],r['live']);b=v and w['block']<len(v['definition']['blocks']) and v['definition']['blocks'][w['block']]
        if not b:out.append(dict(id=w['id'],title='Relatório retirado',width=w['width'],error='Escolha outro bloco'));continue
        date=next((c['name'] for c in M.SOURCES[b['source']]['cols'] if c['type']=='data'),None);extra=[dict(col=date,op='últimos dias',value=days)] if days and date else [];out.append(dict(cached(x,b,tv,extra),id=w['id'],width=w['width'],report=r['id'],block=w['block'],filtered=bool(extra) or not days))
    return out
def drill(x):
    """Linhas que formam um grupo, só com o que a pessoa já pode ver."""
    _,v=visible(x,x.text('id',20));B=v['definition']['blocks'];b=B[x.num('block',0,len(B)-1,0)];k=x.args.get('group');require(isinstance(k,list) and len(k)==len(b['dims']),422,'Grupo inválido');d=x.num('days',0,3650,0);date=next((c['name'] for c in M.SOURCES[b['source']]['cols'] if c['type']=='data'),None);R=[r for r in rows_of(x,b,extra=[dict(col=date,op='últimos dias',value=d)] if d and date else []) if [str(key_of(r,g)) for g in b['dims']]==[str(q) for q in k]];C=columns(b)[:12]
    return dict(grupo=' · '.join(map(str,k)) or 'tudo',linhas=len(R),registros=[{c['label']:(r[c['name']].strftime('%d/%m/%Y %H:%M') if isinstance(r[c['name']],datetime) else r[c['name']]) for c in C} for r in R[:50]] or 'Sem linhas',aviso=f'Mostrando 50 de {len(R)}' if len(R)>50 else '')


# ---------- Modelos prontos ----------
m=lambda name,expr:dict(name=name,expr=expr)
MODELS=[dict(title='Capacidade e filas',header='Uso interno',footer='Dados do laboratório',landscape=False,blocks=[dict(title='Demandas por raia e estado',source='demandas',dims=['raia'],pivot='estado',measures=[m('Demandas','contagem()')],chart='nenhum'),dict(title='Tempo de entrega por prioridade',source='demandas',dims=['prioridade'],measures=[m('Concluídas','preenchidos(concluido)'),m('Lead time mediano (h)','mediana(lead_h)'),m('Cycle time mediano (h)','mediana(ciclo_h)')],chart='barras'),dict(title='Chamados por nível',source='chamados',dims=['nivel'],measures=[m('Chamados','contagem()'),m('Abertos',"contar_se(situacao,'Aberto')"),m('Horas medianas','mediana(horas)')],chart='barras')]),
 dict(title='Qualidade de código e releases',header='Uso interno',footer='Dados do laboratório',landscape=False,blocks=[dict(title='Execuções de CI',source='execucoes',dims=['situacao'],measures=[m('Execuções','contagem()'),m('Duração média (s)','media(segundos)'),m('Etapas com falha','soma(etapas_com_falha)')],chart='barras'),dict(title='Publicações por ambiente',source='publicacoes',join='artefatos',dims=['ambiente'],measures=[m('Publicações','contagem()'),m('Com falha',"contar_se(falhou,'sim')"),m('Taxa de falha (%)',"100*contar_se(falhou,'sim')/contagem()")],chart='barras'),dict(title='Defeitos por situação',source='defeitos',dims=['situacao'],measures=[m('Defeitos','contagem()'),m('Commits distintos','distintos(commit)')],chart='nenhum')]),
 dict(title='Incidentes GLPI com SLA',header='Uso interno',footer='Dados do laboratório',landscape=True,blocks=[dict(title='Chamados por prioridade',source='chamados',join='prazos',dims=['prioridade'],measures=[m('Chamados','contagem()'),m('Com SLA','preenchidos(violado)'),m('Violados',"contar_se(violado,'sim')"),m('Violação (%)',"100*contar_se(violado,'sim')/preenchidos(violado)"),m('Solução média (min)','media(solucao_min)')],chart='barras'),dict(title='Chamados por responsável',source='chamados',dims=['responsavel'],pivot='situacao',measures=[m('Chamados','contagem()')],chart='nenhum'),dict(title='Aberturas por dia',source='chamados',dims=[dict(col='aberto',grain='dia')],measures=[m('Chamados','contagem()')],chart='linha')])]
def models(x):
    x.check('Editar');out=[]
    for d in MODELS:
        if not any(r['name']==d['title'] for r in x.items('relatorio').values()):r=write(x,x.save('relatorio',dict(name=d['title'],live=0,last=0,past=[]),'criar modelo'),clean(d),'criar modelo');x.save('versao',dict(version(x,r['id'],1),state='Em revisão'),'enviar para revisão');out.append(d['title'])
    return dict(criados=out or 'Os três modelos já existem')


def view(x):
    F=evo.field;R=sorted(x.items('relatorio').values(),key=lambda r:r['at'],reverse=True);V=x.items('versao');P=sorted(x.items('painel').values(),key=lambda p:p['at'],reverse=True);cur=next((p for p in P if p['id']==x.args.get('panel')),P[0] if P else None);days=x.args.get('days');days=days if type(days) is int and 0<=days<=3650 else 0;tv=x.args.get('tv') is True;edit=x.can('Editar')
    W=cur and dict(name='Painel',id=cur['id'],title=cur['name'],rev=cur['rev'],widgets=panel(x,cur,days,tv),days=days,tv=tv,panels=[dict(id=p['id'],name=p['name']) for p in P],can=edit and not tv and (cur['author']==x.actor or x.job=='Produto'))
    # Modo TV devolve só os quadros agregados; nada do restante da tela vai para o navegador.
    if tv:return dict(title=AREA,intro='',sections=[evo.section('Painel',widget=W)] if W else [])
    cards=[]
    for r in R[:24]:
        v=V[f"{r['id']}@{r['last']}"];e=dict(id=r['id']);see=v['state']=='Publicada' or r['live'] or v['author']==x.actor or x.job in ('QA','Produto')
        if not see:continue
        acts=[evo.action('show','Ver',**e),evo.action('copy_report','Copiar',**e)] if edit else [evo.action('show','Ver',**e)];fm=[evo.form('export','Exportar',F('format','Formato','text',FORMAT,'PDF'),extra=e)]
        if r['live'] and edit:acts.append(evo.action('levar','Levar a um setor',**e))
        if v['state'] in ('Rascunho','Devolvida') and edit:acts.append(evo.action('submit','Enviar para revisão',**e))
        if v['state']=='Em revisão' and x.job=='QA' and v['author']!=x.actor:fm.append(evo.form('qa','Revisar',F('result','Decisão','text',['aprovar','devolver']),F('note','Motivo'),extra=e))
        if x.job in ('Produto','Operações'):
            if v['state']=='Aprovada':acts.append(evo.action('publish','Publicar',True,**e))
            if r['past']:acts.append(evo.action('rollback','Voltar versão',True,**e))
            if r['live']:fm.append(evo.form('schedule','Distribuir',F('to','Pessoas','multi',[p for p in evo.access.jobs(x.project) if p!='Agente']),F('every','Frequência','text',list(EVERY),'semanal'),F('format','Formato','text',FORMAT,'PDF'),extra=e))
        cards.append(evo.card(r['name'],', '.join(b['title'] for b in v['definition']['blocks']),f"Publicada: v{r['live']}" if r['live'] else 'Sem versão publicada',v.get('note') and 'QA: '+v['note'],badge=f"v{r['last']} · {v['state']}",key=r['id'],actions=acts,forms=fm))
    live=[r for r in R if r['live']];blocks=[dict(id=f"{r['id']}#{i}",name=f"{r['name']} · {b['title']}") for r in live for i,b in enumerate(version(x,r['id'],r['live'])['definition']['blocks'])];mine=[e for e in x.items('entrega').values() if e['to']==x.actor or x.job in ('Produto','Operações')][-8:];name={r['id']:r['name'] for r in R}
    S=[evo.section('Painel',widget=W,forms=[evo.form('panel_add','Incluir quadro',F('block','Bloco','text',blocks),F('width','Largura de 1 a 3','number',value=1),extra=dict(id=cur['id']))] if W['can'] else [])] if W else []
    if edit and live:S.append(evo.section('Novo painel',open=not W,widget=dict(name='NovoPainel',blocks=blocks)))
    S+=[evo.section('Relatórios',cards=cards,forms=[evo.form('models','Criar os três modelos')] if edit else [])]
    if edit:S.append(evo.section('Construtor','Escolha a fonte, os grupos e os cálculos. Não aceita SQL.',open=False,widget=dict(name='Construtor',sources={k:dict(label=s['label'],columns=s['cols'],joins=[b for a,b in M.JOINS if a==k]) for k,s in M.SOURCES.items()},ops=OP,charts=CHART,grains=GRAIN,reports=[dict(id=r['id'],name=r['name'],definition=V[f"{r['id']}@{r['last']}"]['definition']) for r in R[:24] if V[f"{r['id']}@{r['last']}"]['author']==x.actor])))
    S.append(evo.section('Distribuição','O acesso de cada pessoa é conferido no envio e de novo ao baixar.',open=False,cards=[evo.card(name.get(a['report'],'Relatório'),', '.join(a['to']),a['format'],'Próximo envio: '+time.strftime('%d/%m/%Y',time.localtime(a['next'])),badge=a['every'],key=a['id'],actions=[evo.action('unschedule','Encerrar envio',True,id=a['id'])] if x.job in ('Produto','Operações') else []) for a in evo.novos(x.items('agenda').values()) if a['active'] and (x.job in ('Produto','Operações') or x.actor in a['to'])]+[evo.card('Entrega: '+name.get(e['report'],''),'Para '+e['to'],e['reason'],badge=e['state'],key=e['id'],actions=[evo.action('receive','Baixar',id=e['id'])] if e['to']==x.actor and e['state']=='Disponível' else []) for e in reversed(mine)],forms=[evo.form('deliver','Entregar o que venceu')] if x.job in ('Produto','Operações') else []))
    return dict(title=AREA,intro='Relatórios e painéis com as fontes autorizadas do projeto. Pessoas aparecem só para quem pode vê-las.',sections=S)


OPS={k:globals()[k] for k in ('save_report','copy_report','submit','qa','publish','rollback','preview','show','export','schedule','unschedule','deliver','receive','levar','panel_save','panel_add','panel_move','drill','models')}
READS=('preview','show','export','receive','drill')
