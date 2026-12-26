"""Etapa 92 · backlog, sprint, Kanban, Gantt, fluxograma e intercâmbio com Microsoft Project sobre o mesmo registro de item."""
import csv,io,json,re
import datetime as dt
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape
import evo
from catalog import digest,require

AREA='Produto e planejamento'
TYPES=['Épico','História','Requisito','Tarefa','Marco'];COLS=['A fazer','Em andamento','Em revisão','Concluído'];PRIOS=['Alta','Média','Baixa'];LANES=['Produto','Desenvolvimento','Qualidade','Operação']
NS='http://schemas.microsoft.com/project';MAX=300
LOSS={'criteria':'critérios de aceite','points':'pontos de estimativa','lane':'raia do Kanban','sprint':'sprint','state':'coluna do Kanban (vira percentual concluído)','type':'tipo do item (só resumo e marco são preservados)'}


def day(v,name='data'):
    try:return dt.date.fromisoformat(v)
    except (TypeError,ValueError):require(False,422,f'{name}: use AAAA-MM-DD')
def plan_of(x,ident=None):return x.get('plano',ident or x.text('plan',20))
def items_of(x,plan):return sorted((i for i in x.items('item').values() if i['plan']==plan and not i.get('archived')),key=lambda i:i['uid'])


class Calendar:
    """Dias úteis do plano. Índice 0 é o primeiro dia útil a partir do início."""
    def __init__(s,plan):
        s.days=set(plan['weekdays']);s.off=set(plan['holidays']);s.list=[];s.next=day(plan['start'])
    def works(s,d):return d.weekday() in s.days and d.isoformat() not in s.off
    def at(s,i):
        while len(s.list)<=i:
            if s.works(s.next):s.list.append(s.next)
            s.next+=dt.timedelta(1);require(len(s.list)<6000,422,'Cronograma longo demais')
        return s.list[i]
    def index(s,d):
        """Primeiro dia útil igual ou posterior a d."""
        i=0
        while s.at(i)<d:i+=1
        return i


def schedule(plan,items):
    """Caminho crítico em dias úteis, dependência término-início com folga. Recusa ciclo."""
    cal=Calendar(plan);by={i['uid']:i for i in items};kids={}
    for i in items:
        if i['parent']:kids.setdefault(i['parent'],[]).append(i['uid'])
    leaf=[u for u in by if u not in kids];pred={u:[] for u in leaf};succ={u:[] for u in leaf}
    def leaves(u):
        out=[];todo=[u]
        while todo:
            k=todo.pop()
            if k in kids:todo+=kids[k]
            elif k in by:out.append(k)
        return out
    # Dependência de um resumo vale para suas folhas; assim o ciclo indireto também aparece.
    for i in items:
        for d in i['deps']:
            require(d['uid'] in by,422,f"Dependência inexistente: {d['uid']}")
            for u in leaves(i['uid']):
                for p in leaves(d['uid']):pred[u].append((p,d['lag']));succ[p].append((u,d['lag']))
    left={u:len(pred[u]) for u in leaf};ready=[u for u in leaf if not left[u]];order=[]
    while ready:
        u=ready.pop(0);order.append(u)
        for v,_ in succ[u]:
            left[v]-=1
            if not left[v]:ready.append(v)
    stuck=sorted(set(leaf)-set(order));require(not stuck,422,'Ciclo de dependências entre os itens '+', '.join(f"{u} ({by[u]['title']})" for u in stuck[:6]))
    es={};ef={}
    for u in order:
        i=by[u];es[u]=max([0]+[ef[p]+lag for p,lag in pred[u]]+([cal.index(day(i['not_before']))] if i.get('not_before') else []));ef[u]=es[u]+i['days']
    end=max(ef.values(),default=0);ls={}
    for u in reversed(order):ls[u]=min([end]+[ls[v]-lag for v,lag in succ[u]])-by[u]['days']
    out={}
    for u in leaf:
        d=by[u]['days'];out[u]=dict(start=cal.at(es[u] if d or not es[u] else es[u]-1).isoformat(),finish=cal.at(max(es[u]+d-1,0) if d else max(es[u]-1,0)).isoformat(),slack=ls[u]-es[u],critical=ls[u]==es[u],summary=False)
    for u in kids:
        if u not in by:continue
        k=[out[v] for v in leaves(u) if v in out]
        if k:out[u]=dict(start=min(v['start'] for v in k),finish=max(v['finish'] for v in k),slack=min(v['slack'] for v in k),critical=any(v['critical'] for v in k),summary=True)
    return out,dict(finish=max((v['finish'] for v in out.values()),default=plan['start']),working_days=end)


