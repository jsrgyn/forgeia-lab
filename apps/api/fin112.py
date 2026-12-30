"""Etapa 112 · consumo, orçamento e cache. O razão deriva dos registros de origem: cada requisição ou reserva entra uma vez.
Medido, estimado e desconhecido nunca se misturam. O limite daqui é preventivo; a cobrança final é a do fornecedor."""
import calendar,time
import evo,obs103,mem107,motor103 as motor,people
from catalog import digest,require

AREA='Custos e orçamento';SCOPES=['Organização','Setor','Funcionalidade','Fornecedor','Agente','Tarefa','Sessão'];KINDS=['inferência','embeddings','reranking','ferramenta','sombra','avaliação','agente externo','infraestrutura','mídia'];MODEL=('inferência','embeddings','reranking','sombra','avaliação')
UNITS=['chamada','hora'];CUR=['BRL','USD'];MEASURE=['medido','estimado'];OUTPUT=500;TTL=900
class Refused(Exception):pass


# ---------- Razão ----------
def chain(x,refs=None,feature='',provider='',job=None):
    r=refs or {};return {k:str(v) for k,v in dict(Organização=x.project,Setor=job or x.job,Funcionalidade=feature,Fornecedor=provider,Agente=r.get('agente'),Tarefa=r.get('demanda') or r.get('tarefa'),Sessão=r.get('sessao'),Conexão=r.get('conexao'),Execução=r.get('execucao')).items() if v}
def ledger(x):
    """Requisição de IA vem da 103; reserva ligada a uma requisição não soma de novo."""
    out=[]
    for r in obs103.contas(x).values():
        u=r['usage'];out.append(dict(id=r['id'],ts=r['ts'],scope=chain(x,r['refs'],r['feature'],r['provider'],r.get('sector') or 'não informado'),money=u['custos'],tokens=u['entrada']+u['saida'],calls=u['chamadas'],seconds=r['ms']/1000,unknown=u['sem_tarifa'],measure='estimado' if u.get('estimadas',u['chamadas']) else 'medido',kind='avaliação' if r['feature']=='avaliação' else 'inferência',provider=r['provider'] or 'nenhum',model=r['model'] or 'nenhum',rework=bool(r['refs'].get('retrabalho')),extra=max(0,r['attempts']-1),cached=r['cached'],saved=r.get('saved') or {},status=r['status']))
    for r in x.items('reserva',AREA).values():
        if r['state']=='Liberada':continue
        u=r['used'] or r['est'];out.append(dict(id=r['id'],ts=r['ts'],scope=r['scope'],money=u['money'] or {},tokens=u['tokens'],calls=1,seconds=u['seconds'],unknown=int(u['money'] is None),measure='medido' if r['measure']=='medido' else 'estimado',kind=r['kind_'],provider=r['provider'],model=r['item'],rework=r['rework'],extra=0,cached=False,saved=u.get('saved') or {},status=r['state']))
    return out
def price(x,kind,provider,item,inp,out,cached,seconds,at):
    """Custo na tarifa vigente em `at`, ou None quando falta preço. Desconhecido não vira zero."""
    if kind in MODEL:
        p=obs103.price(x,provider,item,at);return p and {p['currency']:round(((inp-cached)*p['input']+cached*p['cached']+out*p['output'])/1e6,8)}
    P=[p for p in x.items('preco',AREA).values() if (p['provider'],p['item'])==(provider,item) and p['since']<=at]
    if not P:return None
    p=max(P,key=lambda p:p['since']);return {p['currency']:round(p['value']*(1 if p['unit']=='chamada' else seconds/3600),8)}
def clean(x):return evo.Ctx(x.c,x.org,x.project,x.actor,AREA,{},x.version,x.log)
def whole(x):
    """Razão da fábrica inteira, só para somar contra os tetos. Leitura à parte: nada daqui fica na memória do pedido nem vai para a tela."""
    return evo.access.aberta(x.c,lambda:ledger(clean(x)))
