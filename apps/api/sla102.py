"""Etapa 102 · acordos com calendário, feriado e fuso; pausas justificadas; plantão; CMDB; mudanças com janela sem conflito; satisfação com consentimento."""
import datetime as dt
from zoneinfo import ZoneInfo
import evo,support89
from catalog import digest,require

AREA='Prazos, serviços e mudanças';SUP=support89.AREA;PRIO=['Crítica','Alta','Média','Baixa']
ZONES=['America/Sao_Paulo','America/Manaus','America/Rio_Branco','America/Noronha','UTC']
PAUSES=['Aguardando solicitante','Aguardando fornecedor','Janela de manutenção combinada']
CI=['serviço','sistema','banco','servidor','integração','equipamento'];REL=['depende de','executa em','usa dados de'];TYPES=['normal','padrão','emergencial']
DEFAULT={'Crítica':(30,240),'Alta':(60,480),'Média':(240,1440),'Baixa':(480,2880)}
def when(v,n):
    try:
        t=dt.datetime.fromisoformat(v)
        if t.tzinfo is None:t=t.replace(tzinfo=support89.TZ)
        return t
    except (ValueError,TypeError):require(False,422,n+': data e hora inválidas')
P=dt.datetime.fromisoformat


# ---------- Tempo útil ----------
def spans(cal,day):
    """Faixa útil do dia no fuso do calendário. Feriado e dia sem expediente não têm faixa."""
    if day.isoformat() in cal['holidays'] or day.weekday() not in cal['days']:return None
    z=ZoneInfo(cal['zone']);mk=lambda m:dt.datetime.combine(day,dt.time(),z)+dt.timedelta(minutes=m);return mk(cal['start']),mk(cal['end'])
def elapsed(cal,a,b):
    """Minutos úteis entre dois instantes."""
    z=ZoneInfo(cal['zone']);d=a.astimezone(z).date();last=b.astimezone(z).date();n=0
    while d<=last:
        s=spans(cal,d)
        if s:n+=max(0,(min(b,s[1])-max(a,s[0])).total_seconds()/60)
        d+=dt.timedelta(1)
    return round(n,2)
def due(cal,a,minutes):
    """Instante em que os minutos úteis se esgotam."""
    d=a.astimezone(ZoneInfo(cal['zone'])).date()
    for _ in range(1500):
        s=spans(cal,d)
        if s and s[1]>a:
            f=max(a,s[0]);room=(s[1]-f).total_seconds()/60
            if room>=minutes:return f+dt.timedelta(minutes=minutes)
            minutes-=room
        d+=dt.timedelta(1)
    require(False,422,'Calendário sem dias úteis suficientes')
def used(cal,start,end,pauses):
    """Tempo consumido sem as pausas. Pausas não se sobrepõem por construção."""
    return round(elapsed(cal,start,end)-sum(elapsed(cal,max(P(p['from']),start),min(P(p['to']) if p['to'] else end,end)) for p in pauses if P(p['from'])<end and (not p['to'] or P(p['to'])>start)),2)
def deadline(cal,start,minutes,pauses,now):
    """Prazo atual: cada pausa empurra o vencimento pelo tempo útil que ocupou."""
    return due(cal,start,minutes+sum(elapsed(cal,max(start,P(p['from'])),P(p['to']) if p['to'] else max(now,P(p['from']))) for p in pauses))


# ---------- Calendários e acordos ----------
def calendar(x):
    x.role('Operações','Produto');a,b=x.num('start',0,23),x.num('end',1,24);require(a<b,422,'Início antes do fim');days=sorted({int(d) for d in x.many('days',[str(i) for i in range(7)])});require(days,422,'Escolha os dias');hol=x.many('holidays',limit=60)
    for h in hol:
        try:dt.date.fromisoformat(h)
        except ValueError:require(False,422,'Feriado: use AAAA-MM-DD')
    n=x.text('name',60,3);old=next((c for c in x.items('calendario').values() if c['name']==n),{});return dict(id=x.save('calendario',dict(old,name=n,zone=x.pick('zone',ZONES,ZONES[0]),start=a*60,end=b*60,days=days,holidays=sorted(hol)),'definir calendário')['id'])
