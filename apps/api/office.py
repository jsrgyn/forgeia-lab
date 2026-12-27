"""Authorized office projection. Status comes from operations, never inferred thoughts."""
import time
import access,backlog,roster,delegation,providers
from catalog import require

AREA='Fábrica ao vivo'


def manage(c,org,project,actor,cmd,version,log):
    require(cmd.op=='list')
    agents=roster.roster(c,org,project)
    items=backlog.history(c)
    work=c.execute("""SELECT id,code,state,audit,version,priority,emergency,available,beat,specialty
          FROM jobs ORDER BY emergency DESC,priority DESC,id""").fetchall()
    owned={}
    for j in work:
        j['agent']=roster.owner(j)
        j.pop('audit')
        if j['state'] in ('fila','executando','pausado','falhas','aguardando'):
            owned.setdefault(j['agent'],[]).append(j)
    tasks={x['info']['item']['id']:x['info']['item'] for x in c.execute(
        'SELECT info FROM admin_log WHERE area=%s ORDER BY seq',(delegation.AREA,))}
    people=[]
    import profiles83
    cards={}
    ps=profiles83.state(c,project)
    for k,a in ps['assignment'].items():
        last={}
        for e in sorted(ps['evaluation'].values(),key=lambda e:e['at']):
            if e['agent']==k:last[e['exercise']]=e
        cards[k]=dict(principal=ps['profile'].get(a['principal'],{}).get('name',''),
            specializations=[ps['profile'][x]['name'] for x in a['specializations'] if x in ps['profile']],
            evaluations=[dict(title=profiles83.EXERCISES[x]['title'],score=e['score']) for x,e in last.items()])
    for key,r in agents.items():
        if r['status']=='Inativo':
            continue
        active=owned.get(key,[])
        executing=next((j for j in active if j['state']=='executando'),None)
        msg=None
        task=next((t for t in tasks.values() if t['owner']==key and t['status']=='Executando'),None)
        status='Livre' if r['status']=='Ativo' else 'Pausado'
        if active:
            status={'fila':'Esperando fila','falhas':'Falha','pausado':'Pausado','aguardando':'Esperando humano'}.get(active[0]['state'],status)
        if task and task['messages'][-1]['type']=='delegate':
            status='Conversando'
            msg=task['messages'][-1]['summary']
        if task and items[task['code']][-1]['state']=='Bloqueada':
            status='Bloqueado'
        if executing:
            status={'Programador':'Programando','QA':'Testando','Arquiteto':'Planejando','Líder técnico':'Planejando'}.get(r['function'],'Lendo')
        people.append({**{k:r[k] for k in ('id','area','function','level','human','skills','tool')},'name':r['label'],'code':r['code'],
            'state':status,'message':msg,'jobs':active,'model':task['model'] if task and task.get('model') else providers.engine()['name'],
            'deadline':task['deadline'] if task else None,'profile':cards.get(key),
            'history':[dict(code=j['code'],state=j['state'],version=j['version']) for j in work if j['agent']==key][:12]})
    import chat110
    talk=chat110.talking(c,project)
    for p in people:
        # Conversa recente aparece no escritório sem o texto; trabalho em execução tem precedência.
        if p['id'] in talk and p['state']=='Livre':p.update(state='Conversando',message=talk[p['id']])
    account=access.row(c,project,actor)
    return dict(version=version,demo=demonstration(),canEdit='Gerenciar modelo' in access.effective(c,account),people=people,fila=sum(j['state']=='fila' for j in work),proximo=next((j['code'] for j in work if j['state']=='fila'),None),
        plans=plans(c,project),clock=time.time(),work=[j for j in work if j['state'] in ('fila','executando','pausado','aguardando','falhas')],
        demands=[dict(code=k,state=v[-1]['state'],utc=v[-1]['utc'],reason=v[-1]['reason'] if v[-1]['state'] in ('Devolvida','Bloqueada') else '') for k,v in items.items()])


def demonstration():
    sectors = ('Engenharia','Qualidade','Produto','Operações')
    return [dict(id=f'{i*311+1:04x}',name=f'Exemplo {i+1}',area=sectors[i%4],
                 state='Esperando fila' if i%5==0 else 'Livre',jobs=[],history=[])
            for i in range(100)]


def counts(people):
    return dict(agents=len(people),queue=sum(p['state']=='Esperando fila' for p in people),
                blocked=sum(p['state'] in ('Falha','Bloqueado','Esperando humano') for p in people))


def plans(c,project):
    """Árvore e progresso dos planos da etapa 58; vazio se o módulo estiver desligado."""
    import orch58
    return orch58.summary(c,project)