def limits(x):return list(evo.access.aberta(x.c,lambda:clean(x).items('limite')).values())
def month(at=None):t=time.localtime(at or time.time());return time.mktime((t.tm_year,t.tm_mon,1,0,0,0,0,0,-1))
def matches(l,scope):return l['key'] in ('*',scope.get(l['scope_'])) and l['scope_'] in scope
def used(l,rows,scope,now=None):
    """Gasto do limite. A chave * vale para cada item separadamente: cada sessão herda o mesmo teto com saldo próprio."""
    since=month(now) if l['period']=='mês' else 0;R=[r for r in rows if r['ts']>=since and r['scope'].get(l['scope_'])==scope.get(l['scope_'])]
    return dict(money=round(sum(r['money'].get(l['currency'],0) for r in R),8),tokens=sum(r['tokens'] for r in R),calls=sum(r['calls'] for r in R),seconds=round(sum(r['seconds'] for r in R),3),unknown=sum(r['unknown'] for r in R))
def room(x,scope,est,extra=None,rows=None):
    """Confere todos os limites da cadeia. Devolve o motivo da recusa, ou vazio. O menor saldo manda."""
    import escopos
    L=[l for l in limits(x) if l['active'] and matches(l,scope)];why=escopos.spending(x,scope,est,rows)
    if why or not L:return why,L
    rows=whole(x) if rows is None else rows;hit=[]
    for l in L:
        u=used(l,rows,scope);name=f"{l['scope_']} {l.get('nome') or scope[l['scope_']]}"
        for k,label in (('money',l['currency']),('tokens','tokens'),('calls','chamadas'),('seconds','segundos')):
            if l[k] is None:continue
            e=est[k]
            if k=='money':
                if e is None or set(e)-{l['currency']}:
                    if l['strict']:return f"{name}: custo desconhecido em {l['currency']} com teto obrigatório",L
                    e={}
                e=e.get(l['currency'],0)
            now=u[k]+(extra or {}).get(k,0)
            if now+e>l[k]+1e-9:warn(x,l,scope[l['scope_']],k,100);return f"{name}: {label} {now+e:g} passaria do teto de {l[k]:g}",L
            pct=100*(now+e)/l[k] if l[k] else 100
            if marks:=[a for a in l.get('avisos') or [l['alert']] if pct>=a]:hit.append((l,scope[l['scope_']],k,round(pct,1),max(marks)))
    for l,key,k,pct,at in hit:warn(x,l,key,k,pct,at)
    return '',L
def warn(x,l,key,k,pct,at=None):
    """Um aviso por marca e por período. A recusa por teto cheio avisa como 100%."""
    at=at or (100 if l.get('avisos') else l['alert']);i=digest([l['id'],key,k,month() if l['period']=='mês' else 0,*([at] if l.get('avisos') else [])])[:20]
    if i not in x.items('alerta',AREA):x.save('alerta',dict(id=i,limit=l['id'],title=f"{l['scope_']} {l.get('nome') or key}",measure=k,pct=pct,at_pct=at),'avisar consumo',AREA)
def gate(x,t,feature,refs,cfg):
    """Confere o saldo antes de cada tentativa do modelo e devolve o limite de saída. A trava da organização torna conferência e registro um só passo."""
    y=x.of(AREA);m=motor.MODELS[cfg['model']];scope=chain(x,refs,feature,m['provider'])
    import escopos
    if not any(l['active'] and matches(l,scope) for l in limits(y)) and not evo.access.aberta(x.c,lambda:escopos.capped(x.c)):return None
    rows=whole(y)
    def before(n,inp):
        done=obs103.money(x,t.spans,t.at);spent=dict(tokens=done['entrada']+done['saida'],calls=done['chamadas'],seconds=0);est=lambda out:dict(money=price(y,'inferência',m['provider'],cfg['model'],inp,out,0,0,time.time()),tokens=inp+out,calls=1,seconds=1)
        # Soma o que esta mesma requisição já gastou em tentativas anteriores.
        prior=[dict(ts=time.time(),scope=scope,money=done['custos'],tokens=spent['tokens'],calls=spent['calls'],seconds=(time.perf_counter()-t.t0),unknown=0)]
        why='';
        for out in (OUTPUT,200,80):
            why,_=room(y,scope,est(out),rows=rows+prior)
            if not why:return out
        raise Refused(('Orçamento: ' if n==1 else f'Orçamento na tentativa {n}: ')+why)
    return before