def agreement(x):
    """SLA vale para o solicitante. OLA vale para o tempo de cada equipe. Mudança cria revisão e exige outra pessoa."""
    x.role('Operações','Produto');t=x.pick('type',['SLA','OLA']);cal=x.get('calendario',x.text('calendar',20));T={}
    for p in PRIO:
        i=PRIO.index(p);r=x.num(f'r{i}',1,20000,DEFAULT[p][0]);s=x.num(f's{i}',1,60000,DEFAULT[p][1]);require(r<=s,422,f'{p}: resposta até a solução');T[p]=[r,s]
    serv=x.args.get('service') or '';serv and x.get('ic',serv);return dict(id=x.save('acordo',dict(type=t,service=serv,calendar=cal['id'],targets=T,warn=x.num('warn',50,95,80),manager=x.pick('manager',support89.staff(x)),state='Em revisão'),'propor acordo')['id'])
def agreement_decide(x):
    a=x.get('acordo',x.text('id',20));x.role('Operações','Produto');x.independent(a);require(a['state']=='Em revisão',409);ok=x.pick('result',['aprovar','recusar'])=='aprovar'
    if ok:
        for o in x.items('acordo').values():
            if o['state']=='Vigente' and (o['type'],o['service'])==(a['type'],a['service']):x.save('acordo',dict(o,state='Substituído'),'substituir acordo')
    x.save('acordo',dict(a,state='Vigente' if ok else 'Recusado',decided=x.actor),'decidir acordo')
def current(x,t,service=''):
    A=[a for a in x.items('acordo',AREA).values() if a['type']==t and a['state']=='Vigente'];return next((a for a in A if a['service']==service),None) or next((a for a in A if not a['service']),None)
def shift(x):
    x.role('Operações');a,b=when(x.args.get('from'),'início'),when(x.args.get('to'),'fim');require(a<b and (b-a).days<=31,422,'Plantão de até 31 dias');people=support89.staff(x);who,sub=x.pick('person',people),x.pick('backup',people);require(who!=sub,422,'Substituto diferente do titular')
    require(not any(P(s['from'])<b and a<P(s['to']) and s['level']==x.args.get('level') for s in x.items('plantao').values()),409,'Já existe plantão deste nível no período');x.save('plantao',{'from':a.isoformat(),'to':b.isoformat(),'person':who,'backup':sub,'level':x.pick('level',support89.LEVELS),'absent':False},'definir plantão')
def absent(x):x.role('Operações');s=x.get('plantao',x.text('id',20));x.save('plantao',dict(s,absent=not s['absent']),'alterar presença no plantão')
def on_call(x,level,now):
    s=next((s for s in x.items('plantao',AREA).values() if s['level']==level and P(s['from'])<=now<P(s['to'])),None);return (s['backup'] if s['absent'] else s['person']) if s else None


# ---------- Prazo de cada chamado ----------
def start(x,t):
    service=t.get('service','');a=current(x,'SLA',service)
    if not a:return None
    o=current(x,'OLA',service);return x.save('prazo',dict(id=t['id'],number=t['number'],priority=t['priority'],sla=a['id'],ola=o and o['id'],start=t['opened'],response='',solved='',pauses=[],teams=[{'team':'N1','from':t['opened'],'to':''}],breaches=[],reopened=0),'iniciar prazo',AREA)
def reconcile(x,t,d,now):
    """Traz do chamado o que aconteceu fora desta tela. Só fato registrado, nunca suposição."""
    n=dict(d);L=t['timeline']
    if not n['response']:
        e=next((e for e in L if e['kind'] in ('Nota','Pergunta','Solução') and e['visibility']=='Pública' and e['by']!=t['requester']),None)
        if e:n['response']=P(e['at']).isoformat()
    if t['level']!=n['teams'][-1]['team']:
        e=next((e for e in reversed(L) if e['kind']=='Transferência'),None);at=max(P(e['at']) if e else now,P(n['teams'][-1]['from'])).isoformat();n['teams']=n['teams'][:-1]+[dict(n['teams'][-1],to=at),{'team':t['level'],'from':at,'to':''}]
    if t['status'] in ('Resolvido','Fechado') and not n['solved']:n['solved']=max(P(t.get('resolved') or now.isoformat()),P(n['start'])).isoformat()
    if t['status'] not in ('Resolvido','Fechado') and n['solved'] and t.get('reopened',0)>n['reopened']:n['pauses']=n['pauses']+[{'from':n['solved'],'to':now.isoformat(),'reason':'Resolvido até a reabertura','note':'','by':'sistema'}];n['solved']='';n['reopened']=t['reopened']
    return n if n==d else x.save('prazo',n,'atualizar prazo',AREA)