def clean(x,plan,a,old=None,known=None):
    """Item válido a partir de dados da tela ou da importação."""
    y=evo.Ctx(x.c,x.org,x.project,x.actor,x.area,a,x.version,x.log);known=known if known is not None else {i['uid'] for i in items_of(x,plan['id'])};old=old or {};typ=y.pick('type',TYPES,old.get('type','Tarefa'))
    parent=y.num('parent',0,99999,old.get('parent',0));require(not parent or parent in known,422,'Item superior inexistente')
    deps=a.get('deps',old.get('deps',[]))
    if isinstance(deps,str):
        found=[re.fullmatch(r'\s*(\d+)(?:\s*\+\s*(\d+))?\s*',d) for d in deps.split(',') if d.strip()];require(all(found),422,'Dependências: números separados por vírgula, com folga opcional, como 3, 5+2');deps=[dict(uid=int(m[1]),lag=int(m[2] or 0)) for m in found]
    require(isinstance(deps,list) and len(deps)<=30 and all(d['uid'] in known and 0<=d['lag']<=400 for d in deps),422,'Dependência inexistente neste plano')
    nb=a.get('not_before',old.get('not_before',''));nb and day(nb,'não iniciar antes')
    crit=y.args.get('criteria',old.get('criteria',''));require(isinstance(crit,str) and len(crit)<=2000,422)
    return dict(old,plan=plan['id'],type=typ,title=y.text('title',160,3) if 'title' in a or not old else old['title'],parent=parent,deps=deps,not_before=nb or '',criteria=crit,priority=y.pick('priority',PRIOS,old.get('priority','Média')),
        points=y.num('points',0,100,old.get('points',0)),days=0 if typ=='Marco' else y.num('days',1,400,old.get('days') or 1),lane=y.pick('lane',LANES,old.get('lane','Desenvolvimento')),resource=str(a.get('resource',old.get('resource','')))[:60],state=old.get('state','A fazer'),sprint=old.get('sprint',''),actual_start=old.get('actual_start',''),actual_finish=old.get('actual_finish',''),rev=old.get('rev',0)+1)
def check_tree(items):
    by={i['uid']:i for i in items}
    for i in items:
        seen=set();u=i['uid']
        while u:
            require(u not in seen,422,'A hierarquia forma um ciclo');seen.add(u);u=by[u]['parent'] if u in by else 0
        up=i['parent']
        while up:require(up not in [d['uid'] for d in i['deps']],422,'Um item não pode depender do próprio superior');up=by[up]['parent']


def new_plan(x):
    x.check('Editar');wd=[int(v) for v in x.many('weekdays',['0','1','2','3','4','5','6'])] or [0,1,2,3,4];hol=x.many('holidays',limit=60);[day(h,'feriado') for h in hol]
    return dict(id=x.save('plano',dict(name=x.text('name',80,3),start=day(x.args.get('start'),'início').isoformat(),weekdays=sorted(set(wd)),holidays=sorted(set(hol)),wip={'Em andamento':x.num('wip_doing',1,50,3),'Em revisão':x.num('wip_review',1,50,2)},next=1,baseline=None),'criar plano')['id'])
def save_item(x):
    x.check('Editar');plan=plan_of(x);all_=items_of(x,plan['id']);uid=x.num('uid',0,99999,0);old=next((i for i in all_ if i['uid']==uid),None);require(not uid or old,404)
    if old:require(x.num('rev',0,99999,old['rev'])==old['rev'],409,'Este item mudou desde que você abriu')
    require(old or len(all_)<MAX,422,f'Limite de {MAX} itens por plano');item=clean(x,plan,{k:v for k,v in x.args.items() if v!='' or k in ('deps','not_before')},old);item['uid']=uid or plan['next'];trial=[i for i in all_ if i is not old]+[item]
    check_tree(trial);result,total=schedule(plan,trial)
    if not old:x.save('plano',dict(plan,next=plan['next']+1),'numerar item')
    d=x.save('item',item,'salvar item');return dict(uid=item['uid'],id=d['id'],rev=item['rev'],termino_do_plano=total['finish'])


def breakdown(x):
    """Requisito → tarefas: uma linha por tarefa, `título | dias | responsável | linhas anteriores`."""
    x.check('Editar');plan=plan_of(x);uid=x.num('uid',1,99999);req=next((i for i in items_of(x,plan['id']) if i['uid']==uid),None);require(req and req['type'] in ('Requisito','História'),404,'Escolha um requisito ou história');require(req['criteria'].strip(),409,'Informe os critérios de aceite antes de dividir em tarefas')
    lines=[l for l in x.text('tasks',4000,3).splitlines() if l.strip()][:40];first=plan['next'];known={i['uid'] for i in items_of(x,plan['id'])}|set(range(first,first+len(lines)));made=[]
    for n,l in enumerate(lines):
        p=[v.strip() for v in l.split('|')]+['']*4;require(p[1].isdigit(),422,f'Linha {n+1}: informe os dias');prev=[int(v) for v in re.findall(r'\d+',p[3])];require(all(0<v<=len(lines) and v!=n+1 for v in prev),422,f'Linha {n+1}: linha anterior inválida')
        made.append(dict(clean(x,plan,dict(type='Tarefa',title=p[0],days=int(p[1]),resource=p[2],parent=uid,deps=[dict(uid=first+v-1,lag=0) for v in prev],priority=req['priority']),None,known),uid=first+n))
    trial=items_of(x,plan['id'])+made;check_tree(trial);_,total=schedule(plan,trial);x.save('plano',dict(plan,next=first+len(lines)),'numerar itens')
    for i in made:x.save('item',i,'criar tarefa do requisito')
    return dict(tarefas=[i['uid'] for i in made],termino=total['finish'])