# ---------- Reserva para chamadas fora da transação ----------
def hold(x,kind,provider,item,inp=0,out=0,seconds=0,refs=None,key='',value=False,feature='',rework=False,plataforma=False):
    """`plataforma`: a chamada é feita e acertada aqui dentro. A pessoa que a pediu não mexe nesse valor."""
    y=x if x.area==AREA else x.of(AREA);k=digest([x.actor,key]) if key else '';old=k and next((r for r in y.items('reserva').values() if r['key']==k),None)
    if old:return old,True
    at=time.time();est=dict(money=price(y,kind,provider,item,inp,out,0,seconds,at) if value is False else value,tokens=inp+out,calls=1,seconds=seconds);scope=chain(x,refs,feature or kind,provider);why,L=room(y,scope,est);require(not why,409,'Orçamento: '+why)
    return y.save('reserva',dict(kind_=kind,provider=provider,item=item,scope=scope,est=est,used=None,measure='',ts=at,until=at+TTL,state='Reservada',key=k,rework=rework,charged=None,plataforma=plataforma),'reservar saldo'),False
def da_execucao(x,chave):
    """O que um trabalho já reservou ou gastou, inclusive nas tentativas sem resposta: (valor por moeda, tokens)."""
    money={};tokens=0
    for r in x.of(AREA).items('reserva').values():
        if r['scope'].get('Execução')!=chave or r['state']=='Liberada':continue
        u=r['used'] or r['est'];tokens+=u['tokens'];add(money,u['money'] or {})
    return money,tokens
def responde(x,motivo):
    """Quem responde pelo teto que recusou: quem o definiu; sem essa pessoa na fábrica, quem opera."""
    import escopos
    who=[l.get('author') for l in limits(x) if l['active'] and f"{l['scope_']} {l.get('nome') or l['key'].replace('*','')}" in motivo]
    who+=[r['changed_by'] for r in evo.access.aberta(x.c,lambda:x.c.execute("SELECT level,changed_by FROM scope_settings WHERE param='teto'").fetchall()) if 'no mês' in motivo or 'com teto definido' in motivo]
    F=evo.access.people.factory(x.project);live={r['person'] for r in F.rows if r['active'] and not r['blocked']};who=[w for w in dict.fromkeys(who) if w in live];return who or [evo.access.people.responsible(x.project,'Operações',x.actor)]
def shown(m):return 'desconhecido: sem tarifa' if m is None else ', '.join(f'{k} {v:.6f}'.rstrip('0').rstrip('.') for k,v in m.items()) or 'zero'
def reserve(x):
    x.check('Usar conexão');r,again=hold(x,x.pick('kind',KINDS),x.text('provider',60,2),x.text('item',60,1),x.num('input',0,10**7,0),x.num('output',0,10**6,0),x.num('seconds',0,10**6,0,float),{k:str(x.args.get(k) or '')[:60] for k in ('agente','demanda','sessao')},str(x.args.get('key') or '')[:80],rework=x.args.get('rework') is True);return dict(id=r['id'],situacao=r['state'],estimado=shown(r['est']['money']),repetida=again)