def measure(x,d,now):
    a=x.get('acordo',d['sla'],AREA);cal=x.get('calendario',a['calendar'],AREA);s=P(d['start']);r,sol=a['targets'][d['priority']];end=P(d['solved']) if d['solved'] else max(now,s);first=P(d['response']) if d['response'] else end
    # Quem resolve também respondeu.
    out=[dict(goal='Resposta',minutes=r,used=used(cal,s,max(first,s),d['pauses']),due=deadline(cal,s,r,d['pauses'],now),open=not d['response'] and not d['solved']),dict(goal='Solução',minutes=sol,used=used(cal,s,end,d['pauses']),due=deadline(cal,s,sol,d['pauses'],now),open=not d['solved'])]
    if d['ola']:
        o=x.get('acordo',d['ola'],AREA);oc=x.get('calendario',o['calendar'],AREA);by={}
        for t in d['teams']:e=P(t['to']) if t['to'] else end;by[t['team']]=by.get(t['team'],0)+(used(oc,P(t['from']),e,d['pauses']) if e>P(t['from']) else 0)
        lim=o['targets'][d['priority']][1];out+=[dict(goal='Equipe '+k,minutes=lim,used=round(v,2),due=None,open=not d['solved'] and d['teams'][-1]['team']==k) for k,v in by.items()]
    for g in out:g['state']='Violado' if g['used']>g['minutes'] else 'Em aviso' if g['open'] and g['used']>=g['minutes']*a['warn']/100 else 'No prazo' if g['open'] else 'Cumprido'
    return out
def notice(x,key,to,text,subject):
    """Aviso interceptado: fica registrado no laboratório e nada é enviado. A chave evita repetição."""
    i=digest([key,to])[:24]
    if i in x.items('aviso',AREA):return 0
    x.save('aviso',dict(id=i,to=to,text=text[:300],subject=subject,state='Interceptado'),'interceptar aviso',AREA);return 1
def check(x):
    """Conferência periódica: inicia prazos, confere situação e avisa uma vez por marco."""
    x.role('Operações','Engenharia');now=support89.clock(x);n=dict(conferidos=0,avisos=0,violados=0);only=x.args.get('ticket')
    for t in list(x.items('chamado',SUP).values()):
        if only and t['id']!=only or t.get('duplicate') or t['status']=='Fechado' and t['id'] not in x.items('prazo'):continue
        if P(t['opened'])>now:continue
        d=x.items('prazo').get(t['id']) or start(x,t)
        if not d:continue
        d=reconcile(x,t,d,now);a=x.get('acordo',d['sla']);n['conferidos']+=1;late=[]
        for g in measure(x,d,now):
            k=[t['id'],g['goal'],d['reopened']];owner=on_call(x,t['level'],now) or t['owner']
            if g['state']=='Em aviso':n['avisos']+=notice(x,k+['aviso'],owner,f"{t['number']}: {g['goal'].lower()} em {g['used']:.0f} de {g['minutes']} min úteis",t['id'])
            if g['state']=='Violado':
                late.append(g['goal']);n['violados']+=1;q=support89.on_duty(x.get('fila',t['level'],SUP),now)
                for who in dict.fromkeys([owner,x.get('fila',t['level'],SUP)['backup'],a['manager']]):n['avisos']+=notice(x,k+['violado'],who,f"{t['number']}: {g['goal'].lower()} fora do acordo",t['id'])
        if set(late)-set(d['breaches']):x.save('prazo',dict(d,breaches=sorted(set(late)|set(d['breaches']))),'registrar violação')
    return n
def ticket(x):
    support89.attends(x);t=x.get('chamado',x.text('id',20),SUP);d=x.items('prazo').get(t['id']) or start(x,t);require(d,409,'Nenhum SLA vigente');return t,d,support89.clock(x)
def respond(x):
    t,d,now=ticket(x);require(not d['response'],409,'Já respondido');support89.note(x.of(SUP,dict(id=t['id'],visibility='Pública',text=x.text('text',1500,3))));x.save('prazo',dict(d,response=now.isoformat()),'registrar resposta')
def pause(x):
    t,d,now=ticket(x);require(not d['solved'] and not any(not p['to'] for p in d['pauses']),409,'Prazo já está parado');why=x.pick('reason',PAUSES);note=x.text('note',400,10);last=max([P(d['start'])]+[P(p['to']) for p in d['pauses'] if p['to']]);require(now>=last,409,'Horário anterior ao último registro')
    x.save('prazo',dict(d,pauses=d['pauses']+[{'from':now.isoformat(),'to':'','reason':why,'note':note,'by':x.actor}]),'pausar prazo');x.save('chamado',dict(support89.event(x,t,'Pausa',why+': '+note,'Pública' if why==PAUSES[0] else 'Interna'),status='Pendente'),'pausar',SUP);notice(x,[t['id'],'pausa',now.isoformat()],t['requester'],f"{t['number']}: prazo pausado. {why}",t['id'])
