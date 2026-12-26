"""Etapa 99 · inventário, plano, autorização presa ao plano e assistente de hospedagem. Aplicar só pelo operador local e só no laboratório."""
import json,re,time
import evo
from catalog import digest,require

AREA='Infraestrutura';LAB='colima-forgeia-lab';IMAGE='laboratorio-python'
KINDS=['servidor','serviço','rede','volume','certificado','configuração','dependência']
# ferramenta → (instalada aqui, formatar, validar, renderizar, planejar, aplicar)
TOOLS={'Docker Compose':(True,'—','docker compose config -q','docker compose config','comparação do ForgeIA','sh iac99 apply ID'),'OpenTofu':(False,'tofu fmt -check','tofu validate','tofu show -json PLANO','tofu plan -out PLANO','tofu apply PLANO'),'Ansible':(False,'ansible-lint','ansible-playbook --syntax-check','—','ansible-playbook --check --diff','ansible-playbook'),'Kubernetes':(False,'—','kubectl apply --dry-run=server','kubectl kustomize','kubectl diff','kubectl apply'),'Helm':(False,'—','helm lint','helm template','helm diff (complemento)','helm upgrade'),'Pulumi':(False,'—','—','—','pulumi preview','pulumi up'),'Packer':(False,'packer fmt -check','packer validate','packer inspect','—','packer build')}
ALLOWED={'image','command','environment','mem_limit','cpus','depends_on','networks','volumes','ports','tmpfs','healthcheck','pids_limit'}
# Limites conferidos na documentação oficial em 24/12/2026.
FACTS={'Vercel':['Função até 300 s no plano gratuito e 800 s nos pagos; 1.800 s em beta','Corpo de pedido e resposta de 4,5 MB; resposta maior só por transmissão','Python aceito, pacote até 500 MB; memória de 2 a 4 GB','Trabalho sem limite de tempo é indicado para outro produto, não para função'],
 'Cloudflare':['Workers: 10 ms de CPU no gratuito; 30 s por padrão e até 5 min no pago','128 MB por isolado; código até 64 MiB','Contêineres exigem plano pago, de 256 MiB a 12 GiB; persistência do disco não confirmada','PostgreSQL externo por Hyperdrive']}
SOURCES='vercel.com/docs/functions/limitations · developers.cloudflare.com/workers/platform/limits · developers.cloudflare.com/containers'
PARTS={'Portal web':dict(kind='estático',vercel='compatível',cloudflare='compatível'),'API FastAPI':dict(kind='serviço',vercel='parcial: tempo e corpo limitados; imagem atual não é usada',cloudflare='só em contêiner pago; Workers não roda a imagem'),'Worker de filas':dict(kind='processo contínuo',vercel='incompatível: não mantém processo contínuo',cloudflare='incompatível em Workers; contêiner exige avaliação'),'PostgreSQL':dict(kind='dados',vercel='externo',cloudflare='externo, por Hyperdrive'),'Ferramentas isoladas':dict(kind='socket local',vercel='incompatível: depende de volume e socket local',cloudflare='incompatível: depende de volume e socket local')}


def resource(x):
    x.check('Editar');old=x.args.get('id');d=x.get('recurso',old) if old else {};x.save('recurso',dict(d,type=x.pick('type',KINDS),name=x.text('name',80,2),stage=x.text('stage',40,2),cpu=x.num('cpu',0,1024,0,float),memory_mb=x.num('memory',0,10**7,0),disk_gb=x.num('disk',0,10**6,0),deps=x.many('deps'),owner=x.text('owner',60,2),origin='declarado',version=d.get('version',0)+1),'registrar recurso')


# ---------- Plano ----------
def normal(doc):
    """Política antes de comparar: sem privilégio, sem montagem do host, porta só em loopback e imagem local fixa."""
    import tech67
    tech67.compose_policy(doc);require(set(doc)<={'services','networks','volumes'},422,'Campos do Compose fora do suportado: '+', '.join(sorted(set(doc)-{'services','networks','volumes'})));out={}
    require(1<=len(doc['services'])<=6,422,'De 1 a 6 serviços')
    for n,s in doc['services'].items():
        require(re.fullmatch('[a-z][a-z0-9-]{1,30}',n),422,'Nome de serviço inválido');extra=set(s)-ALLOWED;require(not extra,422,f"{n}: não suportado: {', '.join(sorted(extra))}");require(s['image']==IMAGE,403,f'{n}: use a imagem {IMAGE}, já verificada');m=re.fullmatch(r'(\d+)m',str(s.get('mem_limit','128m')));require(m and 16<=int(m[1])<=256,422,f'{n}: mem_limit de 16m a 256m');cpu=float(s.get('cpus',.25));require(0<cpu<=.5,422,f'{n}: cpus até 0.5');require(isinstance(s.get('command',[]),list) and all(isinstance(c,str) for c in s.get('command',[])),422,f'{n}: command em lista')
        out[n]=dict(s,mem_limit=m[1]+'m',cpus=cpu)
    return dict(services=out,volumes={k:v or {} for k,v in (doc.get('volumes') or {}).items()},networks={k:v or {} for k,v in (doc.get('networks') or {}).items()})