def own(x):r=x.get('reserva',x.text('id',20));require(x.actor==r['author'] or x.job=='Operações',404,'Reserva indisponível');return r
def settle(x):
    """Troca a estimativa pelo uso efetivo, na tarifa da data da reserva. Repetir com os mesmos números não soma."""
    r=own(x);n=dict(inp=x.num('input',0,10**7,0),out=x.num('output',0,10**6,0),cached=x.num('cached',0,10**7,0),seconds=x.num('seconds',0,10**6,0,float));require(n['cached']<=n['inp'],422,'Cache maior que a entrada');h=digest(n)
    if r['state']=='Conciliada':require(r.get('usage_hash')==h,409,'Já conciliada com outros números');return dict(situacao='Já conciliada',custo=shown(r['used']['money']))
    require(r['state'] in ('Reservada','Sem resposta'),409,'Reserva já encerrada');m=price(x,r['kind_'],r['provider'],r['item'],n['inp'],n['out'],n['cached'],n['seconds'],r['ts']);full=price(x,r['kind_'],r['provider'],r['item'],n['inp'],n['out'],0,n['seconds'],r['ts']) if n['cached'] else None;saved={k:round(v-m[k],8) for k,v in (full or {}).items() if v>m[k]}
    # Cobrado por peça ou por valor, sem tarifa de token: vale a fatura informada ou, sem ela, a estimativa. Nunca zero.
    if m is None and (est:=r['est']['money']):c=x.args.get('charged');m=dict(est) if c is None else {next(iter(est)):x.num('charged',0,10**6,None,float)};x.args['measure']='estimado' if c is None else 'medido'
    # Gravar no cache do provedor pode custar mais que a entrada comum: a ficha diz quanto.
    if m and r['kind_'] in MODEL and (g:=x.num('gravado',0,10**7,0)*(x.num('fator',1,10,1,float)-1)):m={k:round(v+price(x,r['kind_'],r['provider'],r['item'],1000000,0,0,0,r['ts'])[k]*g/1e6,8) for k,v in m.items()}
    # Pedido em lote: o provedor cobra metade. A marca é da plataforma, posta na reserva.
    if m and r.get('lote'):m={k:round(v*r['lote'],8) for k,v in m.items()}
    c=x.args.get('charged');c=None if c is None else x.num('charged',0,10**6,None,float)
    x.save('reserva',dict(r,state='Conciliada',measure=x.pick('measure',MEASURE,'medido'),used=dict(money=m,tokens=n['inp']+n['out'],calls=1,seconds=n['seconds'],saved=saved),usage_hash=h,charged=c,detalhe=x.args.get('detalhe')),'conciliar uso');e=r['est']['money'];return dict(situacao='Conciliada',custo=shown(m),economia=shown(saved) if saved else '',estimado=shown(e),diferenca_da_fatura='não informada' if c is None else 'sem tarifa para comparar' if m is None else round(c-sum(m.values()),6))
def pagar(x,ident,valor,segundos=0,medida='estimado',detalhe=None):
    """Acerto por valor, para o que é cobrado por peça, segundo, letra ou minuto. Interna: quem chama já conferiu o trabalho."""
    y=x if x.area==AREA else x.of(AREA);r=y.get('reserva',ident)
    if r['state']=='Conciliada':return r['used']['money']
    require(r['state'] in ('Reservada','Sem resposta'),409,'Reserva já encerrada');y.save('reserva',dict(r,state='Conciliada',measure=medida,used=dict(money=valor,tokens=0,calls=1,seconds=round(segundos,3),saved={}),charged=None,detalhe=detalhe),'conciliar uso');return valor
def impede(x,r):
    """Chamada feita pela plataforma é acertada por ela. Uma pessoa só entra quando a resposta não veio, e não é quem fez a chamada: baixar o próprio gasto abriria o teto."""
    if not r.get('plataforma'):return ''
    if r['state']!='Sem resposta' and r['until']>=time.time():return 'A plataforma ainda acerta esta chamada. Concilie só se ela ficar sem resposta'
    return '' if x.job=='Operações' and (r['author']!=x.actor or people.alone(x.c)) else 'Quem fez a chamada não concilia o próprio gasto. Peça a outra pessoa de Operações'
def por_pessoa(fn):
    def go(x):why=impede(x,own(x));require(not why,409,why);return fn(x)
    return go
def lose(x):
    """Tempo esgotado: o fornecedor pode ter cobrado. A estimativa continua ocupando saldo e a nova tentativa faz outra reserva."""
    r=own(x);require(r['state']=='Reservada',409);x.save('reserva',dict(r,state='Sem resposta',measure='estimado'),'registrar tempo esgotado');return dict(situacao='Sem resposta: valor mantido até conciliar')
def release(x):
    r=own(x);require(r['state']=='Reservada',409);x.save('reserva',dict(r,state='Liberada',note=x.text('note',200,5)),'liberar reserva');return dict(situacao='Liberada: a chamada não foi feita')


# ---------- Preços e limites ----------
def tariff(x):
    """Cada preço novo é uma versão. O anterior continua valendo para o que já aconteceu."""
    x.role('Operações','Produto');at=x.args.get('since');since=time.time()
    if at:
        try:since=time.mktime(time.strptime(str(at),'%Y-%m-%d'))
        except ValueError:require(False,422,'Data inválida')
        require(since>=time.time()-86400,422,'Vigência retroativa mudaria custos já apurados')
    return dict(id=x.save('preco',dict(provider=x.text('provider',60,2),item=x.text('item',60,1),unit=x.pick('unit',UNITS),value=x.num('value',0,10**6,None,float),currency=x.pick('currency',CUR,'BRL'),since=since,source=x.text('source',200,3)),'cadastrar preço')['id'])