def resume(x):
    t,d,now=ticket(x);p=next((p for p in d['pauses'] if not p['to']),None);require(p and now>=P(p['from']),409,'Não há pausa aberta');x.save('prazo',dict(d,pauses=[dict(q,to=now.isoformat()) if q is p else q for q in d['pauses']]),'retomar prazo');x.save('chamado',dict(support89.event(x,t,'Retomada','Prazo retomado'),status='Em atendimento'),'retomar',SUP)
def handover(x):
    t,d,now=ticket(x);r=support89.transfer(x.of(SUP,dict(id=t['id'],level=x.args.get('level'),reason=x.args.get('reason'),clock=x.args.get('clock'))));require(now>=P(d['teams'][-1]['from']),409,'Horário anterior à última troca');x.save('prazo',dict(d,teams=d['teams'][:-1]+[dict(d['teams'][-1],to=now.isoformat()),{'team':r['nivel'],'from':now.isoformat(),'to':''}]),'trocar equipe');return dict(r,plantao=on_call(x,r['nivel'],now) or 'sem plantão definido')
def solve(x):t,d,now=ticket(x);support89.resolve(x.of(SUP,dict(id=t['id'],text=x.args.get('text'),clock=x.args.get('clock'))));x.save('prazo',dict(d,solved=now.isoformat(),response=d['response'] or now.isoformat(),pauses=[p if p['to'] else dict(p,to=now.isoformat()) for p in d['pauses']]),'encerrar prazo')
def status(x):
    t,d,now=ticket(x);return dict(chamado=t['number'],prioridade=d['priority'],metas=[dict(meta=g['goal'],usado=g['used'],limite=g['minutes'],vence=g['due'].isoformat(timespec='minutes') if g['due'] and g['open'] else '',situacao=g['state']) for g in measure(x,d,now)],pausas=len(d['pauses']))
def survey(x):
    """Só o solicitante responde, uma vez, e só com consentimento."""
    t=x.get('chamado',x.text('id',20),SUP);require(t['requester']==x.actor,403,'Só o solicitante avalia');require(t['status'] in ('Resolvido','Fechado'),409);require(x.args.get('consent') is True,409,'Sem consentimento, nada é registrado');require(not any(s['ticket']==t['id'] for s in x.items('satisfacao').values()),409,'Já avaliado')
    x.save('satisfacao',dict(ticket=t['id'],score=x.num('score',1,5),comment=evo.mask(str(x.args.get('comment') or '')[:400]),consent=evo.now()),'avaliar atendimento')


# ---------- CMDB ----------
def item(x):
    x.role('Operações','Engenharia');old=x.args.get('id');d=x.get('ic',old) if old else {};n=x.text('name',80,2);require(not any(i['name']==n and i['id']!=old for i in x.items('ic').values()),409,'Nome já cadastrado')
    return dict(id=x.save('ic',dict(d,type=x.pick('type',CI),name=n,owner=x.pick('owner',support89.staff(x)),backup=x.pick('backup',support89.staff(x)),version=x.text('version',60),criticality=x.pick('criticality',support89.SCALE),stage=x.text('stage',40,2),links=d.get('links',[]),revision=d.get('revision',0)+1),'registrar item')['id'])
def relate(x):
    x.role('Operações','Engenharia');a,b=x.get('ic',x.text('from',20)),x.get('ic',x.text('to',20));require(a['id']!=b['id'],422,'Escolha itens diferentes');l=dict(to=b['id'],type=x.pick('relation',REL));require(l not in a['links'],409,'Relação já existe');x.save('ic',dict(a,links=a['links']+[l]),'relacionar')
def adopt(x):
    """Traz o que o operador observou na etapa 99, sem inventar dono."""
    import iac99
    x.role('Operações');n=0;have={i.get('source') for i in x.items('ic').values()}
    for r in x.items('recurso',iac99.AREA).values():
        if r['origin']=='observado' and r['id'] not in have:x.save('ic',dict(type='servidor' if r['type']=='servidor' else 'sistema',name=r['name'],owner=x.actor,backup=x.actor,version=str(r.get('image','não informada'))[:60],criticality='Média',stage=r['stage'],links=[],revision=1,source=r['id']),'importar item');n+=1
    return dict(importados=n)