def diff(old,new):
    out=[]
    for g in ('services','volumes','networks'):
        a,b=(old or {}).get(g,{}),new.get(g,{})
        for k in sorted(set(a)|set(b)):
            if k not in a:out.append(dict(acao='criar',recurso=f'{g}/{k}',campos=sorted(b[k])))
            elif k not in b:out.append(dict(acao='remover',recurso=f'{g}/{k}',campos=[]))
            elif a[k]!=b[k]:out.append(dict(acao='alterar',recurso=f'{g}/{k}',campos=sorted(f for f in set(a[k])|set(b[k]) if a[k].get(f)!=b[k].get(f))))
    return out
def plan(x):
    import tech67
    x.check('Editar');stack=x.text('stack',30,3);require(re.fullmatch('[a-z][a-z0-9-]+',stack),422,'Nome da pilha em minúsculas');src=x.text('source',12000,10);r=tech67.sidecar('Compose',src);require(isinstance(r.get('data'),dict),422,'YAML inválido');want=normal(r['data']);evo.safe(want);st=x.items('pilha').get(stack) or dict(serial=0,desired=None);require(not st.get('lock'),409,'A pilha está bloqueada por outra aplicação');ch=diff(st['desired'],want);dest=x.args.get('destination') or LAB
    risk=[f"Remove {c['recurso']}: "+('os dados do volume serão perdidos' if c['recurso'].startswith('volumes') else 'indisponibilidade') for c in ch if c['acao']=='remover'];d=x.save('plano',dict(stack=stack,destination=dest,base=st['serial'],desired=want,previous=st['desired'],changes=ch,risks=risk,cost='sem custo no laboratório' if dest==LAB else 'desconhecido',source=src,state='Planejado',authorization=None),'planejar');h=plan_hash(d);x.save('plano',dict(d,hash=h),'fixar plano')
    return dict(id=d['id'],plano=h,mudancas=ch or 'nenhuma',riscos=risk or ['nenhum'],custo=d['cost'],reversao='Aplicar o estado anterior' if st['desired'] else 'sh iac99 destroy '+stack)
def plan_hash(p):return digest({k:p[k] for k in ('stack','destination','base','desired')})
def authorize(x):
    x.check('Aprovar entrega');p=x.get('plano',x.text('id',20));x.independent(p);require(p['state']=='Planejado',409);require(p['destination']==LAB,403,f"Destino {p['destination']} não é o laboratório: aplicação bloqueada neste ciclo");require(x.text('plan',64)==p['hash']==plan_hash(p),409,'O plano mudou');x.save('plano',dict(p,state='Autorizado',authorization=dict(by=x.actor,hash=p['hash'],destination=LAB,until=time.time()+86400)),'autorizar plano')
def change(x):
    x.check('Editar');p=x.get('plano',x.text('id',20));require(p['state'] in ('Planejado','Autorizado'),409);x.save('plano',dict(p,state='Substituído',authorization=None),'substituir plano');x.args=dict(stack=p['stack'],source=x.args.get('source'),destination=p['destination']);return dict(plan(x),autorizacao='anulada')
def external(x):
    """Lê o JSON de `tofu show -json`. Só apresenta; não há aplicação externa."""
    x.check('Editar')
    try:d=json.loads(x.args.get('content') or '');ch=[dict(acao='/'.join({'create':'criar','update':'alterar','delete':'remover','no-op':'manter','read':'ler'}.get(a,a) for a in r['change']['actions']),recurso=r['address'],campos=sorted(k for k,v in (r['change'].get('after') or {}).items() if (r['change'].get('before') or {}).get(k)!=v)[:20]) for r in d['resource_changes']]
    except (ValueError,KeyError,TypeError,AttributeError):require(False,422,'Plano JSON do OpenTofu inválido')
    return dict(ferramenta='OpenTofu',mudancas=ch,remove=sum('remover' in c['acao'] for c in ch),custo='desconhecido',aplicacao='bloqueada: destino externo')