def move(x):
    """Única porta de mudança de coluna: limite de WIP, sequência e aceite valem para mouse, teclado e API."""
    x.check('Editar');i=x.get('item',x.text('id',20));plan=plan_of(x,i['plan']);to=x.pick('to',COLS);require(x.num('rev',0,99999)==i['rev'],409,'Cartão movido por outra pessoa. Atualize e repita.');require(to!=i['state'],409,'O cartão já está nesta coluna')
    all_=items_of(x,plan['id']);limit=plan['wip'].get(to);count=sum(j['state']==to for j in all_)
    require(not limit or count<limit,409,f'Limite de {limit} em {to} atingido: conclua um cartão antes');kids=[j for j in all_ if j['parent']==i['uid']];today=evo.now()[:10];upd=dict(state=to)
    if to in ('Em andamento','Em revisão') and not i['actual_start']:upd['actual_start']=today
    if to=='Concluído':
        require(all(k['state']=='Concluído' for k in kids),409,'Há tarefas abertas neste item')
        if i['type'] in ('História','Requisito','Épico'):x.role('Produto');require(i['criteria'].strip(),409,'Sem critério de aceite não há como concluir')
        else:require(i['state']!='A fazer' or i['type']=='Marco',409,'Inicie a tarefa antes de concluir')
        upd|=dict(actual_start=i['actual_start'] or today,actual_finish=today)
    else:upd['actual_finish']=''
    d=x.save('item',dict(i,**upd,rev=i['rev']+1),'mover '+i['state']+' → '+to);return dict(item=i['uid'],coluna=to,rev=d['rev'])
def actual(x):
    x.check('Editar');i=x.get('item',x.text('id',20));s,f=x.args.get('start') or '',x.args.get('finish') or '';s and day(s);f and day(f);require(not f or (s and s<=f),422,'O término real precisa ser igual ou posterior ao início');x.save('item',dict(i,actual_start=s,actual_finish=f,rev=i['rev']+1),'registrar real')
def archive(x):
    x.check('Editar');i=x.get('item',x.text('id',20));all_=items_of(x,i['plan']);used=[j['uid'] for j in all_ if j['parent']==i['uid'] or i['uid'] in [d['uid'] for d in j['deps']]];require(not used,409,f'Item usado por {used}');x.save('item',dict(i,archived=True,rev=i['rev']+1),'arquivar item')


def sprint(x):
    x.role('Produto');plan=plan_of(x);a,b=day(x.args.get('start')),day(x.args.get('end'));require(a<b and (b-a).days<=60,422,'Sprint de até 60 dias');return dict(id=x.save('sprint',dict(plan=plan['id'],name=x.text('name',60,3),goal=x.text('goal',400,5),start=a.isoformat(),end=b.isoformat(),capacity=x.num('capacity',1,500),state='Planejada',scope=[],review='',retro=''),'planejar sprint')['id'])
def sprint_add(x):
    x.check('Editar');s=x.get('sprint',x.text('id',20));require(s['state']=='Planejada',409,'A meta já foi assumida: ajuste na próxima sprint');uids=[int(v) for v in x.many('items',limit=60) if v.isdigit()];all_={i['uid']:i for i in items_of(x,s['plan'])};require(uids and all(u in all_ and all_[u]['type'] in ('História','Requisito','Tarefa') for u in uids),422,'Itens inválidos')
    require(all(not all_[u]['sprint'] or all_[u]['sprint']==s['id'] for u in uids),409,'Item já está em outra sprint');new=sorted(set(s['scope'])|set(uids));points=sum(all_[u]['points'] for u in new);require(points<=s['capacity'],409,f"Capacidade de {s['capacity']} pontos excedida: {points}")
    for u in uids:x.save('item',dict(all_[u],sprint=s['id'],rev=all_[u]['rev']+1),'incluir na sprint')
    x.save('sprint',dict(s,scope=new),'incluir itens');return dict(pontos=points,capacidade=s['capacity'])
def sprint_state(x):
    s=x.get('sprint',x.text('id',20));x.role('Produto')
    if x.pick('to',['Ativa','Encerrada'])=='Ativa':
        require(s['state']=='Planejada' and s['scope'],409,'Inclua itens antes de iniciar');require(not any(o['state']=='Ativa' and o['plan']==s['plan'] for o in x.items('sprint').values()),409,'Já há sprint ativa neste plano');x.save('sprint',dict(s,state='Ativa'),'iniciar sprint');return
    require(s['state']=='Ativa',409);review,retro=x.text('review',1500,10),x.text('retro',1500,10);all_={i['uid']:i for i in items_of(x,s['plan'])};done=[u for u in s['scope'] if u in all_ and all_[u]['state']=='Concluído'];back=[u for u in s['scope'] if u in all_ and u not in done]
    for u in back:x.save('item',dict(all_[u],sprint='',rev=all_[u]['rev']+1),'devolver ao backlog')
    x.save('sprint',dict(s,state='Encerrada',review=review,retro=retro,done=done,returned=back,velocity=sum(all_[u]['points'] for u in done)),'encerrar sprint');return dict(concluidos=done,devolvidos=back,velocidade=sum(all_[u]['points'] for u in done))


def baseline(x):
    x.role('Produto');plan=plan_of(x);r,t=schedule(plan,items_of(x,plan['id']));require(r,409,'Plano vazio');n=(plan['baseline'] or {}).get('number',0)+1
    x.save('plano',dict(plan,baseline=dict(number=n,at=evo.now(),by=x.actor,reason=x.text('reason',300,5),finish=t['finish'],items={str(u):[v['start'],v['finish']] for u,v in r.items()})),'gravar linha de base');return dict(linha=n,termino=t['finish'])