def affected(x,ids):
    """Quem depende, direta ou indiretamente, dos itens alterados. Aceita ciclos."""
    I=x.items('ic',AREA);path={i:[I[i]['name']] for i in ids if i in I};todo=list(path)
    while todo:
        k=todo.pop(0)
        for i in I.values():
            if i['id'] not in path and any(l['to']==k for l in i['links']):path[i['id']]=path[k]+[i['name']];todo.append(i['id'])
    return path
def impact(x):
    ids=x.many('items');require(ids,422,'Escolha ao menos um item');[x.get('ic',i) for i in ids];I=x.items('ic');p=affected(x,ids);return dict(servicos=[dict(servico=I[i]['name'],criticidade=I[i]['criticality'],responsavel=I[i]['owner'],caminho=' → '.join(r)) for i,r in p.items() if I[i]['type']=='serviço'] or 'Nenhum serviço',itens=len(p))


# ---------- Mudanças ----------
FIX=('type','items','window','plan','tests','rollback','risk','impact')
def window(x):a,b=when(x.args.get('from'),'início'),when(x.args.get('to'),'fim');require(a<b and b-a<=dt.timedelta(hours=24),422,'Janela de até 24 horas');return [a.isoformat(),b.isoformat()]
def conflicts(x,c):
    """Janelas sobrepostas que tocam um mesmo item ou serviço afetado."""
    mine=affected(x,c['items']);a,b=map(P,c['window']);I=x.items('ic');out=[]
    for o in x.items('mudanca').values():
        if o['id']!=c.get('id') and o['state'] in ('Aprovada','Em execução') and P(o['window'][0])<b and a<P(o['window'][1]):
            both=set(mine)&set(affected(x,o['items']))
            if both:out.append(f"{o['title']} ({', '.join(sorted(I[i]['name'] for i in both))})")
    return out
def model(x):
    x.role('Operações','Engenharia');return dict(id=x.save('modelo',dict(title=x.text('title',120,5),plan=x.text('plan',2000,10),tests=x.text('tests',1000,5),rollback=x.text('rollback',1000,5),state='Em revisão'),'propor mudança padrão')['id'])
def model_decide(x):m=x.get('modelo',x.text('id',20));x.role('Operações','Produto');x.independent(m);require(m['state']=='Em revisão',409);x.save('modelo',dict(m,state='Aprovado' if x.pick('result',['aprovar','recusar'])=='aprovar' else 'Recusado'),'decidir mudança padrão')
def change(x):
    x.role('Operações','Engenharia');t=x.pick('type',TYPES);ids=x.many('items');require(ids,422,'Escolha os itens alterados');[x.get('ic',i) for i in ids];m=x.get('modelo',x.text('model',20)) if t=='padrão' else None;require(not m or m['state']=='Aprovado',409,'Mudança padrão exige modelo aprovado');risk=x.pick('risk',support89.SCALE);require(t!='padrão' or risk=='Baixa',409,'Mudança padrão tem risco baixo')
    if t=='emergencial':x.get('chamado',x.text('ticket',20),SUP)
    c=dict(title=x.text('title',120,5),type=t,items=ids,window=window(x),risk=risk,impact=x.text('impact',600,3),ticket=x.args.get('ticket') or '',problem=x.args.get('problem') or '',**({k:m[k] for k in ('plan','tests','rollback')} if m else dict(plan=x.text('plan',2000,10),tests=x.text('tests',1000,5),rollback=x.text('rollback',1000,5))),state='Proposta')
    if c['problem']:
        import glpi101
        x.get('problema',c['problem'],glpi101.AREA)
    bad=conflicts(x,c);c['hash']=digest({k:c[k] for k in FIX});return dict(id=x.save('mudanca',c,'propor mudança')['id'],servicos=[x.items('ic')[i]['name'] for i in affected(x,ids) if x.items('ic')[i]['type']=='serviço'],conflitos=bad or 'nenhum')
def change_decide(x):
    c=x.get('mudanca',x.text('id',20));x.check('Aprovar entrega') if c['type']!='padrão' else x.role('Operações');c['type']=='padrão' or x.independent(c);require(c['state']=='Proposta',409)
    if x.pick('result',['aprovar','recusar'])=='recusar':return x.save('mudanca',dict(c,state='Recusada',note=x.text('note',400,3)),'recusar mudança') and None
    require(digest({k:c[k] for k in FIX})==c['hash'],409);bad=conflicts(x,c);require(not bad,409,'Conflito de janela com '+'; '.join(bad));x.save('mudanca',dict(c,state='Aprovada',approved=x.actor,note=x.text('note',400,3)),'aprovar mudança');I=x.items('ic')
    return dict(avisos=sum(notice(x,[c['id'],'mudança'],w,f"{c['title']}: {c['window'][0][:16]} a {c['window'][1][:16]}",c['id']) for w in {I[i]['owner'] for i in affected(x,c['items'])}))