def manifest(x):
    """Conferência estática de um manifesto Kubernetes, sem cluster."""
    import tech67
    r=tech67.sidecar('YAML',x.text('source',12000,10));d=r.get('data');require(isinstance(d,dict) and d.get('kind') and d.get('apiVersion'),422,'Manifesto sem kind ou apiVersion');spec=((d.get('spec') or {}).get('template') or {}).get('spec') or d.get('spec') or {};bad=[]
    for c in spec.get('containers') or []:
        s=c.get('securityContext') or {};n=c.get('name','?');bad+=[f'{n}: {m}' for ok,m in ((s.get('runAsNonRoot') is True,'defina runAsNonRoot'),(s.get('allowPrivilegeEscalation') is False,'negue elevação de privilégio'),((c.get('resources') or {}).get('limits'),'defina limites'),('@sha256:' in c.get('image',''),'fixe a imagem por digest'),('readinessProbe' in c,'defina verificação de prontidão')) if not ok]
    bad+=['hostNetwork não é aceito'] if spec.get('hostNetwork') else [];return dict(tipo=d['kind'],situacao='conferência estática; não houve validação em cluster',pendencias=bad or ['nenhuma'])


# ---------- Assistente ----------
def advise(x):
    users=x.num('users',1,10**7,20);ha=x.args.get('high_availability') is True;team=x.args.get('cluster_team') is True;klass=x.pick('class',['Pública','Interna','Pessoal','Sensível'],'Interna');long=x.args.get('long_jobs',True) is True;why=[];scale=users>500 or ha
    pick='Kubernetes' if scale and team else 'Docker Compose'
    if pick=='Kubernetes':why+=['Alta disponibilidade ou volume justificam mais de um nó','Há equipe para operar o cluster']
    else:
        why+=['Um servidor atende o volume informado' if not scale else 'O volume pede mais nós, mas não há equipe de cluster: comece com Compose e plano de migração'];why.append('Banco, filas e ferramentas isoladas dependem de volume e socket local')
    if long:why.append('Tarefas longas e filas excluem funções com tempo limitado')
    if klass in ('Pessoal','Sensível'):why.append('Dado pessoal em provedor externo exige fornecedor aprovado na área Segurança e privacidade')
    return dict(recomendacao=pick,motivos=why,previa=dict(laboratorio_pequeno=dict(servicos=['web','api','worker','PostgreSQL','ferramentas isoladas'],minimo='2 CPU, 4 GB, medido neste laboratório',custo='sem custo de provedor'),escalavel=dict(servicos=['web com 2 réplicas','api com 2 ou mais réplicas','worker separado','PostgreSQL gerenciado ou com réplica'],restricao='A trava por organização limita gravações simultâneas; meça antes de ampliar',custo='desconhecido: depende do provedor')),
        alternativa='Portal web estático em Vercel ou Cloudflare, com API e dados no servidor próprio' if klass in ('Pública','Interna') else 'Manter tudo no servidor próprio')


# ---------- Canal do operador ----------
def host(command,factory=None,**a):
    """Com mais de uma fábrica, quem opera informa qual; sem indicação vale a que já tem pilhas registradas."""
    def run(x):
        if command=='inventory':
            for r in a['items']:old=x.items('recurso').get(r['id'],{});x.save('recurso',dict(old,**r,stage='laboratório',owner='Operações',origin='observado',seen=evo.now(),version=old.get('version',0)+1),'observar recurso')
            return len(a['items'])
        if command=='state':return x.items('pilha').get(a['stack'])
        if command=='begin':
            p=x.get('plano',a['id']);z=p['authorization'];st=x.items('pilha').get(p['stack']) or dict(id=p['stack'],serial=0,desired=None);require(a['destination']==p['destination']==LAB,403,'Destino diferente do autorizado');require(p['state']=='Autorizado' and z and z['hash']==plan_hash(p) and z['until']>time.time(),409,'Plano sem autorização vigente');require(p['base']==st['serial'],409,'O estado mudou depois do plano: planeje de novo');require(not st.get('lock'),409,'Estado bloqueado');x.save('pilha',dict(st,lock=p['id']),'bloquear estado');return p
        if command=='end':
            p=x.get('plano',a['id']);st=x.get('pilha',p['stack']);require(st.get('lock')==p['id'],409);ok=a['ok'];x.save('pilha',dict(st,lock=None,**(dict(desired=p['desired'],serial=st['serial']+1) if ok else {})),'liberar estado');x.save('plano',dict(p,state='Aplicado' if ok else 'Falhou',result=evo.mask(a.get('log',''))[-1500:]),'concluir aplicação');return ok
        if command=='destroyed':st=x.get('pilha',a['stack']);x.save('pilha',dict(st,desired=None,lock=None,serial=st['serial']+1),'destruir pilha');return True
        if command=='drift':st=x.get('pilha',a['stack']);x.save('pilha',dict(st,drift=a['drift'],checked=evo.now()),'conferir desvio');return a['drift']
        require(False,422)
    found=evo.access.people.everywhere()
    if factory:require(factory in found,404,'Fábrica inexistente');options=[found[factory]]
    else:
        options=[f for f in found.values() if 'Operações' in f.jobs.values()]
        if len(options)>1:options=[f for f in options if evo.within(f.project,evo.access.people.pick(f,'Operações'),AREA,lambda x:bool(x.items('recurso') or x.items('plano') or x.items('pilha')))]
    require(len(options)==1,409,'Informe a fábrica em FORGEIA_FABRICA: '+', '.join(f.project for f in found.values()))
    return evo.within(options[0].project,evo.access.people.pick(options[0],'Operações'),AREA,run)


