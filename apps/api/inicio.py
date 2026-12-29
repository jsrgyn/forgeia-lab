"""Números do começo do dia. Cada um sai de registro, diz de onde veio e respeita o alcance e as permissões da pessoa."""
from datetime import datetime,timedelta,timezone
import access,escopos,evo,fatos,fin112,monitor
from catalog import require

DIAS=7
def agora(c,project,person,args):
    require(not args,422,'Verifique os campos');o=monitor.olhar(c,project,person);out={}
    pool,where,nodes=monitor.quadro(o);S,B=fatos.abertas(c),fatos.breves(c);times={}
    for k,r in pool.items():
        fase,top=fatos.situacao(r['status'],S.get(k),B.get(k))
        if fase in fatos.ATIVAS:
            t=times.setdefault(where.get(k,''),dict(setor=where.get(k,''),nome=(nodes.get(where.get(k,'')) or {}).get('name') or 'Sem setor',agentes=0));t['agentes']+=1
    out['equipes']=dict(total=len(times),agentes=sum(t['agentes'] for t in times.values()),cadastrados=len(pool),itens=sorted(times.values(),key=lambda t:(-t['agentes'],t['nome']))[:5],origem='Situação de cada agente agora, pelo último fato gravado.')
    ate=datetime.now(timezone.utc);w,v=monitor.onde(None,ate-timedelta(days=DIAS),ate);n=c.execute(monitor.RESUMO.format(w),v).fetchall();mine=[r for r in n if r['agente'] in pool]
    out['falhas']=dict(total=sum(r['falhas'] for r in mine),tentativas=sum(r['tentativas'] for r in mine),agentes=sum(r['falhas']>0 for r in mine),dias=DIAS,origem=f'Tentativas dos agentes que terminaram em erro nos últimos {DIAS} dias.')
    # O gasto é da fábrica inteira, como o teto. Só aparece para quem vê custos e não tem o alcance limitado.
    if o.custo and not o.limited:out['gasto']=gasto(o)
    return out
def gasto(o):
    x=evo.Ctx(o.c,o.org,o.project,o.person,fin112.AREA,{},0,None);rows=[r for r in fin112.whole(x) if r['ts']>=fin112.month()]
    steps=access.aberta(o.c,lambda:escopos.chain(o.c,o.org,o.project,'fabrica'));top=escopos.effective(o.c,o.org,o.project,steps,('teto',))['teto']
    return dict(valor=round(sum(r['money'].get('BRL',0) for r in rows),2),teto=top['valor'],de=top['origem'] and (top['origem']['nome'] or top['origem']['nivel']),chamadas=sum(r['calls'] for r in rows),sem_preco=sum(r['unknown'] for r in rows),outras=sorted({k for r in rows for k in r['money']}-{'BRL'}),origem='Soma, em reais, das chamadas do mês registradas em Custos e orçamento.')