def limit(x):
    x.role('Operações','Produto');v=lambda k,h,f=int:None if x.args.get(k) in (None,'') else x.num(k,0,h,None,f);d=dict(scope_=x.pick('scope',SCOPES),key=x.text('key',60,1),period=x.pick('period',['mês','total'],'mês'),currency=x.pick('currency',CUR,'BRL'),money=v('money',10**7,float),tokens=v('tokens',10**12),calls=v('calls',10**9),seconds=v('seconds',10**9,float),alert=x.num('alert',1,100,80),strict=x.args.get('strict',True) is True,active=True);require(any(d[k] is not None for k in ('money','tokens','calls','seconds')),422,'Defina ao menos um teto')
    i=digest([d['scope_'],d['key'],d['period'],d['currency']])[:16];return dict(id=x.save('limite',dict(d,id=i,author=x.actor),'definir limite')['id'])
def unlimit(x):x.role('Operações','Produto');l=x.get('limite',x.text('id',20));require(l['scope_']!='Conexão',409,'O teto da conexão muda em IA · Conexões');x.save('limite',dict(l,active=False),'encerrar limite')


# ---------- Cache ----------
def cache_policy(x):
    x.role('Operações');c=x.many('classes',obs103.CLASSES);require(not set(c)&{'Pessoal','Sensível'},409,'Dado pessoal ou sensível não vai para cache');x.save('cache',dict(id='politica',on=x.args.get('on') is True,minutes=x.num('minutes',1,1440,60),classes=c or ['Pública'],features=x.many('features',obs103.FEATURES) or ['chat']),'definir cache');purge_all(x)
def purge_all(x):return x.c.execute("DELETE FROM conteudo107 WHERE kind='cache' AND org=%s AND project=%s AND env=%s",(x.org,x.project,evo.ENV)).rowcount
def purge(x):x.role('Operações');n=purge_all(x);x.save('expurgo',dict(removed=n),'expurgar cache');return dict(apagadas=n)
def cache_key(x,question,cfg,docs,classes,feature):
    """A chave carrega o escopo efetivo: mudou permissão, fonte, prompt, modelo ou política, não há reaproveitamento."""
    p=x.items('cache',AREA).get('politica')
    if not p or not p['on'] or feature not in p['features'] or feature=='avaliação':return None,None
    D=[d for d in docs if d.get('klass','Interna') in classes]
    # Se a resposta pode usar fonte de classe fora da política, nem consulta nem grava.
    if any(d.get('klass','Interna') not in p['classes'] for d in D):return None,p
    return digest([str(x.org),x.project,evo.ENV,feature,sorted(classes),motor.config_hash(cfg),cfg['prompt_id'],cfg['prompt_version'],p['at'],p['minutes'],sorted([d['id'],d.get('version',1),digest([d['title'],d['text']])] for d in D),' '.join(question.casefold().split())])[:40],p
def cache_get(x,k):return mem107.body(x,k) if k else None
def cache_put(x,k,p,res,usage):
    if res['abstained'] or res['problems']:return
    x.c.execute("DELETE FROM conteudo107 WHERE id=%s AND org=%s AND project=%s AND env=%s",(k,x.org,x.project,evo.ENV));mem107.put(x,k,'cache',dict(res=res,cost=usage['custos'],tokens=usage['entrada']+usage['saida'],priced=not usage['sem_tarifa']),'cache',p['minutes'])


# ---------- Leitura ----------
def add(d,m):
    for k,v in m.items():d[k]=round(d.get(k,0)+v,8)
def by(rows,f):
    G={}
    for r in rows:
        g=G.setdefault(f(r),dict(n=0,tokens=0,seconds=0,medido={},estimado={},unknown=0));g['n']+=1;g['tokens']+=r['tokens'];g['seconds']+=r['seconds'];g['unknown']+=r['unknown'];add(g[r['measure']],r['money'])
    return G