def view(x):
    F=evo.field;P=sorted(x.items('plano').values(),key=lambda p:p['created'],reverse=True)[:500];S=list(x.items('pilha').values());sample=f'services:\n  painel:\n    image: {IMAGE}\n    command: ["python", "-c", "import time; time.sleep(3600)"]\n    mem_limit: 64m\n    cpus: 0.1\n'
    return dict(title=AREA,intro='Planejar não altera nada. Aplicar exige autorização do plano exato e o operador local.',sections=[
        evo.section('Planos',forms=[evo.form('plan','Planejar Compose',F('stack','Pilha',value='ensaio'),F('source','Compose','textarea',value=sample,rows=10),F('destination','Destino',value=LAB)),evo.form('external','Ler plano do OpenTofu',F('content','Saída de tofu show -json','textfile')),evo.form('manifest','Conferir manifesto Kubernetes',F('source','Manifesto','textarea'))],cards=[evo.card(p['stack']+' → '+p['destination'],f"Plano {p['hash'][:16]} · estado {p['base']} · custo: {p['cost']}",*p['risks'],p['state']=='Autorizado' and f"No terminal: sh iac99 apply {p['id']}",badge=p['state'],key=p['id'],table=evo.table(['Ação','Recurso','Campos'],[[c['acao'],c['recurso'],', '.join(c['campos'])] for c in p['changes']]),actions=[evo.action('authorize','Autorizar este plano',True,id=p['id'],plan=p['hash'])] if p['state']=='Planejado' and x.job=='Operações' and p['author']!=x.actor else [],forms=[evo.form('change','Alterar plano',F('source','Compose','textarea',value=p['source'],rows=10),extra=dict(id=p['id']))] if p['state'] in ('Planejado','Autorizado') else []) for p in P if p.get('hash')]),
        evo.section('Estado das pilhas',table=evo.table(['Pilha','Versão do estado','Serviços','Bloqueio','Desvio'],[[s['id'],s['serial'],', '.join((s['desired'] or {}).get('services',{})) or 'nenhum',s.get('lock') or 'livre','; '.join(s.get('drift') or []) or 'nenhum conferido'] for s in S])),
        evo.section('Inventário','Observados vêm de sh iac99 inventory.',open=False,forms=[evo.form('resource','Registrar recurso',F('type','Tipo','text',KINDS),F('name','Nome'),F('stage','Ambiente'),F('cpu','CPU','number',value=0),F('memory','Memória (MB)','number',value=0),F('disk','Disco (GB)','number',value=0),F('deps','Dependências',optional=True),F('owner','Responsável'))],table=evo.table(['Tipo','Nome','Ambiente','CPU','Memória (MB)','Origem','Versão','Dependências'],[[r['type'],r['name'],r['stage'],r['cpu'],r['memory_mb'],r['origin'],r['version'],', '.join(r['deps'])] for r in x.items('recurso').values()])),
        evo.section('Escolha de hospedagem','Limites conferidos em 24/12/2026: '+SOURCES,open=False,forms=[evo.form('advise','Recomendar',F('users','Pessoas simultâneas','number',value=20),F('high_availability','Exige alta disponibilidade','checkbox'),F('cluster_team','Há equipe para operar cluster','checkbox'),F('long_jobs','Há filas ou tarefas longas','checkbox',value=True),F('class','Classe dos dados','text',['Pública','Interna','Pessoal','Sensível'],'Interna'))],table=evo.table(['Componente','Natureza','Docker Compose','Kubernetes','Vercel','Cloudflare'],[[k,v['kind'],'compatível, em uso','compatível com manifesto próprio',v['vercel'],v['cloudflare']] for k,v in PARTS.items()]),cards=[evo.card(k,*v) for k,v in FACTS.items()]),
        evo.section('Ferramentas','Formatar, validar, renderizar e planejar não aplicam mudanças.',open=False,table=evo.table(['Ferramenta','Neste ambiente','Formatar','Validar','Renderizar','Planejar','Aplicar'],[[k,'instalada' if v[0] else 'não instalada',*v[1:]] for k,v in TOOLS.items()]))])


OPS={k:globals()[k] for k in ('resource','plan','authorize','change','external','manifest','advise')}
READS=('external','manifest','advise')