def rows(x,plan):
    items=items_of(x,plan['id']);r,t=schedule(plan,items);base=(plan['baseline'] or {}).get('items',{});today=evo.now()[:10];by={i['uid']:i for i in items};out=[]
    def level(i):
        n=0
        while i['parent'] and n<20:i=by[i['parent']];n+=1
        return n
    kids={}
    for i in items:kids.setdefault(i['parent'],[]).append(i)
    def walk(p):
        for i in kids.get(p,[]):
            v=r.get(i['uid'])
            if v:
                b=base.get(str(i['uid']));late=(day(i['actual_finish'] or v['finish'])-day(b[1])).days if b else None
                out.append(dict(uid=i['uid'],id=i['id'],title=i['title'],type=i['type'],level=level(i),deps=[d['uid'] for d in i['deps']],resource=i['resource'],state=i['state'],**v,baseline=b,actual=[i['actual_start'],i['actual_finish']],delta=late,overdue=not i['actual_finish'] and v['finish']<today))
            walk(i['uid'])
    walk(0);return out,t
def deviation(x):
    plan=plan_of(x);require(plan['baseline'],409,'Grave uma linha de base primeiro');r,t=rows(x,plan);return dict(linha_de_base=plan['baseline']['finish'],previsto=t['finish'],itens=[dict(item=i['uid'],titulo=i['title'],planejado=i['baseline'][1] if i['baseline'] else 'item novo',previsto_ou_real=i['actual'][1] or i['finish'],diferenca_dias=i['delta'] if i['delta'] is not None else 'sem base',critica=i['critical']) for i in r])


# ---------- Microsoft Project ----------
def export(x):
    """XML documentado do Project para desktop. MPP não é gerado nem lido."""
    plan=plan_of(x);fmt=x.pick('format',['XML','CSV']);r,t=rows(x,plan);all_={i['uid']:i for i in items_of(x,plan['id'])};pct=lambda i:{'A fazer':0,'Concluído':100}.get(i['state'],50);prio={'Alta':700,'Média':500,'Baixa':300}
    if fmt=='CSV':
        body=evo.to_csv(['ID','Nível','Nome','Tipo','Duração (dias)','Início','Término','Predecessoras','Recurso','Critérios','Pontos','Raia','Coluna'],[[i['uid'],i['level']+1,i['title'],i['type'],all_[i['uid']]['days'],i['start'],i['finish'],', '.join(f"{d['uid']}+{d['lag']}" if d['lag'] else str(d['uid']) for d in all_[i['uid']]['deps']),i['resource'],all_[i['uid']]['criteria'],all_[i['uid']]['points'],all_[i['uid']]['lane'],i['state']] for i in r])
    else:
        res=sorted({i['resource'] for i in r if i['resource']});o=lambda t,v:f'<{t}>{escape(str(v))}</{t}>';iso=lambda d,h:f'{d}T{h}:00:00'
        week=''.join(f'<WeekDay><DayType>{(d+1)%7+1}</DayType><DayWorking>{int(d in plan["weekdays"])}</DayWorking>'+('<WorkingTimes><WorkingTime><FromTime>08:00:00</FromTime><ToTime>12:00:00</ToTime></WorkingTime><WorkingTime><FromTime>13:00:00</FromTime><ToTime>17:00:00</ToTime></WorkingTime></WorkingTimes>' if d in plan['weekdays'] else '')+'</WeekDay>' for d in range(7))
        week+=''.join(f'<WeekDay><DayType>0</DayType><DayWorking>0</DayWorking><TimePeriod><FromDate>{h}T00:00:00</FromDate><ToDate>{h}T23:59:00</ToDate></TimePeriod></WeekDay>' for h in plan['holidays'])
        tasks='';assign=''
        for n,i in enumerate(r,1):
            q=all_[i['uid']];b=i['baseline'];tasks+='<Task>'+o('UID',i['uid'])+o('ID',n)+o('Name',i['title'])+o('Type',1)+o('OutlineLevel',i['level']+1)+o('Priority',prio[q['priority']])+o('Start',iso(i['start'],'08'))+o('Finish',iso(i['finish'],'17'))+o('Duration',f"PT{q['days']*8}H0M0S")+o('DurationFormat',7)+o('Milestone',int(i['type']=='Marco'))+o('Summary',int(i['summary']))+o('Critical',int(i['critical']))+o('PercentComplete',pct(i))+(o('ActualStart',iso(q['actual_start'],'08')) if q['actual_start'] else '')+(o('ActualFinish',iso(q['actual_finish'],'17')) if q['actual_finish'] else '')
            tasks+=(o('ConstraintType',4)+o('ConstraintDate',iso(q['not_before'],'08')) if q['not_before'] else o('ConstraintType',0))+''.join(f"<PredecessorLink><PredecessorUID>{d['uid']}</PredecessorUID><Type>1</Type><CrossProject>0</CrossProject><LinkLag>{d['lag']*4800}</LinkLag><LagFormat>7</LagFormat></PredecessorLink>" for d in q['deps'])+(f"<Baseline><Number>0</Number><Start>{iso(b[0],'08')}</Start><Finish>{iso(b[1],'17')}</Finish></Baseline>" if b else '')+'</Task>'
            if i['resource']:assign+=f"<Assignment><UID>{n}</UID><TaskUID>{i['uid']}</TaskUID><ResourceUID>{res.index(i['resource'])+1}</ResourceUID><Units>1</Units></Assignment>"
        body=f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Project xmlns="{NS}"><SaveVersion>14</SaveVersion>'+o('Name',plan['name'])+'<ScheduleFromStart>1</ScheduleFromStart>'+o('StartDate',iso(plan['start'],'08'))+'<CalendarUID>1</CalendarUID><MinutesPerDay>480</MinutesPerDay><MinutesPerWeek>'+str(480*len(plan['weekdays']))+'</MinutesPerWeek>'+f'<Calendars><Calendar><UID>1</UID><Name>ForgeIA</Name><IsBaseCalendar>1</IsBaseCalendar><WeekDays>{week}</WeekDays></Calendar></Calendars><Tasks>{tasks}</Tasks><Resources>'+''.join(f'<Resource><UID>{n}</UID><ID>{n}</ID>{o("Name",v)}<Type>1</Type></Resource>' for n,v in enumerate(res,1))+f'</Resources><Assignments>{assign}</Assignments></Project>'
        ET.fromstring(body)
    import base64
    return dict(name=f"plano-{plan['id']}.{fmt.lower()}",content=base64.b64encode(body.encode('utf-8-sig' if fmt=='CSV' else 'utf-8')).decode(),info=dict(edicao='Project para desktop, formato XML' if fmt=='XML' else 'Edições sem importação de XML: usar CSV ou Excel com mapeamento manual',hash=digest(body),perdas=list(LOSS.values()) if fmt=='XML' else ['calendário','linha de base','datas reais']))