def fmt(m):return ', '.join(f'{k} {v:.6f}' for k,v in m.items()) or '—'
DIMS={'organização':lambda r:r['scope']['Organização'],'setor':lambda r:r['scope'].get('Setor','não informado'),'agente':lambda r:r['scope'].get('Agente','sem agente'),'demanda':lambda r:r['scope'].get('Tarefa','sem demanda'),'fornecedor':lambda r:r['provider'],'modelo ou item':lambda r:r['model'],'tipo':lambda r:r['kind'],'local ou externo':lambda r:'execução local' if r['provider']=='Local' else 'fornecedor','retrabalho':lambda r:'retrabalho' if r['rework'] else 'primeira execução'}
def report(x):
    """Cada dimensão é uma visão do mesmo razão. Totais de dimensões diferentes não se somam."""
    d=x.pick('dimension',list(DIMS),'setor');R=[r for r in ledger(x) if r['ts']>=month()];return dict(visao=[dict(grupo=k,registros=g['n'],tokens=g['tokens'],minutos=round(g['seconds']/60,2),medido=fmt(g['medido']),estimado=fmt(g['estimado']),sem_tarifa=g['unknown']) for k,g in sorted(by(R,DIMS[d]).items(),key=lambda k:-k[1]['n'])[:60]],total=totals(R),aviso='Não some visões diferentes: são o mesmo gasto')
def totals(R):t=by(R,lambda r:0).get(0);return dict(registros=len(R),medido=fmt(t['medido']) if t else '—',estimado=fmt(t['estimado']) if t else '—',sem_tarifa=t['unknown'] if t else 0)
def forecast(x,rows,now=None):
    """Projeção linear do mês. Com menos de três dias de dados não há previsão."""
    now=now or time.time();t=time.localtime(now);R=[r for r in rows if month(now)<=r['ts']<=now];days={time.localtime(r['ts']).tm_mday for r in R};n=calendar.monthrange(t.tm_year,t.tm_mon)[1]
    if len(days)<3:return None,f'{len(days)} dia(s) com consumo; mínimo 3'
    m={}
    for r in R:add(m,r['money'])
    k=n/((now-month(now))/86400);return {c:round(v*k,6) for c,v in m.items()},f"Linear, {len(days)} dias com consumo; {sum(r['unknown'] for r in R)} chamada(s) sem tarifa fora da conta"
def unit_costs(x,rows):
    """Custo por resultado aprovado. O gasto com o que foi reprovado entra no numerador, porque foi pago."""
    import dep100,aval105
    D={d for p in x.items('publicacao',dep100.AREA).values() if p['state'] in ('Ativa','Substituída') for d in p['demands']};out=[]
    good={e['request'] for e in x.items('avaliacao',obs103.AREA).values() if (obs103.judged(x,e['request']) or {}).get('verdict')=='correta'};judged={e['request'] for e in x.items('avaliacao',obs103.AREA).values()}
    for name,R,n in (('Entrega publicada',[r for r in rows if r['scope'].get('Tarefa') in D],len(D)),('Resposta aprovada',[r for r in rows if r['id'] in judged],len(good&{r['id'] for r in rows})),('Avaliação executada',[r for r in rows if r['kind']=='avaliação'],len(x.items('relatorio',aval105.AREA)))):
        m={}
        for r in R:add(m,r['money'])
        out.append([name,n,len(R),fmt({k:v/n for k,v in m.items()}) if n and R and m else 'sem dado suficiente',sum(r['unknown'] for r in R)])
    return out
def compare(x):
    """Manual e assistida com premissas visíveis. É estimativa, não economia comprovada."""
    n=x.num('volume',1,10**6);h=x.num('hourly',0,10**5,None,float);a=x.num('manual',0,10**5,None,float);b=x.num('assisted',0,10**5,None,float);w=x.num('rework',0,100,0,float);c=x.num('ai_cost',0,10**5,0,float);M=n*a/60*h;A=n*(b*(1+w/100)/60*h+c);return dict(manual=f'BRL {M:.2f}',assistida=f'BRL {A:.2f}',diferenca=f'BRL {M-A:.2f}',premissas=f'{n} itens; hora a BRL {h:g}; {a:g} min manual; {b:g} min assistido; {w:g}% de retrabalho; BRL {c:g} de IA por item',natureza='Estimativa com premissas informadas; não é resultado medido')