def reschedule(x):
    c=x.get('mudanca',x.text('id',20));x.role('Operações','Engenharia');require(c['state'] in ('Proposta','Aprovada'),409);c=dict(c,window=window(x),state='Proposta',approved='',author=x.actor);x.save('mudanca',dict(c,hash=digest({k:c[k] for k in FIX})),'reprogramar mudança');return dict(situacao='Proposta: exige nova aprovação')
def execute(x):
    """Registra a execução manual. O ForgeIA não aplica a mudança."""
    c=x.get('mudanca',x.text('id',20));x.role('Operações');require(c['state']=='Aprovada',409);now=support89.clock(x);require(P(c['window'][0])<=now<=P(c['window'][1]),409,'Fora da janela aprovada');r=x.pick('result',['concluída','revertida']);x.save('mudanca',dict(c,state='Aguardando revisão',result=r,executed=now.isoformat(),evidence=x.text('evidence',600,5)),'registrar execução')
def after(x):c=x.get('mudanca',x.text('id',20));x.role('Operações','Produto','QA');require(c['state']=='Aguardando revisão',409);x.independent(c);x.save('mudanca',dict(c,state='Revisada',lessons=x.text('lessons',600,5),reviewed=x.actor),'revisar mudança')
def bind(x):
    support89.attends(x);t=x.get('chamado',x.text('ticket',20),SUP);i=x.get('ic',x.text('service',20));require(i['type']=='serviço',422,'Escolha um serviço');require(t['id'] not in x.items('prazo'),409,'O prazo já começou com outro acordo');x.save('chamado',dict(support89.event(x,t,'Serviço',i['name']),service=i['id']),'vincular serviço',SUP)