def parse_xml(raw):
    require(isinstance(raw,str) and len(raw)<=1000000,413,'Arquivo até 1 MB');require('<!DOCTYPE' not in raw.upper() and '<!ENTITY' not in raw.upper(),422,'XML com DTD ou entidade não é aceito')
    try:root=ET.fromstring(raw.lstrip('\ufeff'))
    except ET.ParseError as e:require(False,422,f'XML inválido: {e}')
    require(root.tag=='{'+NS+'}Project',422,'Este XML não é do Microsoft Project');q=lambda e,t:(e.findtext('{'+NS+'}'+t) or '').strip();all_=lambda e,*p:e.findall('/'.join('{'+NS+'}'+k for k in p));lost=set()
    cal=next((c for c in all_(root,'Calendars','Calendar') if q(c,'UID')==(q(root,'CalendarUID') or '1')),None);week=[];hol=[]
    for w in all_(cal,'WeekDays','WeekDay') if cal is not None else []:
        t=q(w,'DayType')
        if t=='0':
            a=[q(p,'FromDate')[:10] for p in all_(w,'TimePeriod')][0];b=[q(p,'ToDate')[:10] for p in all_(w,'TimePeriod')][0]
            if q(w,'DayWorking')=='1':lost.add('dia de trabalho excepcional');continue
            d=day(a)
            while d<=day(b) and len(hol)<60:hol.append(d.isoformat());d+=dt.timedelta(1)
        elif q(w,'DayWorking')=='1':week.append((int(t)-2)%7)
    res={q(r,'UID'):q(r,'Name') for r in all_(root,'Resources','Resource')};who={}
    for a in all_(root,'Assignments','Assignment'):
        if q(a,'TaskUID') in who:lost.add('mais de um recurso por tarefa')
        else:who[q(a,'TaskUID')]=res.get(q(a,'ResourceUID'),'')
    per_day=int(q(root,'MinutesPerDay') or 480);out=[];stack=[]
    for t in all_(root,'Tasks','Task'):
        uid=int(q(t,'UID') or 0);lvl=int(q(t,'OutlineLevel') or 1)
        if uid==0 or lvl==0 or q(t,'IsNull')=='1' or not q(t,'Name'):continue
        stack=stack[:lvl-1];parent=stack[-1] if stack else 0;stack.append(uid);m=re.fullmatch(r'PT(\d+)H(\d+)M(\d+)S',q(t,'Duration') or 'PT8H0M0S');minutes=int(m[1])*60+int(m[2]) if m else 480;days=-(-minutes//per_day)
        if minutes%per_day:lost.add('duração em fração de dia, arredondada para cima')
        deps=[]
        for p in all_(t,'PredecessorLink'):
            if (q(p,'Type') or '1')!='1':lost.add('dependência diferente de término-início')
            lag=int(q(p,'LinkLag') or 0)
            if lag<0 or lag%(per_day*10):lost.add('folga negativa ou em fração de dia')
            deps.append(dict(uid=int(q(p,'PredecessorUID')),lag=max(0,lag//(per_day*10))))
        ct=q(t,'ConstraintType')
        if ct not in ('','0','4'):lost.add('restrição de data diferente de “não iniciar antes”')
        pr=int(q(t,'Priority') or 500);mile=q(t,'Milestone')=='1';b=next(((q(k,'Start')[:10],q(k,'Finish')[:10]) for k in all_(t,'Baseline') if q(k,'Number') in ('','0')),None);pc=int(q(t,'PercentComplete') or 0)
        out.append(dict(uid=uid,title=q(t,'Name')[:160],parent=parent,type='Marco' if mile else 'Épico' if q(t,'Summary')=='1' else 'Tarefa',days=max(1,min(days,400)),deps=deps,resource=who.get(str(uid),''),priority='Alta' if pr>500 else 'Baixa' if pr<500 else 'Média',not_before=q(t,'ConstraintDate')[:10] if ct=='4' else '',actual_start=q(t,'ActualStart')[:10],actual_finish=q(t,'ActualFinish')[:10],state='Concluído' if pc>=100 else 'Em andamento' if pc else 'A fazer',baseline=b))
    return dict(name=q(root,'Name') or q(root,'Title') or 'Plano importado',start=(q(root,'StartDate') or '')[:10],weekdays=sorted(week) or [0,1,2,3,4],holidays=sorted(set(hol)),tasks=out,lost=sorted(lost))
def load(x):
    """Importa sempre em plano novo; nada existente é sobrescrito."""
    x.check('Editar');p=parse_xml(x.args.get('file'));require(0<len(p['tasks'])<=MAX,422,f'De 1 a {MAX} tarefas');uids={t['uid'] for t in p['tasks']};require(len(uids)==len(p['tasks']),422,'UID repetido')
    base={str(t['uid']):list(t['baseline']) for t in p['tasks'] if t['baseline']};shell=dict(name=p['name'][:80],start=day(p['start'],'início').isoformat(),weekdays=p['weekdays'],holidays=p['holidays'],wip={'Em andamento':50,'Em revisão':50},next=max(uids)+1,imported=p['lost'],baseline=dict(number=0,at=evo.now(),by=x.actor,reason='importada',finish=max(b[1] for b in base.values()),items=base) if base else None);items=[]
    for t in p['tasks']:i=clean(x,dict(id='-'),{k:t[k] for k in ('title','type','parent','deps','resource','priority','not_before')}|({} if t['type']=='Marco' else dict(days=t['days'])),None,uids);items.append(dict(i,uid=t['uid'],state=t['state'],actual_start=t['actual_start'],actual_finish=t['actual_finish'],priority=t['priority']))
    check_tree(items);_,total=schedule(shell,items);plan=x.save('plano',shell,'importar plano')
    for i in items:x.save('item',dict(i,plan=plan['id']),'importar item')
    return dict(id=plan['id'],itens=len(items),termino=total['finish'],perdas_na_leitura=p['lost'] or ['nenhuma detectada'],nao_transportado=list(LOSS.values()))
def compare(x):
    """Diferença entre dois planos: usada para provar a ida e volta do arquivo."""
    a,b=plan_of(x),plan_of(x,x.text('other',20));A={r['uid']:r for r in rows(x,a)[0]};B={r['uid']:r for r in rows(x,b)[0]};qa={i['uid']:i for i in items_of(x,a['id'])};qb={i['uid']:i for i in items_of(x,b['id'])};diff=[]
    cal=[k for k in ('start','weekdays','holidays') if a[k]!=b[k]]
    for u in sorted(set(A)|set(B)):
        if u not in A or u not in B:diff.append(dict(item=u,campo='presença',origem=u in A,destino=u in B));continue
        for k in ('title','start','finish','critical','level','baseline'):
            if A[u][k]!=B[u][k]:diff.append(dict(item=u,campo=k,origem=A[u][k],destino=B[u][k]))
        for k in ('deps','resource','priority','not_before','actual_start','actual_finish','criteria','points','lane','sprint','state','type'):
            if qa[u][k]!=qb[u][k]:diff.append(dict(item=u,campo=k,origem=qa[u][k],destino=qb[u][k],perda=LOSS.get(k,'')))
    return dict(calendario_igual=not cal,itens=len(A),iguais_no_cronograma=not any(not d.get('perda') for d in diff),perdas_conhecidas=sorted({LOSS[d['campo']] for d in diff if d['campo'] in LOSS}),diferencas=diff[:200])


# ---------- Fluxograma ----------
NODES={'Início':'início','Tarefa':'tarefa','Decisão':'decisão','Paralelo':'abre caminhos simultâneos','Junção':'espera todos os caminhos','Fim':'fim'}
def flow_errors(d):
    n={k['id']:k for k in d['nodes']};E=d['edges'];err=[];out={k:[e for e in E if e['from']==k] for k in n};inn={k:[e for e in E if e['to']==k] for k in n}
    if any(e['from'] not in n or e['to'] not in n for e in E):return ['Ligação aponta para etapa inexistente']
    if len(n)!=len(d['nodes']):return ['Identificador repetido']
    starts=[k for k in n if n[k]['type']=='Início'];ends=[k for k in n if n[k]['type']=='Fim']
    if len(starts)!=1:err.append('Precisa de exatamente um início')
    if not ends:err.append('Precisa de ao menos um fim')
    def reach(seed,adj,key):
        seen=set(seed);todo=list(seed)
        while todo:
            for e in adj[todo.pop()]:
                if e[key] not in seen:seen.add(e[key]);todo.append(e[key])
        return seen
    if len(starts)==1:err+=[f"“{n[k]['label']}” não é alcançada" for k in n if k not in reach(starts,out,'to')]
    if ends:err+=[f"“{n[k]['label']}” não chega ao fim" for k in n if k not in reach(ends,inn,'from')]
    for k,v in n.items():
        t,l=v['type'],v['label'];go=[e for e in out[k] if not e.get('back')]
        if t=='Decisão' and (len(out[k])<2 or any(not e.get('label','').strip() for e in out[k]) or len({e['label'] for e in out[k]})<len(out[k])):err.append(f'Decisão “{l}” precisa de duas saídas com nomes diferentes')
        if t=='Paralelo' and len(go)<2:err.append(f'Paralelo “{l}” precisa de duas saídas')
        if t=='Junção' and len(inn[k])<2:err.append(f'Junção “{l}” precisa de duas entradas')
        if t=='Tarefa' and not v.get('owner'):err.append(f'“{l}” está sem responsável')
        if t in ('Tarefa','Junção','Início') and len(go)>1:err.append(f'“{l}” tem várias saídas: use Decisão ou Paralelo')
        if t=='Fim' and out[k]:err.append(f'Fim “{l}” não pode ter saída')
    # Volta só é aceita quando declarada como devolução.
    left={k:sum(not e.get('back') for e in inn[k]) for k in n};todo=[k for k in n if not left[k]];seen=0
    while todo:
        k=todo.pop();seen+=1
        for e in out[k]:
            if not e.get('back'):
                left[e['to']]-=1
                if not left[e['to']]:todo.append(e['to'])
    if seen<len(n):err.append('Há um ciclo sem marca de devolução')
    return err
def flow(x):
    x.check('Editar');d=x.args.get('diagram');require(isinstance(d,dict) and set(d)=={'nodes','edges'} and isinstance(d['nodes'],list) and isinstance(d['edges'],list) and 0<len(d['nodes'])<=80 and len(d['edges'])<=200 and len(json.dumps(d))<60000,422,'Diagrama inválido')
    try:
        d=dict(nodes=[dict(id=str(n['id'])[:30],type=n['type'],label=str(n['label'])[:80],owner=str(n.get('owner') or '')[:40],x=max(0,min(int(n['x']),4000)),y=max(0,min(int(n['y']),4000))) for n in d['nodes']],edges=[dict({'from':str(e['from']),'to':str(e['to'])},label=str(e.get('label') or '')[:40],back=bool(e.get('back'))) for e in d['edges']])
    except (KeyError,TypeError,ValueError,OverflowError,AttributeError):require(False,422,'Diagrama inválido')
    require(all(n['type'] in NODES and n['label'].strip() for n in d['nodes']),422,'Etapa sem tipo ou nome');slug=x.text('slug',40,3);require(re.fullmatch('[a-z][a-z0-9-]+',slug),422,'Identificador em minúsculas e hífen');old=x.items('fluxo').get(slug);v=(old or {}).get('version',0);require(x.num('base',0,9999)==v,409,f'O fluxo está na v{v}: atualize antes de salvar');err=flow_errors(d);state=x.pick('state',['Rascunho','Publicado'],'Rascunho');require(state!='Publicado' or not err,422,'Corrija antes de publicar: '+'; '.join(err[:5]))
    hist=((old or {}).get('history',[])+[dict(version=v+1,by=x.actor,at=evo.now(),diagram=d,state=state)])[-20:];x.save('fluxo',dict(id=slug,version=v+1,state=state,diagram=d,history=hist,errors=err),'salvar fluxo');return dict(fluxo=slug,versao=v+1,estado=state,pendencias=err or ['nenhuma'])
def flow_diff(x):
    f=x.get('fluxo',x.text('id',40));h={i['version']:i['diagram'] for i in f['history']};a,b=x.num('from',1,9999),x.num('to',1,9999);require(a in h and b in h,404,'Versão fora do histórico');k=lambda d:{n['id']:(n['type'],n['label'],n['owner']) for n in d['nodes']};e=lambda d:{(i['from'],i['to'],i['label'],i['back']) for i in d['edges']};A,B=k(h[a]),k(h[b])
    return dict(incluidas=[B[i][1] for i in B if i not in A],removidas=[A[i][1] for i in A if i not in B],alteradas=[f'{A[i]} → {B[i]}' for i in A if i in B and A[i]!=B[i]],ligacoes_novas=len(e(h[b])-e(h[a])),ligacoes_removidas=len(e(h[a])-e(h[b])))
SAMPLE=dict(nodes=[dict(id='a',type='Início',label='Pedido recebido',owner='',x=20,y=120),dict(id='b',type='Tarefa',label='Analisar',owner='Produto',x=200,y=120),dict(id='c',type='Decisão',label='Completo?',owner='Produto',x=380,y=120),dict(id='d',type='Fim',label='Encerrado',owner='',x=560,y=120)],edges=[{'from':'a','to':'b','label':'','back':False},{'from':'b','to':'c','label':'','back':False},{'from':'c','to':'d','label':'Sim','back':False},{'from':'c','to':'b','label':'Não','back':True}])


def view(x):
    F=evo.field;plans=sorted(x.items('plano').values(),key=lambda p:p['created'],reverse=True)[:500];P=[dict(id=p['id'],name=p['name']) for p in plans];want=x.args.get('plan');cur=next((p for p in plans if p['id']==want),plans[0] if plans else None);sec=[]
    if cur:
        r,t=rows(x,cur);items=items_of(x,cur['id']);E=dict(plan=cur['id']);sprints=[s for s in x.items('sprint').values() if s['plan']==cur['id']];U=[dict(id=str(i['uid']),name=f"{i['uid']} · {i['title']}") for i in items];sp={s['id']:s['name'] for s in sprints}
        sec+=[evo.section('Quadro Kanban',f"{cur['name']} · mova com o mouse ou com os botões de cada cartão.",widget=dict(name='Kanban',columns=[dict(name=c,limit=cur['wip'].get(c)) for c in COLS],lanes=LANES,cards=[dict(id=i['id'],rev=i['rev'],title=f"{i['uid']} · {i['title']}",state=i['state'],lane=i['lane'],note=' · '.join(filter(None,[i['type'],i['priority'],f"{i['points']} pts" if i['points'] else '',i['resource'],sp.get(i['sprint'],'')]))) for i in items],can=x.can('Editar'))),
            evo.section('Cronograma',f"Término previsto {t['finish']} · {t['working_days']} dias úteis · linha de base "+(cur['baseline']['finish'] if cur['baseline'] else 'não gravada'),widget=dict(name='Gantt',rows=r,today=evo.now()[:10],off=cur['holidays'],weekdays=cur['weekdays'])),
            evo.section('Backlog e roadmap',open=False,forms=[evo.form('save_item','Salvar item',F('uid','Número do item (0 para novo)','number',value=0),F('type','Tipo','text',TYPES),F('title','Título'),F('criteria','Critérios de aceite','textarea',optional=True),F('priority','Prioridade','text',PRIOS,'Média'),F('points','Pontos','number',value=0),F('days','Duração em dias úteis','number',value=1),F('parent','Item superior (0 para nenhum)','number',value=0),F('deps','Depende de, como 3, 5+2',optional=True),F('not_before','Não iniciar antes de','date',optional=True),F('resource','Responsável',optional=True),F('lane','Raia','text',LANES,'Desenvolvimento'),extra=E),
                evo.form('breakdown','Dividir requisito em tarefas',F('uid','Número do requisito','number'),F('tasks','Uma tarefa por linha: título | dias | responsável | linhas anteriores','textarea'),extra=E)],table=evo.table(['Nº','Item','Tipo','Critérios','Pontos','Prioridade','Período'],[[i['uid'],'— '*v['level']+i['title'],i['type'],i['criteria'],i['points'],i['priority'],v['start']+' a '+v['finish']] for v in r for i in [next(k for k in items if k['uid']==v['uid'])]])),
            evo.section('Sprints',open=False,forms=[evo.form('sprint','Planejar sprint',F('name','Nome'),F('goal','Meta','textarea'),F('start','Início','date'),F('end','Fim','date'),F('capacity','Capacidade em pontos','number'),extra=E)],cards=[evo.card(s['name'],'Meta: '+s['goal'],f"{s['start']} a {s['end']} · itens {s['scope'] or 'nenhum'}",s['review'] and 'Revisão: '+s['review'],s['retro'] and 'Retrospectiva: '+s['retro'],badge=s['state'],key=s['id'],actions=[evo.action('sprint_state','Iniciar',id=s['id'],to='Ativa')] if s['state']=='Planejada' else [],
                forms=[evo.form('sprint_add','Incluir itens',F('items','Itens','multi',U),extra=dict(id=s['id']))] if s['state']=='Planejada' else [evo.form('sprint_state','Encerrar sprint',F('review','Revisão','textarea'),F('retro','Retrospectiva','textarea'),extra=dict(id=s['id'],to='Encerrada'))] if s['state']=='Ativa' else []) for s in sprints]),
            evo.section('Linha de base e Microsoft Project','O XML atende ao Project para desktop. MPP não é gerado nem lido. '+('Perdas na importação deste plano: '+', '.join(cur['imported']) if cur.get('imported') else ''),open=False,forms=[evo.form('baseline','Gravar linha de base',F('reason','Motivo'),extra=E),evo.form('deviation','Comparar planejado e real',extra=E),evo.form('export','Exportar plano',F('format','Formato','text',['XML','CSV'],'XML'),extra=E),evo.form('compare','Comparar com outro plano',F('other','Outro plano','text',P),extra=E)])]
    flows=[evo.card(f['id'],f"v{f['version']} · "+(f"{len(f['errors'])} pendência(s): "+'; '.join(f['errors'][:3]) if f['errors'] else 'sem pendências'),badge=f['state'],key=f['id'],widget=dict(name='Fluxo',title=f['id'],diagram=f['diagram'],types=list(NODES),op='flow',extra=dict(slug=f['id'],base=f['version'])),forms=[evo.form('flow_diff','Comparar versões',F('from','De','number',value=max(1,f['version']-1)),F('to','Até','number',value=f['version']),extra=dict(id=f['id']))]) for f in evo.novos(x.items('fluxo').values())]
    return dict(title=AREA,intro='Backlog, sprint, quadro e cronograma mostram o mesmo registro.',sections=[evo.section('Planos',forms=[evo.form('list','Abrir plano',F('plan','Plano','text',P,cur['id'])),] if len(P)>1 else [],cards=[],table=None),*sec,
        evo.section('Novo plano',open=not cur,forms=[evo.form('new_plan','Criar plano',F('name','Nome'),F('start','Início','date'),F('weekdays','Dias úteis','multi',[dict(id=str(i),name=n) for i,n in enumerate(['Seg','Ter','Qua','Qui','Sex','Sáb','Dom'])],['0','1','2','3','4']),F('holidays','Feriados, datas separadas por vírgula',optional=True),F('wip_doing','Limite em andamento','number',value=3),F('wip_review','Limite em revisão','number',value=2)),evo.form('load','Importar XML do Project',F('file','Arquivo XML','textfile'))]),
        evo.section('Fluxogramas',open=False,cards=flows,widget=dict(name='Fluxo',title='Novo fluxo',diagram=SAMPLE,types=list(NODES),op='flow',extra=dict(base=0),slug=True))])


OPS={k:globals()[k] for k in ('new_plan','save_item','breakdown','move','actual','archive','sprint','sprint_add','sprint_state','baseline','deviation','export','load','compare','flow','flow_diff')}
READS=('deviation','export','compare','flow_diff')
