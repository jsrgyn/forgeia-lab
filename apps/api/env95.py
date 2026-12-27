"""Etapa 95 · ambientes temporários. O portal guarda o pedido; `sh efemero95 sync`, no host, cria, confere e destrói.
A API não tem socket Docker nem conhece o código de acesso, só o hash."""
import re,time
import evo,ci93
from catalog import digest,require
import ambiente

AREA='Ambientes temporários'
MAX=4;OPEN=('Solicitado','Ativo','Encerrando')
LIMITS=dict(cpu=.25,memoria_mb=96,processos=32,disco_mb=16)
DATA=[dict(pedido='P-001',peso=2,distancia=10),dict(pedido='P-002',peso=5,distancia=250)]


def due(e):return e['state'] in OPEN and e['expires']<=time.time()
def request(x):
    x.check('Executar');minutes=x.num('minutes',1,240,60);r=x.get('execucao',x.text('run',20),ci93.AREA);require(not r.get('technology'),409,'O ambiente temporário atende a serviços em Python');require(r['stages'].get('compilar',{}).get('status')=='passou',409,'A revisão precisa ao menos compilar');live=[e for e in x.items('ambiente').values() if e['state'] in OPEN];require(len(live)<MAX,409,f'Limite de {MAX} ambientes: encerre um antes')
    i=evo.new();slug=re.sub('[^a-z0-9]+','-',r['branch'].lower()).strip('-')[:20] or 'rev';e=x.save('ambiente',dict(id=i,name=f'{slug}-{i[:6]}',run=r['id'],purpose=r['event'],branch=r['branch'],sha=r['sha'],files={k:v for k,v in r['files'].items() if not k.startswith('test')},data=DATA,limits=LIMITS,state='Solicitado',minutes=minutes,expires=time.time()+60*minutes,renewed=0,evidence={}),'solicitar ambiente');return dict(id=i,nome=e['name'],proximo='No terminal do laboratório: sh efemero95 sync')
def renew(x):
    x.check('Executar');e=x.get('ambiente',x.text('id',20));require(e['state']=='Ativo' and not due(e),409,'Só ambiente ativo e dentro do prazo');require(e['renewed']<2,409,'Limite de duas renovações');x.save('ambiente',dict(e,renewed=e['renewed']+1,expires=time.time()+60*x.num('minutes',1,240,60)),'renovar')
def end(x):
    x.check('Executar');e=x.get('ambiente',x.text('id',20));require(e['state'] in OPEN,409);x.save('ambiente',dict(e,state='Encerrando' if e['state']=='Ativo' else 'Cancelado'),'encerrar')
def expire(x):
    """Somente simulação: antecipa o prazo para ensaiar a expiração."""
    ambiente.only_trial();x.role('QA','Operações');e=x.get('ambiente',x.text('id',20));require(e['state'] in OPEN,409);x.save('ambiente',dict(e,expires=time.time()-1),'antecipar prazo no ensaio')


# ---------- Canal do operador (docker exec no host); não faz parte das operações da API ----------
def host(command,**a):
    """O operador reconcilia todas as fábricas com quem responde por Operações em cada uma."""
    out=[]
    for project,found in evo.access.people.everywhere().items():
        if 'Operações' not in found.jobs.values():continue
        who=evo.access.people.pick(found,'Operações')
        def run(x):
            if command=='desired':return [dict({k:e[k] for k in ('id','name','sha','files','data','limits','state','expires')},project=project,due=due(e)) for e in x.items('ambiente').values() if e['state'] in OPEN]
            e=x.items('ambiente').get(a['id'])
            if not e or project!=a['project']:return []
            require(a['state'] in ('Ativo','Falhou','Expirado','Encerrado'),422);x.save('ambiente',dict(e,state=a['state'],url=a.get('url',e.get('url','')),token_hash=a.get('token_hash',e.get('token_hash','')),evidence={**e['evidence'],**evo.scrub(a.get('evidence',{}))}),'operador: '+a['state'].lower());return [a['state']]
        out+=evo.within(project,who,AREA,run)
    return out


def view(x):
    F=evo.field;R=[r for r in sorted(x.items('execucao',ci93.AREA).values(),key=lambda r:r['created'],reverse=True) if not r.get('technology') and r['stages'].get('compilar',{}).get('status')=='passou'][:20];cards=[]
    for e in sorted(x.items('ambiente').values(),key=lambda e:e['created'],reverse=True)[:500]:
        left=round((e['expires']-time.time())/60);v=e['evidence'];act=[]
        if e['state'] in OPEN and x.can('Executar'):act=[evo.action('end','Encerrar',True,id=e['id'])]+([evo.action('expire','Antecipar expiração',True,id=e['id'])] if ambiente.trial() and x.job in ('QA','Operações') else [])
        cards.append(evo.card(e['name'],f"{e['purpose']} em {e['branch']} · revisão {e['sha'][:12]}",e['state'] in OPEN and (f'Expira em {left} min' if left>0 else 'Prazo vencido: aguarda o operador'),e.get('url') and 'Endereço '+e['url']+' · o código de acesso fica no terminal do operador',*[f'{k}: {str(val)[-300:]}' for k,val in v.items()],badge='Vencido' if due(e) else e['state'],key=e['id'],actions=act,forms=[evo.form('renew','Renovar',F('minutes','Minutos','number',value=60),extra=dict(id=e['id']))] if e['state']=='Ativo' and not due(e) else []))
    return dict(title=AREA,intro='Cada ambiente usa uma revisão fixa, dados sintéticos e rede própria. Rode sh efemero95 sync no terminal do laboratório para aplicar os pedidos.',sections=[evo.section('Solicitar',forms=[evo.form('request','Solicitar ambiente',F('run','Revisão','text',[dict(id=r['id'],name=f"{r['name']} · {r['event']} {r['branch']} · {r['sha'][:8]}") for r in R]),F('minutes','Prazo em minutos','number',value=60))]),evo.section(f'Ambientes · {len(cards)}',cards=cards)])


OPS={'request':request,'renew':renew,'end':end,'expire':expire}