def view(x):
    import comp106
    F=evo.field;R=ledger(x);M=[r for r in R if r['ts']>=month()];team=x.job in ('Operações','Produto');cost=lambda m:fmt(m);pol=x.items('cache').get('politica');hits=[r for r in M if r['cached']];saved={};[add(saved,r['saved']) for r in hits];theirs={};[add(theirs,r['saved']) for r in M if not r['cached'] and r['saved']];fc,why=forecast(x,R);G=by(M,DIMS['setor']);L=[]
    for l in evo.novos(x.items('limite').values()):
        if not l['active']:continue
        keys=sorted({r['scope'][l['scope_']] for r in R if l['scope_'] in r['scope']}) if l['key']=='*' else [l['key']];S=[(k,used(l,R,{l['scope_']:k})) for k in keys];S.sort(key=lambda s:-(s[1]['money']+s[1]['calls']));f=lambda k,n:l[k] is not None and f"{n}: {S[0][1][k] if S else 0:g} de {l[k]:g}"+(f' (maior consumo, {S[0][0]})' if l['key']=='*' and S else '')
        L.append(evo.card(f"{l['scope_']} · {'cada um' if l['key']=='*' else l.get('nome') or l['key']}",f('money',l['currency']),f('tokens','Tokens'),f('calls','Chamadas'),f('seconds','Segundos'),'Sem tarifa, não chama' if l['strict'] else 'Sem tarifa, chama e marca como desconhecido',S and S[0][1]['unknown'] and f"{S[0][1]['unknown']} chamada(s) sem tarifa fora do valor",badge=l['period'],key=l['id'],actions=[evo.action('unlimit','Encerrar limite',True,id=l['id'])] if team and not l.get('avisos') else []))
    P=[]
    for m,d in motor.MODELS.items():
        q=[r for r in M if r['model']==m];bad=sum(r['status']=='falhou' for r in q);P.append([m,d['provider'],'indisponível' if comp106.down(x,m) else 'disponível',f'{bad} de {len(q)}' if q else 'sem amostra',sum(r['calls'] for r in q),'execução local' if not d['external'] else 'simulado'])
    V=[r for r in x.items('reserva').values() if r['author']==x.actor or x.job=='Operações'];stale=[r for r in V if r['state']=='Reservada' and r['until']<time.time()];T=totals(M);prices=[[p['provider'],p['item'],p['unit'],f"{p['currency']} {p['value']:g}",time.strftime('%d/%m/%Y',time.localtime(p['since'])),p['source']] for p in x.items('preco').values()]+[[p['provider'],p['model'],'milhão de tokens',f"{p['currency']} {p['input']:g} entrada, {p['output']:g} saída",time.strftime('%d/%m/%Y',time.localtime(p['since'])),p['source']] for p in x.items('tarifa',obs103.AREA).values()]
    return dict(title=AREA,intro='Gasto do mês por origem. Custo sem tarifa aparece como desconhecido, nunca como zero.',sections=[
        evo.section('Consumo do mês',cards=[evo.card('Total','Medido: '+T['medido'],'Estimado: '+T['estimado'],f"Sem tarifa: {T['sem_tarifa']} chamada(s)",f"Tentativas extras: {sum(r['extra'] for r in M)}",badge=f"{T['registros']} registros"),evo.card('Previsão até o fim do mês',fmt(fc) if fc else 'Sem previsão',why),evo.card('Cache',f'{len(hits)} acerto(s) em {len(M)} registros','Economia estimada: '+fmt(saved) if hits else '','Desconto do cache dos provedores: '+fmt(theirs) if theirs else '',badge='Ligado' if pol and pol['on'] else 'Desligado')],table=evo.table(['Setor','Registros','Tokens','Medido','Estimado','Sem tarifa'],[[k,g['n'],g['tokens'],fmt(g['medido']),fmt(g['estimado']),g['unknown']] for k,g in G.items()]),forms=[evo.form('report','Ver por outra dimensão',F('dimension','Dimensão','text',list(DIMS)))]),
        evo.section('Limites',cards=L+[evo.card('Aviso: '+a['title'],f"{dict(money='Valor',tokens='Tokens',calls='Chamadas',seconds='Segundos')[a['measure']]} em {a['pct']}% do teto",badge='Aviso',key=a['id']) for a in list(x.items('alerta').values())[-500:][::-1]],forms=[evo.form('limit','Definir limite',F('scope','Alcance','text',SCOPES),F('key','Nome, ou * para cada um'),F('period','Período','text',['mês','total']),F('money','Valor','number',optional=True,a_vista=True,help='Preencha pelo menos um entre Valor, Tokens, Chamadas e Segundos.'),F('currency','Moeda','text',CUR,'BRL'),F('tokens','Tokens','number',optional=True,a_vista=True),F('calls','Chamadas','number',optional=True,a_vista=True),F('seconds','Segundos','number',optional=True,a_vista=True),F('alert','Avisar em (%)','number',value=80),F('strict','Sem tarifa, não chamar','checkbox',value=True))] if team else []),
        evo.section('Reservas',f'{len(stale)} reserva(s) fora do prazo aguardam conciliação e seguem ocupando saldo.' if stale else '',open=False,cards=[evo.card(f"{r['kind_']} · {r['item']}",'Estimado: '+shown(r['est']['money']),r['used'] and f"Usado ({r['measure']}): "+shown(r['used']['money']),r['charged'] is not None and f"Fatura: {r['charged']:g}",badge=r['state'],key=r['id'],actions=[evo.action('lose','Marcar sem resposta',True,id=r['id'])] if r['state']=='Reservada' and not impede(x,r) else [],forms=[evo.form('settle','Conciliar',F('input','Tokens de entrada','number',value=0),F('output','Tokens de saída','number',value=0),F('seconds','Segundos','number',value=0),F('charged','Valor da fatura','number',optional=True),extra=dict(id=r['id']))] if r['state'] in ('Reservada','Sem resposta') and not impede(x,r) else []) for r in reversed(V[-500:])],forms=[evo.form('reserve','Reservar saldo',F('kind','Tipo','text',KINDS),F('provider','Fornecedor'),F('item','Modelo ou item'),F('input','Tokens de entrada','number',value=0),F('output','Tokens de saída','number',value=0),F('seconds','Segundos','number',value=0),F('demanda','Demanda',optional=True))]),
        evo.section('Custo por resultado','Inclui o gasto com o que foi reprovado.',table=evo.table(['Resultado','Quantidade','Registros','Custo por unidade','Sem tarifa'],unit_costs(x,R)),forms=[evo.form('compare','Comparar manual e assistida',F('volume','Itens','number',value=10),F('hourly','Custo da hora em BRL','number',value=60),F('manual','Minutos no manual','number',value=30),F('assisted','Minutos com assistência','number',value=10),F('rework','Retrabalho (%)','number',value=10),F('ai_cost','IA por item em BRL','number',value=0))]),
        evo.section('Provedores',table=evo.table(['Modelo','Provedor','Situação','Falhas no mês','Chamadas','Natureza'],P)),
        evo.section('Preços',open=False,table=evo.table(['Fornecedor','Item','Unidade','Preço','Vigente desde','Fonte'],prices[-500:][::-1]),forms=[evo.form('tariff','Cadastrar preço',F('provider','Fornecedor'),F('item','Item'),F('unit','Unidade','text',UNITS,'chamada'),F('value','Valor','number'),F('currency','Moeda','text',CUR,'BRL'),F('since','Vigente desde','date',optional=True),F('source','Fonte'))] if team else []),
        *([evo.section('Cache de respostas','Vale só para o mesmo acesso, prompt, modelo e revisão das fontes.',open=False,forms=[evo.form('cache_policy','Definir cache',F('on','Ligado','checkbox',value=bool(pol and pol['on'])),F('minutes','Validade (min)','number',value=60),F('classes','Classes','multi',obs103.CLASSES[:2],['Pública']),F('features','Uso','multi',['ensaio','chat','agente'],['chat'])),evo.form('purge','Expurgar cache',confirm=True)])] if x.job=='Operações' else [])])


OPS={k:globals()[k] for k in ('report','reserve','settle','lose','release','tariff','limit','unlimit','cache_policy','purge','compare')}
OPS.update({k:por_pessoa(OPS[k]) for k in ('settle','lose','release')})
READS=('report','compare')
