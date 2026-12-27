"""Direção lê o diário das áreas. Somente planos e decisões entram no próprio diário."""
import uuid
from catalog import require,digest
import area_kit,devkit68,skills68,gateway61,roster

AREA='Kit de Direção'
SOURCES={'Programação':'demand','Design':'delivery','Marketing':'delivery','Social & Conteúdo':'delivery',
         'Vendas':None,'Dados':None,'Finanças':None,'Operações':None,'Jurídico':None}
PANELS={('Kit de '+k if k!='Jurídico' else 'Kit Jurídico'):k for k in SOURCES}
APPROVED={'Aprovado por QA','Aprovada','Agendada','Aprovado','Aprovado em simulação','Ganha'}
PENDING={'Plano aguardando aprovação','Gerada','Produzida','Revisada','Pós-mortem','Aguardando aprovação','Proposta','Bloqueado'}


@skills68.handler('cenarios77','Direção','Comparar compromissos de orçamento')
def scenarios(a,p):
    b=a['budget']
    require(type(b)==int and 0<b<=100000000,422,'Orçamento inválido em centavos')
    return {name:dict(rate=n,allocation=b*n//100,reserve=b-b*n//100) for name,n in [('Conservador',60),('Base',80),('Expansão',95)]}


kit=area_kit.Kit('Direção','Helena','diretora executiva virtual',[
 devkit68.skill('planejamento-trimestral','cenarios77','Comparar cenários, priorizar riscos e sugerir decisões sem executar.',
 [dict(input=dict(budget=10000),expect=dict(Base=dict(reserve=2000))),dict(input=dict(budget=20000),expect=dict(Expansão=dict(allocation=19000)))])],
 [area_kit.tool('planejar77','Planejamento local com leitura do diário',dict(budget='integer'),dict(id='string'))])


def board(c,org,project):
    grouped={area:[] for area in SOURCES}
    rows=c.execute("""SELECT DISTINCT ON(area,info->>'id') area,seq,action,info->>'id' id,info->>'stage' stage,
        info->>'kind' kind, info->>'checked' checked,info->'metrics' IS NOT NULL measured
        FROM admin_log WHERE area=ANY(%s) AND info->>'project'=%s AND info->>'env'=%s
        ORDER BY area,info->>'id',seq DESC""",(list(PANELS),project,gateway61.ENV)).fetchall()
    for row in rows:
        area=PANELS[row['area']]
        if row['kind']!=SOURCES[area]:continue
        row['quality']=row['stage'] in APPROVED or (area=='Finanças' and row['checked']=='12') or (area=='Dados' and row['measured'])
        row['pending']=row['stage'] in PENDING
        grouped[area].append(row)
    indicators={k:dict(count=len(v),verified=sum(x['quality'] for x in v),pending=sum(x['pending'] for x in v),evidence=v) for k,v in grouped.items()}
    agents=[dict(id=k,name=r['label'],capacity=r['capacity']) for k,r in roster.roster(c,org,project).items() if r['status']=='Ativo' and r['validated']]
    jobs=[dict(id=k,cost=r['cost']) for k,r in gateway61.records(c,project)[0].items() if r['kind']=='job' and r['status']=='Concluído']
    return dict(indicators=indicators,agents=agents,capacity=sum(x['capacity'] for x in agents),
                jobs=jobs,spent=sum(x['cost'] for x in jobs),priorities=sorted(grouped,key=lambda k:-indicators[k]['pending']))


def manage(c,org,project,actor,cmd,version,log):
    def workflow(rows,person,op,a,me):
        require(me.job in ('Produto','Autoria'),403,'Acesso de planejamento restrito')
        if op=='list':
            return dict(board=board(c,org,project),plans=list(rows.values())[::-1][:500])
        if op=='plan':
            require(me.job=='Autoria',403,'Planejamento pela autoria')
            q=a.get('quarter')
            require(q in ('2027-T1','2027-T2','2027-T3','2027-T4'),422,'Trimestre inválido')
            snapshot=board(c,org,project)
            okrs=[]
            for area,title,increment in [('Marketing','Ampliar campanhas verificadas',2),('Vendas','Aumentar propostas aprovadas',3),('Social & Conteúdo','Agendar pacotes revisados',2)]:
                base=snapshot['indicators'][area]['verified']
                okrs.append(dict(area=area,title=title,base=base,target=base+increment,increment=increment))
            return dict(id=uuid.uuid4().hex[:10],quarter=q,budget=a['budget'],scenarios=scenarios(a,{}),snapshot=snapshot,
                        provenance=digest(snapshot),okrs=okrs,author=person,suggestion='Priorizar revisão de '+snapshot['priorities'][0],decision=None)
        require(op=='decide' and me.job=='Produto',403,'Decisão exclusiva de Produto')
        plan=rows.get(a.get('id'))
        require(plan and not plan['decision'],409,'Plano inexistente ou já decidido')
        reason=a.get('reason')
        require(isinstance(reason,str) and 10<=len(reason.strip())<=300 and a.get('scenario') in plan['scenarios'],422,'Informe cenário e motivo')
        return dict(plan,decision=dict(person=person,reason=reason.strip(),scenario=a['scenario']))
    return kit.manage(c,org,project,actor,cmd,version,log,workflow)