def view(x):
    F=evo.field;team=x.job in ('Operações','Engenharia');now=support89.clock(x);I=x.items('ic');T=x.items('chamado',SUP);ics=[dict(id=i['id'],name=f"{i['name']} · {i['type']}") for i in I.values()];people=support89.staff(x);cals=[dict(id=c['id'],name=c['name']) for c in x.items('calendario').values()];cal={c['id']:c['name'] for c in cals};S=x.items('satisfacao').values();out=[]
    mine=[d for d in x.items('prazo').values() if d['id'] in T and (team or x.job=='Produto' or T[d['id']]['requester']==x.actor)]
    def clock(d):
        t=T[d['id']];M=measure(x,d,now);M=M if team or x.job=='Produto' else M[:2];e=dict(id=d['id']);wait=any(not p['to'] for p in d['pauses']);fm=[]
        if team and not d['solved']:
            if not d['response']:fm.append(evo.form('respond','Responder',F('text','Resposta ao solicitante','textarea'),extra=e))
            fm.append(evo.form('pause','Pausar prazo',F('reason','Motivo','text',PAUSES),F('note','Justificativa','textarea'),extra=e) if not wait else evo.form('resume','Retomar prazo',extra=e))
            fm+=[evo.form('handover','Trocar equipe',F('level','Nível','text',[l for l in support89.LEVELS if l!=t['level']]),F('reason','Motivo'),extra=e),evo.form('solve','Resolver',F('text','Solução','textarea'),extra=e)]
        if t['requester']==x.actor and t['status'] in ('Resolvido','Fechado') and not any(s['ticket']==t['id'] for s in S):fm.append(evo.form('survey','Avaliar atendimento',F('score','Nota de 1 a 5','number',value=5),F('comment','Comentário',optional=True),F('consent','Autorizo o uso desta resposta para melhorar o atendimento','checkbox'),extra=e))
        worst=next((s for s in ('Violado','Em aviso') if any(m['state']==s for m in M)),'Prazo pausado' if wait else 'No prazo' if not d['solved'] else 'Cumprido')
        return evo.card(f"{d['number']} · {t['title']}",f"Prioridade {d['priority']} · equipe {t['level']}",badge=worst,key=d['id'],forms=fm,table=evo.table(['Meta','Usado','Limite','Vence','Situação'],[[m['goal'],f"{m['used']:.0f} min",f"{m['minutes']} min",m['due'].strftime('%d/%m %H:%M') if m['due'] and m['open'] else '',m['state']] for m in M]))
    order={'Violado':0,'Em aviso':1};cards=sorted((clock(d) for d in mine),key=lambda c:order.get(c['badge'],2))[:500]
    out.append(evo.section('Prazos dos chamados','Minutos úteis conforme o calendário do acordo.',cards=cards,forms=[evo.form('check','Conferir prazos agora')] if team else []))
    C=sorted(x.items('mudanca').values(),key=lambda c:c['window'][0],reverse=True)[:500]
    def chg(c):
        e=dict(id=c['id']);fm=[];aff=affected(x,c['items'])
        if c['state']=='Proposta' and x.job=='Operações' and (c['author']!=x.actor or c['type']=='padrão'):fm.append(evo.form('change_decide','Decidir',F('result','Decisão','text',['aprovar','recusar']),F('note','Motivo'),extra=e))
        if c['state'] in ('Proposta','Aprovada') and team:fm.append(evo.form('reschedule','Reprogramar',F('from','Início','datetime-local'),F('to','Fim','datetime-local'),extra=e))
        if c['state']=='Aprovada' and x.job=='Operações':fm.append(evo.form('execute','Registrar execução manual',F('result','Resultado','text',['concluída','revertida']),F('evidence','Evidência','textarea'),extra=e))
        if c['state']=='Aguardando revisão' and c['author']!=x.actor and x.job in ('Operações','Produto','QA'):fm.append(evo.form('after','Revisar resultado',F('lessons','O que aprendemos','textarea'),extra=e))
        return evo.card(c['title'],f"{c['type']} · risco {c['risk']} · {c['window'][0][:16].replace('T',' ')} a {c['window'][1][11:16]}",'Serviços afetados: '+(', '.join(I[i]['name'] for i in aff if I[i]['type']=='serviço') or 'nenhum'),'Impacto: '+c['impact'],'Plano: '+c['plan'],'Teste: '+c['tests'],'Retorno: '+c['rollback'],c.get('lessons') and 'Revisão: '+c['lessons'],badge=c['state'],key=c['id'],forms=fm)
    if team or x.job in ('Produto','QA'):
        M=x.items('modelo').values();base=[F('title','Título'),F('type','Tipo','text',TYPES),F('items','Itens alterados','multi',ics),F('from','Início','datetime-local'),F('to','Fim','datetime-local'),F('risk','Risco','text',support89.SCALE),F('impact','Impacto'),F('plan','Plano','textarea',optional=True),F('tests','Plano de teste','textarea',optional=True),F('rollback','Plano de retorno','textarea',optional=True),F('ticket','Chamado, se emergencial','text',[dict(id=t['id'],name=t['number']) for t in list(T.values())[-60:]],optional=True),F('model','Modelo, se padrão','text',[dict(id=m['id'],name=m['title']) for m in M if m['state']=='Aprovado'],optional=True)]
        out+=[evo.section('Mudanças','Aprovar não executa. A execução é manual e registrada dentro da janela.',cards=[chg(c) for c in C],forms=[evo.form('change','Propor mudança',*base),evo.form('model','Propor modelo de mudança padrão',F('title','Título'),F('plan','Plano','textarea'),F('tests','Plano de teste','textarea'),F('rollback','Plano de retorno','textarea'))] if team else []),
            evo.section('Modelos de mudança padrão',open=False,cards=[evo.card(m['title'],m['plan'],badge=m['state'],key=m['id'],forms=[evo.form('model_decide','Decidir',F('result','Decisão','text',['aprovar','recusar']),extra=dict(id=m['id']))] if m['state']=='Em revisão' and m['author']!=x.actor and x.job in ('Operações','Produto') else []) for m in M]),
            evo.section('Serviços e itens de configuração',open=False,table=evo.table(['Item','Tipo','Responsável','Substituto','Versão','Criticidade','Relações'],[[i['name'],i['type'],i['owner'],i['backup'],i['version'],i['criticality'],'; '.join(l['type']+' '+I[l['to']]['name'] for l in i['links'])] for i in I.values()]),forms=[evo.form('impact','Ver serviços afetados',F('items','Itens','multi',ics))]+([evo.form('item','Registrar item',F('type','Tipo','text',CI),F('name','Nome'),F('owner','Responsável','text',people),F('backup','Substituto','text',people),F('version','Versão'),F('criticality','Criticidade','text',support89.SCALE),F('stage','Ambiente')),evo.form('relate','Relacionar itens',F('from','Item','text',ics),F('relation','Relação','text',REL),F('to','Outro item','text',ics)),evo.form('bind','Vincular chamado a serviço',F('ticket','Chamado','text',[dict(id=t['id'],name=t['number']) for t in list(T.values())[-60:]]),F('service','Serviço','text',[dict(id=i['id'],name=i['name']) for i in I.values() if i['type']=='serviço']))] if team else [])+([evo.form('adopt','Importar inventário observado')] if x.job=='Operações' else [])),
            evo.section('Acordos e calendários',open=False,cards=[evo.card(f"{a['type']} · {I[a['service']]['name'] if a['service'] else 'todos os serviços'}",'Calendário: '+cal[a['calendar']],f"Aviso em {a['warn']}% · escalona para {a['manager']}",badge=a['state'],key=a['id'],table=evo.table(['Prioridade','Resposta (min)','Solução (min)'],[[p,*v] for p,v in a['targets'].items()]),forms=[evo.form('agreement_decide','Decidir',F('result','Decisão','text',['aprovar','recusar']),extra=dict(id=a['id']))] if a['state']=='Em revisão' and a['author']!=x.actor and x.job in ('Operações','Produto') else []) for a in list(x.items('acordo').values())[-500:][::-1]],table=evo.table(['Calendário','Fuso','Expediente','Feriados'],[[c['name'],c['zone'],f"{c['start']//60}h às {c['end']//60}h",', '.join(c['holidays'])] for c in x.items('calendario').values()]),forms=[evo.form('calendar','Definir calendário',F('name','Nome'),F('zone','Fuso','text',ZONES,ZONES[0]),F('start','Início','number',value=8),F('end','Fim','number',value=18),F('days','Dias','multi',[dict(id=str(i),name=n) for i,n in enumerate(['Segunda','Terça','Quarta','Quinta','Sexta','Sábado','Domingo'])]),F('holidays','Feriados, separados por vírgula',optional=True)),evo.form('agreement','Propor acordo',F('type','Tipo','text',['SLA','OLA']),F('calendar','Calendário','text',cals),F('service','Serviço, se específico','text',[dict(id=i['id'],name=i['name']) for i in I.values() if i['type']=='serviço'],optional=True),*[f for i,p in enumerate(PRIO) for f in (F(f'r{i}',f'{p}: resposta (min)','number',value=DEFAULT[p][0]),F(f's{i}',f'{p}: solução (min)','number',value=DEFAULT[p][1]))],F('warn','Avisar em %','number',value=80),F('manager','Escalonar para','text',people))] if x.job in ('Operações','Produto') else []),
            evo.section('Plantões',open=False,cards=[evo.card(f"{s['level']} · {s['person']}",f"{s['from'][:16].replace('T',' ')} a {s['to'][:16].replace('T',' ')}",'Substituto: '+s['backup'],badge='Substituto em ação' if s['absent'] else 'Titular',key=s['id'],actions=[evo.action('absent','Titular voltou' if s['absent'] else 'Titular ausente',id=s['id'])] if x.job=='Operações' else []) for s in list(x.items('plantao').values())[-500:][::-1]],forms=[evo.form('shift','Definir plantão',F('level','Nível','text',support89.LEVELS),F('person','Titular','text',people),F('backup','Substituto','text',people),F('from','Início','datetime-local'),F('to','Fim','datetime-local'))] if x.job=='Operações' else []),
            evo.section('Satisfação','Médias aparecem a partir de três respostas com consentimento.',open=False,cards=[evo.card('Média',f"{sum(s['score'] for s in S)/len(S):.1f} de 5" if len(S)>=3 else 'Respostas insuficientes',f'{len(S)} respostas')])]
    out.append(evo.section('Avisos interceptados','Nenhuma mensagem sai do laboratório.',open=False,table=evo.table(['Para','Aviso','Registrado em'],[[a['to'],a['text'],evo.hora(a['at'])] for a in sorted(x.items('aviso').values(),key=lambda a:a['at'],reverse=True) if a['to']==x.actor or team][:500])))
    return dict(title=AREA,intro='Prazos contam só o expediente. Pausa exige motivo.',sections=out)


OPS={k:globals()[k] for k in ('calendar','agreement','agreement_decide','shift','absent','check','respond','pause','resume','handover','solve','status','survey','item','relate','adopt','impact','model','model_decide','change','change_decide','reschedule','execute','after','bind')}
READS=('status','impact')
