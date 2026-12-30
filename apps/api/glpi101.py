"""Etapa 101 · conexão GLPI, sincronização sem eco, incidentes recorrentes, problemas, post-mortem, erro conhecido e artigo revisado.
Toda escrita externa passa por uma caixa de saída depois do commit. Conteúdo recebido é dado: não aciona ferramenta."""
import hashlib,hmac,html,json,re,socket,time,urllib.error,urllib.request
from collections import Counter
from pathlib import Path
import evo,support89,art98
from catalog import digest,require
import ambiente

AREA='Incidentes e problemas';SUP=support89.AREA;ENVS=['simulation','staging','production']
TOOLS=['consultar','acompanhar','abrir','atualizar','atribuir','anexar','comentar','resolver','reabrir','vincular'];READ_TOOLS=TOOLS[:2]
MAPS=dict(entidade='Entity',usuário='User',categoria='ITILCategory',fila='Group')
STATUS={1:'Aberto',2:'Em atendimento',3:'Em atendimento',4:'Pendente',5:'Resolvido',6:'Fechado'};LEVEL={'Baixa':2,'Média':3,'Alta':4}
MARK=re.compile(r'\[forgeia:([0-9a-f]{12})\]');CAUSES=['Código','Configuração','Dados','Infraestrutura','Processo','Terceiro'];TRIES=4
def plain(v,limit=1500):return evo.mask(re.sub(r'\s+',' ',re.sub('<[^>]{0,500}>',' ',html.unescape(str(v or ''))))).strip()[:limit]


# ---------- Cliente do contrato legado (GLPI 10; disponível também no 11) ----------
class Fault(Exception):
    def __init__(s,text,retry=False):super().__init__(text);s.retry=retry
class Client:
    def __init__(s,base,app,user,timeout=3):s.base,s.app,s.user,s.timeout,s.token=base,app,user,timeout,None
    def raw(s,method,path,data=None,headers=None):
        h={'Content-Type':'application/json','App-Token':s.app,**({'Session-Token':s.token} if s.token else {}),**(headers or {})}
        try:
            with urllib.request.build_opener(NoRedirect).open(urllib.request.Request(s.base+path,data=data,method=method,headers=h),timeout=s.timeout) as r:
                body=r.read(5_000_001);require(len(body)<=5_000_000,502);return json.loads(body or b'null'),r.headers
        except urllib.error.HTTPError as e:
            try:name=str(json.loads(e.read(2000))[0])
            except Exception:name='sem detalhe'
            raise Fault(f'GLPI respondeu {e.code}: {name[:60]}',e.code in (408,429,502,503,504)) from None
        except (OSError,ValueError) as e:raise Fault('GLPI sem resposta: '+type(e).__name__,True) from None
    def __enter__(s):s.token=s.raw('GET','/initSession',headers={'Authorization':'user_token '+s.user})[0]['session_token'];return s
    def __exit__(s,*a):
        try:s.raw('GET','/killSession')
        except Fault:pass
    def get(s,path):return s.raw('GET',path)[0]
    def all(s,path,most=500,stop=None):
        """Percorre as páginas por range. `stop` encerra a leitura incremental."""
        out=[];sep='&' if '?' in path else '?'
        while len(out)<most:
            rows,h=s.raw('GET',f'{path}{sep}range={len(out)}-{len(out)+49}');out+=rows;total=int((h.get('Content-Range') or '/0').split('/')[1])
            if not rows or len(out)>=total or stop and stop(rows[-1]):break
        return out
    def write(s,method,path,item):return s.raw(method,path,json.dumps(dict(input=item)).encode())[0]
    def upload(s,name,content,item):
        b='forgeia'+evo.new();m=json.dumps(dict(input=dict(item,name=name,_filename=[name])));data=(f'--{b}\r\nContent-Disposition: form-data; name="uploadManifest"\r\nContent-Type: application/json\r\n\r\n{m}\r\n--{b}\r\nContent-Disposition: form-data; name="filename[0]"; filename="{name}"\r\nContent-Type: text/plain\r\n\r\n'.encode()+content.encode()+f'\r\n--{b}--\r\n'.encode())
        return s.raw('POST','/Document',data,{'Content-Type':'multipart/form-data; boundary='+b})[0]
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(*a):return None
def client(k):
    if k['base']=='contrato local':
        import glpisim101 as g
        ambiente.only_trial();return Client(g.url(),g.APP,g.USER)
    try:app,user=Path('/run/secrets/glpi_'+k['project']).read_text().split()
    except OSError:raise Fault('Credencial do GLPI ausente no cofre') from None
    return Client(k['base'],app,user,10)


# ---------- Conexão ----------
def connection(x):
    x.check('Editar');x.role('Operações','Engenharia');base=x.text('base',200,5);where=x.pick('where',ENVS,evo.ENV)
    require(base=='contrato local' and where=='simulation' or re.fullmatch(r'https://[a-z0-9.-]+(?:/[\w.-]+)*/apirest\.php',base),422,'Use "contrato local" na simulação ou um endereço https terminado em /apirest.php')
    require(not any(k['where']==where and k['base']==base and k['name']==x.args.get('name') for k in x.items('conexao').values()),409,'Conexão já cadastrada')
    return dict(id=x.save('conexao',dict(name=x.text('name',60,3),base=base,where=where,tools=x.many('tools',TOOLS) or READ_TOOLS,ref='cofre:glpi-'+x.project.lower(),maps={k:{} for k in MAPS},state='Não testada',cursor='',active=False),'criar conexão')['id'])
def out_ok(x,k,payload):
    """Destino externo depende de fornecedor aprovado na 97. O contrato local não sai da máquina."""
    if k['base']=='contrato local':return payload
    import sec97
    r=sec97.egress(x.of(sec97.AREA),k['base'].split('/')[2],'integração','Pessoal',payload);require(r['ok'],403,'Saída bloqueada: '+r['motivo']);return json.loads(r['conteudo'])
def later(x,k,fn):
    """Rede só depois do commit, fora da trava. O dicionário devolvido é completado antes da resposta."""
    out={}
    def run():
        try:out.update(fn() or {})
        except Fault as e:
            out.update(situacao='Falhou',motivo=str(e));evo.within(x.project,x.actor,AREA,lambda y:y.save('conexao',dict(y.get('conexao',k['id']),state='Indisponível',reason=str(e)),'falha na conexão'))
    x.after.append(run);return dict(resultado=out)
def test(x):
    x.check('Usar conexão');k=x.get('conexao',x.text('id',20));out_ok(x,k,{})
    def run():
        with client(k) as g:
            v=g.get('/getGlpiConfig')['cfg_glpi']['version'];p=g.get('/getActiveProfile')['active_profile'];found={n:[dict(id=r['id'],name=plain(r['name'],80)) for r in (g.get('/getMyEntities')['myentities'] if t=='Entity' else g.all('/'+t+'/'))][:200] for n,t in MAPS.items()}
        rights=dict(ler=True,atualizar=bool(int(p.get('ticket',0))&2),abrir=bool(int(p.get('ticket',0))&4))
        evo.within(x.project,x.actor,AREA,lambda y:y.save('conexao',dict(y.get('conexao',k['id']),state='Testada',version=v,profile=plain(p.get('name'),60),rights=rights,found=found,reason='',tested=evo.now()),'testar sem escrita'));return dict(versao=v,perfil=p.get('name'),direitos=rights,encontrados={n:len(r) for n,r in found.items()},escrita='nenhuma')
    return later(x,k,run)
def mapping(x):
    x.check('Editar');x.role('Operações','Engenharia');k=x.get('conexao',x.text('id',20));t=x.pick('type',list(MAPS));e=x.text('external',12);require(any(str(r['id'])==e for r in k.get('found',{}).get(t,[])),409,'Teste a conexão e escolha um item encontrado')
    inside=x.pick('internal',dict(entidade=[x.project],usuário=list(evo.access.jobs(x.project)),categoria=list(support89.CATEGORY),fila=support89.LEVELS)[t]);x.save('conexao',dict(k,maps=dict(k['maps'],**{t:dict(k['maps'][t],**{e:inside})})),'mapear '+t)
def switch(x):x.role('Operações');k=x.get('conexao',x.text('id',20));on=x.args.get('on',True) is True;require(not on or k['state']=='Testada' and k['maps']['entidade'],409,'Teste a conexão e mapeie a entidade antes de ativar');x.save('conexao',dict(k,active=on),'ativar conexão' if on else 'desativar conexão')
def live(x,ident,tool):
    k=x.get('conexao',ident);require(k['active'],409,'Conexão desativada');require(tool in k['tools'],403,'Ferramenta não concedida a esta conexão: '+tool);return k
back=lambda k,t,v:next((int(e) for e,i in k['maps'][t].items() if i==v),None)


# ---------- Caixa de saída ----------
def link_of(x,ticket,conn):return next((v for v in x.items('vinculo').values() if v['ticket']==ticket and v['conn']==conn),None)
def enqueue(x,k,tool,ticket,payload,private=False):
    e=x.save('envio',dict(conn=k['id'],tool=tool,ticket=ticket,payload=out_ok(x,k,payload),private=private,state='Pendente',tries=0),'enfileirar '+tool);return dict(e,_run=later(x,k,lambda:flush(x.project,x.actor,k['id'],e['id'])))
def flush(project,actor,conn,only=None):
    done=[]
    def claim(x):
        import gov116,sec97
        k=x.get('conexao',conn);host=gov116.glpi_name(k);out=[]
        # O envio pendente é reavaliado agora: aprovação antiga não vale para fornecedor suspenso ou revogado.
        why=gov116.blocked(x.c,x.project,vendor=host,tool=AREA) or sec97.standing(x.of(sec97.AREA),host,'integração','Pessoal',k['base']!='contrato local')
        if why:
            for e in x.items('envio').values():
                if e['conn']==conn and e['id']==(only or e['id']) and e['state']=='Pendente' and e.get('reason')!=why:x.save('envio',dict(e,reason=why),'reter envio')
            return k,None
        for e in x.items('envio').values():
            if e['conn']==conn and e['id']==(only or e['id']) and (e['state']=='Pendente' or e['state']=='Enviando' and e['claimed']<time.time()-120) and not gov116.blocked(x.c,x.project,e['author'],tool=AREA):out.append((x.save('envio',dict(e,state='Enviando',claimed=time.time(),tries=e['tries']+1),'reservar envio'),link_of(x,e['ticket'],conn)))
        return k,out
    k,todo=evo.within(project,actor,AREA,claim)
    if todo is None:return dict(situacao='Retido: destino suspenso ou sem aprovação')
    if not todo:return dict(situacao='Nada pendente')
    for e,l in todo:
        try:
            with client(k) as g:ref=send(g,k,e,l);res=dict(state='Enviado',ref=ref,reason='')
        except Fault as f:res=dict(state='Pendente' if f.retry and e['tries']<TRIES else 'Falhou',reason=str(f))
        def save(x):
            x.save('envio',dict(x.get('envio',e['id']),**res),'concluir envio')
            if res['state']=='Enviado':
                cur=link_of(x,e['ticket'],conn)
                if not cur:cur=dict(conn=conn,ticket=e['ticket'],external=ref['id'],seen=[],mod='')
                x.save('vinculo',dict(cur,seen=(cur['seen']+[f"{ref['type']}:{ref['id']}"])[-400:]),'vincular')
        evo.within(project,actor,AREA,save);done.append(dict(ferramenta=e['tool'],situacao=res['state'],motivo=res['reason']))
    return dict(envios=done)
def send(g,k,e,l):
    """Escreve no GLPI. Em nova tentativa procura antes a marca, para não repetir o que já foi gravado."""
    p,t=e['payload'],e['tool'];tag=f"[forgeia:{e['id']}]"
    if t=='abrir':
        if l:return dict(type='Ticket',id=l['external'])
        if e['tries']>1:
            old=next((r for r in g.all('/Ticket/?order=DESC',100) if tag in str(r.get('content'))),None)
            if old:return dict(type='Ticket',id=old['id'])
        return dict(type='Ticket',id=g.write('POST','/Ticket',dict(name=p['title'],content=p['text']+' '+tag,type=1,entities_id=p['entity'],**{a:b for a,b in (('impact',p['impact']),('urgency',p['urgency']),('itilcategories_id',p['category']),('_users_id_requester',p['requester'])) if b}))['id'])
    if not l:raise Fault('Chamado ainda não está vinculado ao GLPI')
    n=l['external'];kind=dict(comentar='ITILFollowup',reabrir='ITILFollowup',resolver='ITILSolution',vincular='KnowbaseItem').get(t)
    if kind and e['tries']>1:
        where='/KnowbaseItem/?order=DESC' if t=='vincular' else f'/Ticket/{n}/{kind}'
        old=next((r for r in g.all(where,200) if tag in str(r.get('content') or r.get('answer'))),None)
        if old:return dict(type=kind,id=old['id'])
    if t in ('comentar','reabrir'):
        r=g.write('POST','/ITILFollowup',dict(itemtype='Ticket',items_id=n,content=p['text']+' '+tag,is_private=int(e['private'])))
        if t=='reabrir':g.write('PUT',f'/Ticket/{n}',dict(status=2))
        return dict(type=kind,id=r['id'])
    if t=='resolver':return dict(type=kind,id=g.write('POST','/ITILSolution',dict(itemtype='Ticket',items_id=n,content=p['text']+' '+tag))['id'])
    if t=='atualizar':g.write('PUT',f'/Ticket/{n}',p);return dict(type='Atualização',id=e['id'])
    if t=='atribuir':
        g.write('POST','/Group_Ticket',dict(tickets_id=n,groups_id=p['group'],type=2))
        if p.get('user'):g.write('POST','/Ticket_User',dict(tickets_id=n,users_id=p['user'],type=2))
        return dict(type='Atribuição',id=e['id'])
    if t=='anexar':
        if e['tries']>1:
            old=next((r for r in g.all('/Document/?order=DESC',100) if tag in str(r.get('comment'))),None)
            if old:return dict(type='Document',id=old['id'])
        return dict(type='Document',id=g.upload(p['name'],p['content'],dict(itemtype='Ticket',items_id=n,comment=tag))['id'])
    if t=='vincular':r=g.write('POST','/KnowbaseItem',dict(name=p['title'],answer=p['text']+' '+tag,is_faq=0));g.write('POST','/KnowbaseItem_Item',dict(knowbaseitems_id=r['id'],itemtype='Ticket',items_id=n));return dict(type=kind,id=r['id'])
    raise Fault('Ferramenta sem escrita')
def deliver(x):x.role('Operações','Engenharia');k=live(x,x.text('id',20),'consultar');return later(x,k,lambda:flush(x.project,x.actor,k['id']))


# ---------- Ferramentas separadas ----------
def chosen(x,tool):support89.attends(x);x.check('Usar conexão');k=live(x,x.text('conn',20),tool);t=x.get('chamado',x.text('ticket',20),SUP);return k,t
def reply(e):return dict(e['_run'],envio=e['id'])
def t_open(x):
    k,t=chosen(x,'abrir');require(not link_of(x,t['id'],k['id']) and not any(e['ticket']==t['id'] and e['tool']=='abrir' and e['conn']==k['id'] and e['state']!='Falhou' for e in x.items('envio').values()),409,'Chamado já enviado a este GLPI');ent=back(k,'entidade',x.project);require(ent is not None,409,'Mapeie a entidade')
    return reply(enqueue(x,k,'abrir',t['id'],dict(title=t['title'],text=t['text'],entity=ent,impact=LEVEL[t['impact']],urgency=LEVEL[t['urgency']],category=back(k,'categoria',t['category']),requester=back(k,'usuário',t['requester']))))
def t_comment(x):
    """Grava no ForgeIA e no GLPI com a mesma visibilidade."""
    k,t=chosen(x,'comentar');v=x.pick('visibility',['Interna','Pública']);txt=x.text('text',1500,3);support89.note(x.of(SUP,dict(id=t['id'],visibility=v,text=txt)));return reply(enqueue(x,k,'comentar',t['id'],dict(text=txt),v=='Interna'))
def t_update(x):
    k,t=chosen(x,'atualizar');i,u=x.pick('impact',support89.SCALE),x.pick('urgency',support89.SCALE);x.save('chamado',dict(support89.event(x,t,'Atualização',f'Impacto {i}, urgência {u}'),impact=i,urgency=u,priority=support89.priority(i,u)),'atualizar',SUP);return reply(enqueue(x,k,'atualizar',t['id'],dict(impact=LEVEL[i],urgency=LEVEL[u])))
def t_assign(x):k,t=chosen(x,'atribuir');g=back(k,'fila',t['level']);require(g,409,f"Mapeie a fila {t['level']}");return reply(enqueue(x,k,'atribuir',t['id'],dict(group=g,user=back(k,'usuário',t['owner']))))
def t_attach(x):
    k,t=chosen(x,'anexar');n=x.text('name',80,3);require(re.fullmatch(r'[\w.-]+\.(txt|csv|log|md)',n),422,'Anexe texto: txt, csv, log ou md');c=x.text('content',200000,1);require(x.args.get('public_ok') is True,409,'Confirme que o solicitante pode ver o anexo');evo.safe(c);support89.note(x.of(SUP,dict(id=t['id'],visibility='Pública',text='Anexo: '+n)));return reply(enqueue(x,k,'anexar',t['id'],dict(name=n,content=c)))
def t_solve(x):k,t=chosen(x,'resolver');txt=x.text('text',1500,10);support89.resolve(x.of(SUP,dict(id=t['id'],text=txt)));return reply(enqueue(x,k,'resolver',t['id'],dict(text=txt)))
def t_reopen(x):k,t=chosen(x,'reabrir');r=x.text('reason',600,5);support89.reopen(x.of(SUP,dict(id=t['id'],reason=r)));return reply(enqueue(x,k,'reabrir',t['id'],dict(text='Reaberto: '+r)))
def t_get(x):
    k,t=chosen(x,'consultar');l=link_of(x,t['id'],k['id']);require(l,409,'Chamado sem vínculo')
    def run():
        with client(k) as g:r=g.get(f"/Ticket/{l['external']}");return dict(numero=r['id'],assunto=plain(r['name'],120),situacao=STATUS.get(r['status'],'desconhecida'),alterado=r['date_mod'])
    return later(x,k,run)


# ---------- Entrada incremental ----------
def pull(project,actor,conn,only=None):
    k=evo.within(project,actor,AREA,lambda x:x.get('conexao',conn))
    with client(k) as g:
        rows=[g.get(f'/Ticket/{only}')] if only else [r for r in g.all('/Ticket/?sort=19&order=DESC',stop=lambda r:str(r['date_mod'])<k['cursor']) if str(r['date_mod'])>=k['cursor']]
        rows=[(r,g.all(f"/Ticket/{r['id']}/ITILFollowup"),g.all(f"/Ticket/{r['id']}/ITILSolution")) for r in sorted(rows,key=lambda r:str(r['date_mod']))]
    def save(x):
        n=Counter(apply(x,k,*r) for r in rows)
        if rows and not only:x.save('conexao',dict(x.get('conexao',conn),cursor=max(str(r['date_mod']) for r,_,_ in rows),state='Testada',reason=''),'avançar leitura')
        return dict(novos=n['novo'],atualizados=n['atualizado'],sem_mudanca=n['igual'],fora_do_mapa=n['ignorado'])
    return evo.within(project,actor,AREA,save)
def apply(x,k,r,notes,sols):
    """Aplica um chamado do GLPI. Itens já vistos ou com marca de envio próprio não voltam como novidade."""
    if str(r.get('entities_id')) not in k['maps']['entidade']:return 'ignorado'
    l=next((v for v in x.items('vinculo').values() if v['conn']==k['id'] and v['external']==r['id']),None);sx=x.of(SUP);new=False;own=x.items('envio')
    if not l:
        m=MARK.search(str(r.get('content')));e=own.get(m[1]) if m else None
        if e:l=dict(conn=k['id'],ticket=e['ticket'],external=r['id'],seen=[],mod='')
        else:
            scale=lambda v:'Alta' if v>=4 else 'Média' if v==3 else 'Baixa';t=support89.create(sx,plain(r['name'],120) or 'Sem assunto',plain(r.get('content'),2000) or 'Sem descrição',scale(r.get('impact',3)),scale(r.get('urgency',3)),'GLPI '+k['name']);who=k['maps']['usuário'].get(str(r.get('_users_id_requester') or r.get('users_id_recipient')));t=x.save('chamado',dict(t,requester=who or 'Solicitante do GLPI',category=k['maps']['categoria'].get(str(r.get('itilcategories_id')),t['category'])),'receber do GLPI',SUP);l=dict(conn=k['id'],ticket=t['id'],external=r['id'],seen=[],mod='');new=True
    t=x.get('chamado',l['ticket'],SUP);seen=set(l['seen']);change=False
    for kind,items in (('ITILFollowup',notes),('ITILSolution',sols)):
        for i in sorted(items,key=lambda i:i['id']):
            key=f"{kind}:{i['id']}";m=MARK.search(str(i.get('content')))
            if key in seen:continue
            seen.add(key)
            if m and m[1] in own:continue
            # Sem indicação clara de nota pública, trata como privada.
            t=support89.event(x,t,'Solução proposta' if kind=='ITILSolution' else 'Nota',plain(i.get('content')) or 'Sem texto','Pública' if kind=='ITILSolution' or i.get('is_private')==0 else 'Interna',source='GLPI');change=True
    st=STATUS.get(r['status']);before=l.get('status');gone=('Resolvido','Fechado')
    if st and before!=r['status'] and st!=t['status'] and not (before is None and not new):
        # Só o estado do GLPI muda o estado aqui; o texto de uma solução proposta nunca encerra.
        t=support89.event(x,t,'Reabertura' if t['status'] in gone and st not in gone else 'Situação no GLPI',f"{t['status']} → {st}",'Pública',source='GLPI');t=dict(t,status=st,**(dict(reopened=t.get('reopened',0)+1) if t['timeline'][-1]['kind']=='Reabertura' else {}));change=True
    if change:x.save('chamado',t,'receber do GLPI',SUP)
    fresh=dict(l,seen=sorted(seen)[-400:],mod=str(r['date_mod']),status=r['status'])
    if fresh!=l:x.save('vinculo',fresh,'atualizar vínculo')
    return 'novo' if new else 'atualizado' if change else 'igual'
def sync(x):support89.attends(x);k=live(x,x.text('id',20),'acompanhar');return later(x,k,lambda:pull(x.project,x.actor,k['id']))
def hook_key(x):import library;return library.secret(x.org,x.project,'glpi-webhook')
def sign_event(x):
    """Só na simulação: assina um evento de ensaio como o GLPI assinaria com o segredo cadastrado."""
    ambiente.only_trial();x.role('Operações');b=x.text('body',4000,2);return dict(assinatura=hmac.new(hook_key(x),b.encode(),hashlib.sha256).hexdigest())
def event(x):
    """O evento só avisa qual chamado mudou. O conteúdo é lido pela API, nunca aceito do corpo."""
    x.check('Usar conexão');k=live(x,x.text('id',20),'acompanhar');b=x.text('body',4000,2);require(hmac.compare_digest(hmac.new(hook_key(x),b.encode(),hashlib.sha256).hexdigest(),str(x.args.get('signature',''))),403,'Assinatura inválida')
    try:n=json.loads(b)['item']['items_id'];require(type(n) is int and n>0,422)
    except (ValueError,KeyError,TypeError):require(False,422,'Evento sem item')
    key=digest([k['id'],b])[:24]
    if key in x.items('evento'):return dict(situacao='Evento repetido, ignorado')
    x.save('evento',dict(id=key,conn=k['id'],external=n),'receber evento');return later(x,k,lambda:pull(x.project,x.actor,k['id'],n))
def simulate(x):
    """Ação externa de ensaio, feita direto no servidor de contrato."""
    import glpisim101 as g
    ambiente.only_trial();x.role('Operações');s=g.server().state;a=x.pick('action',['novo chamado','nota pública','nota privada','reabrir','propor solução','perder resposta','indisponível','disponível']);n=x.num('external',0,10**10,0);t=x.args.get('text') or 'Ensaio'
    if a=='novo chamado':return dict(numero=s.add('Ticket',dict(name=t[:120],content='<p>'+t+'</p>',impact=4,urgency=4,entities_id=1,itilcategories_id=1,_users_id_requester=1)))
    if a in ('perder resposta','indisponível','disponível'):
        if a=='perder resposta':s.lose=1
        else:s.down=a=='indisponível'
        return dict(situacao=a)
    require(n in s.rows['Ticket'],404,'Chamado inexistente no servidor de contrato')
    if a=='reabrir':s.rows['Ticket'][n].update(status=2,date_mod=g.stamp());return dict(situacao='reaberto')
    return dict(id=s.add('ITILSolution' if a=='propor solução' else 'ITILFollowup',dict(itemtype='Ticket',items_id=n,content=t,is_private=int(a=='nota privada'))))


# ---------- Recorrência, correlação e problema ----------
STOP=set('para pela pelo com sem uma não que está esta este mais como quando'.split())
words=lambda t:{w for w in re.findall(r'[a-zà-ÿ0-9_]{4,}',t.casefold()) if w not in STOP}
def alike(a,b):a,b=words(a),words(b);return len(a&b)/len(a|b) if a|b else 0
def groups(x,least=.5):
    T=[t for t in x.items('chamado',SUP).values() if not t.get('duplicate')];T=sorted(T,key=lambda t:t['created'])[-300:];out=[]
    for t in T:
        g=next((g for g in out if g[0]['category']==t['category'] and alike(g[0]['title']+' '+g[0]['text'],t['title']+' '+t['text'])>=least),None)
        if g:g.append(t)
        else:out.append([t])
    return [g for g in out if len(g)>1]
def recurring(x):support89.attends(x);return dict(grupos=[dict(categoria=g[0]['category'],assunto=g[0]['title'],chamados=', '.join(t['number'] for t in g),quantidade=len(g)) for g in groups(x)] or 'Nenhuma recorrência')
def duplicate(x):
    support89.attends(x);t,o=(x.get('chamado',x.text(k,20),SUP) for k in ('ticket','original'));require(t['id']!=o['id'] and not o.get('duplicate'),409,'Escolha o chamado original');require(t['requester']!='Agente',409)
    x.save('chamado',dict(support89.event(x,t,'Duplicado','Mesmo incidente de '+o['number']),duplicate=o['id']),'marcar duplicado',SUP);x.save('chamado',support89.event(x,o,'Duplicado','Relato repetido em '+t['number']),'receber duplicado',SUP)
def logs(x):
    """Correlaciona registros mascarados pelo trace. Guarda só referências."""
    import support51
    support89.attends(x);t=x.get('chamado',x.text('ticket',20),SUP);tr=x.text('trace',32,32);require(re.fullmatch('[0-9a-f]{32}',tr),422,'Trace inválido');r=support51.search(x.c,x.project,x.actor,dict(trace=tr));require(r['rows'],404,'Nenhum registro deste trace na sua visão');top=[dict(codigo=g['code'] or 'sem código',componente=g['component'],nivel=g['level'],vezes=g['count']) for g in r['groups']]
    x.save('chamado',dict(support89.event(x,t,'Correlação',f"Trace {tr}: "+'; '.join(f"{g['codigo']} em {g['componente']} ({g['vezes']})" for g in top)[:900],trace=tr,refs=[l['id'] for l in r['rows']][:50]),trace=tr),'correlacionar logs',SUP);return dict(registros=len(r['rows']),grupos=top)
def problem(x):
    support89.attends(x);T=[x.get('chamado',i,SUP) for i in x.many('tickets')];require(T,422,'Escolha ao menos um chamado');p=x.save('problema',dict(title=x.text('title',120,5),tickets=[t['id'] for t in T],state='Em investigação',whys=[],cause='',cause_type='',workaround='',actions=[],demand='',fix=None),'abrir problema');return dict(id=p['id'],**chama_fluxo(x,p,T))
def chama_fluxo(x,p,T):
    """Fluxo que começa pelo evento “incidente” parte daqui. Se não puder começar, o problema fica aberto do mesmo jeito."""
    import fluxos
    y=x.of(fluxos.AREA)
    if not x.can('Executar') or not any(f['estado']=='Em uso' and fluxos.inicio(f['ativo']['spec']).get('evento')=='incidente' for f in fluxos.fluxos(y).values()):return {}
    try:
        with x.c.connection.transaction():r=fluxos.recebe(y,'incidente',p['id'],dict(titulo=p['title'],chamados=', '.join(t['number'] for t in T),texto='\n'.join(t['title']+': '+t['text'] for t in T)[:8000]))
        return dict(fluxos=r['comecaram'])
    except evo.access.HTTPException as e:return dict(aviso='O fluxo não começou: '+str(e.detail)[:200])
def levar(x):
    import percurso
    support89.attends(x);p=x.get('problema',x.text('id',20));require(p['state']!='Encerrado',409,'Problema encerrado');T=[x.get('chamado',t,SUP) for t in p['tickets']];return percurso.leva(x,'incidente',p['id'],p['title'],'\n'.join(filter(None,[p['title'],p['cause'] and 'Causa: '+p['cause'],p['workaround'] and 'Contorno: '+p['workaround'],*[f"{t['number']}: {t['text']}" for t in T]]))[:20000])
def analyse(x):
    support89.attends(x);p=x.get('problema',x.text('id',20));require(p['state']!='Encerrado',409);w=[x.text(f'why{i}',300,5) for i in range(1,6) if str(x.args.get(f'why{i}') or '').strip()];require(len(w)==5,422,'Responda aos cinco porquês');require(len({v.casefold() for v in w})==5,422,'Cada resposta deve aprofundar a anterior')
    x.save('problema',dict(p,whys=w,cause=x.text('cause',600,10),cause_type=x.pick('cause_type',CAUSES),evidence=x.text('evidence',600,5),workaround=str(x.args.get('workaround') or '')[:600],state='Erro conhecido'),'registrar causa raiz')
def prevention(x):support89.attends(x);p=x.get('problema',x.text('id',20));import sec97;x.save('problema',dict(p,actions=p['actions']+[dict(id=evo.new(),text=x.text('text',300,5),owner=x.pick('owner',support89.staff(x)),due=sec97.day(x.args.get('due'),'prazo').isoformat(),done='')]),'criar ação preventiva')
def prevention_done(x):
    p=x.get('problema',x.text('id',20));a=next((a for a in p['actions'] if a['id']==x.args.get('action')),None);require(a and not a['done'],409);require(a['owner']==x.actor,403,'Só a pessoa responsável conclui a ação');x.save('problema',dict(p,actions=[dict(b,done=x.text('evidence',300,5)) if b is a else b for b in p['actions']]),'concluir ação preventiva')
def demand(x):
    """A demanda técnica nasce na fila comum e segue todas as aprovações."""
    x.role('Autoria');p=x.get('problema',x.text('id',20));require(p['whys'],409,'Registre a causa raiz antes de pedir a correção');require(not p['demand'],409,'Problema já tem demanda');h=evo.backlog.history(x.c);code=next('D'+str(i) for i in range(710000,719999) if 'D'+str(i) not in h);nums=', '.join(x.get('chamado',t,SUP)['number'] for t in p['tickets'])
    evo.backlog.execute(x.c,x.project,x.actor,evo.backlog.Command(action='Cadastrar',key='pb-'+p['id'],code=code,reason='Correção de problema',evidence='Problema '+p['id'],content=evo.backlog.Ticket(problema=p['title']+'. '+p['cause'],objetivo='Eliminar a causa raiz',perfis='Suporte',fluxo='Problema → correção → reteste',regras='Cobrir com teste de regressão',referencias=nums,prioridade='Alta',responsavel=x.actor)));x.save('problema',dict(p,demand=code),'abrir demanda');return dict(demanda=code)
def fix(x):
    x.role('Operações','Engenharia');p=x.get('problema',x.text('id',20));require(p['demand'],409,'Abra a demanda antes');a=x.get('artefato',x.text('artifact',20),art98.AREA);h=evo.backlog.history(x.c).get(p['demand'],[]);x.save('problema',dict(p,fix=dict(artifact=a['id'],name=a['name'],version=a['version'],digest=a['digest'],demand_state=h[-1]['state'] if h else '')),'vincular versão corrigida')
def postmortem(x):
    support89.attends(x);p=x.get('problema',x.text('id',20));require(p['whys'],409,'Registre a causa raiz antes');T=[x.get('chamado',t,SUP) for t in p['tickets']];line=sorted((dict(at=e['at'],ticket=t['number'],event=e['kind']) for t in T for e in t['timeline']),key=lambda e:e['at'])[:80]
    return dict(id=x.save('postmortem',dict(problem=p['id'],title=p['title'],impact=x.text('impact',600,5),good=x.text('good',600,5),bad=x.text('bad',600,5),line=line,state='Em revisão'),'escrever post-mortem')['id'])
def suggest(x):
    """Rascunho montado com dados do problema. Notas internas e nomes ficam fora."""
    support89.attends(x);p=x.get('problema',x.text('id',20));require(p['whys'],409,'Registre a causa raiz antes');return dict(id=x.save('artigo',dict(problem=p['id'],title=p['title'],text=f"Sintoma: {p['title']}\n\nCausa: {p['cause']}\n\nComo contornar: {p['workaround'] or 'sem contorno conhecido'}\n\nCorreção: {(p['fix'] or {}).get('version') or 'em andamento'}",state='Em revisão'),'sugerir artigo')['id'])
def review(x):
    kind=x.pick('kind',['artigo','postmortem']);a=x.get(kind,x.text('id',20));x.check('Editar');x.independent(a);require(a['state']=='Em revisão',409);ok=x.pick('result',['aprovar','devolver'])=='aprovar'
    text=x.text('text',8000,20) if kind=='artigo' and ok and x.args.get('text') else a.get('text');x.save(kind,dict(a,state='Aprovado' if ok else 'Devolvido',text=text,reviewer=x.actor,note=x.text('note',400,3)),'revisar '+kind)
def t_link(x):
    k,t=chosen(x,'vincular');a=x.get('artigo',x.text('article',20));require(a['state']=='Aprovado',409,'Artigo sem revisão humana');require(link_of(x,t['id'],k['id']),409,'Chamado sem vínculo');return reply(enqueue(x,k,'vincular',t['id'],dict(title=a['title'],text=a['text'])))
def finish(x):
    p=x.get('problema',x.text('id',20));x.role('Operações','Produto');x.independent(p);why=[m for ok,m in ((p['fix'],'versão corrigida'),(any(q['problem']==p['id'] and q['state']=='Aprovado' for q in x.items('postmortem').values()),'post-mortem aprovado'),(p['actions'] and all(a['done'] for a in p['actions']),'ações preventivas concluídas')) if not ok];require(not why,409,'Falta: '+', '.join(why));x.save('problema',dict(p,state='Encerrado'),'encerrar problema')
def history(x):
    """Soluções anteriores. Quem não é do suporte vê só artigo aprovado."""
    q=x.text('query',200,3);team=x.job in ('Operações','Engenharia');out=[dict(origem='artigo',titulo=a['title'],texto=a['text'][:300],nota=round(alike(q,a['title']+' '+a['text']),2)) for a in x.items('artigo').values() if a['state']=='Aprovado']
    if team:out+=[dict(origem='erro conhecido',titulo=p['title'],texto=(p['workaround'] or p['cause'])[:300],nota=round(alike(q,p['title']+' '+p['cause']),2)) for p in x.items('problema').values() if p['whys']]+[dict(origem=t['number'],titulo=t['title'],texto=next(e['text'] for e in reversed(t['timeline']) if e['kind']=='Solução')[:300],nota=round(alike(q,t['title']+' '+t['text']),2)) for t in x.items('chamado',SUP).values() if any(e['kind']=='Solução' for e in t['timeline'])]
    return dict(resultados=sorted((o for o in out if o['nota']>0),key=lambda o:-o['nota'])[:10] or 'Nada semelhante')


def view(x):
    F=evo.field;team=x.job in ('Operações','Engenharia');staff=team or x.job in ('Produto','Autoria','QA');K=list(x.items('conexao').values());T=sorted(x.items('chamado',SUP).values(),key=lambda t:t['created'],reverse=True)[:60] if staff else [];pickT=[dict(id=t['id'],name=t['number']+' · '+t['title'][:60]) for t in T];on=[dict(id=k['id'],name=k['name']) for k in K if k['active']];num={t['id']:t['number'] for t in x.items('chamado',SUP).values()};V=x.items('vinculo');arts=[dict(id=a['id'],name=f"{a['name']} {a['version']}") for a in x.items('artefato',art98.AREA).values()]
    def conn(k):
        e=dict(id=k['id']);acts=[evo.action('test','Testar sem escrita',**e)]
        if k['active']:acts+=[evo.action('sync','Sincronizar',**e),evo.action('deliver','Enviar pendentes',**e)]
        if x.job=='Operações':acts.append(evo.action('switch','Desativar' if k['active'] else 'Ativar',not k['active'],on=not k['active'],**e))
        fm=[evo.form('mapping','Mapear '+t,F('external','No GLPI','text',[dict(id=str(r['id']),name=r['name']) for r in k['found'][t]]),F('internal','No ForgeIA','text',dict(entidade=[x.project],usuário=support89.staff(x),categoria=list(support89.CATEGORY),fila=support89.LEVELS)[t]),extra=dict(e,type=t)) for t in MAPS] if k.get('found') else []
        return evo.card(k['name'],f"{k['base']} · {k['where']}",k.get('version') and f"GLPI {k['version']} · perfil {k['profile']}",'Ferramentas: '+', '.join(k['tools']),k.get('reason'),badge=('Ativa' if k['active'] else 'Inativa')+' · '+k['state'],key=k['id'],actions=acts,forms=fm,table=evo.table(['Tipo','GLPI','ForgeIA'],[[t,next((r['name'] for r in k['found'][t] if str(r['id'])==i),i),v] for t,m in k['maps'].items() for i,v in m.items()]))
    def prob(p):
        e=dict(id=p['id']);fm=[];acts=[]
        if team and p['state']!='Encerrado':
            fm+=[evo.form('analyse','Registrar causa raiz',*[F(f'why{i}',f'{i}º porquê',value=(p['whys']+['']*5)[i-1]) for i in range(1,6)],F('cause','Causa raiz','textarea',value=p['cause']),F('cause_type','Tipo','text',CAUSES,p['cause_type']),F('evidence','Evidência',value=p.get('evidence','')),F('workaround','Contorno','textarea',value=p['workaround'],optional=True),extra=e),evo.form('prevention','Ação preventiva',F('text','Ação'),F('owner','Responsável','text',support89.staff(x)),F('due','Prazo','date'),extra=e)]
            if p['whys']:fm.append(evo.form('postmortem','Escrever post-mortem',F('impact','Impacto','textarea'),F('good','O que funcionou','textarea'),F('bad','O que faltou','textarea'),extra=e));acts.append(evo.action('suggest','Sugerir artigo',**e))
            if p['demand'] and arts:fm.append(evo.form('fix','Vincular versão corrigida',F('artifact','Versão','text',arts),extra=e))
        fm+=[evo.form('prevention_done','Concluir: '+a['text'][:60],F('evidence','Evidência'),extra=dict(e,action=a['id'])) for a in p['actions'] if not a['done'] and a['owner']==x.actor]
        if team and p['state']!='Encerrado' and x.can('Editar'):acts.append(evo.action('levar','Levar a um setor',**e))
        if x.job=='Autoria' and p['whys'] and not p['demand']:acts.append(evo.action('demand','Abrir demanda de correção',True,**e))
        if x.job in ('Operações','Produto') and p['author']!=x.actor and p['state']!='Encerrado':acts.append(evo.action('finish','Encerrar problema',True,**e))
        return evo.card(p['title'],'Chamados: '+', '.join(num[t] for t in p['tickets']),p['cause'] and f"Causa ({p['cause_type']}): {p['cause']}",p['workaround'] and 'Contorno: '+p['workaround'],p['demand'] and 'Demanda: '+p['demand'],p['fix'] and f"Corrigido em {p['fix']['name']} {p['fix']['version']}",badge=p['state'],key=p['id'],actions=acts,forms=fm,table=evo.table(['Ação preventiva','Responsável','Prazo','Conclusão'],[[a['text'],a['owner'],a['due'],a['done'] or 'pendente'] for a in p['actions']]) if p['actions'] else None)
    def rev(kind,a):return evo.card(a['title'],*([] if kind=='artigo' else ['Impacto: '+a['impact'],'Funcionou: '+a['good'],'Faltou: '+a['bad']]),a.get('note') and 'Revisão: '+a['note'],badge=('Artigo' if kind=='artigo' else 'Post-mortem')+' · '+a['state'],key=a['id'],markdown=a['text'] if kind=='artigo' else None,forms=[evo.form('review','Revisar',F('result','Decisão','text',['aprovar','devolver']),*([F('text','Texto final','markdown',value=a['text'],max=8000,rascunho='artigo:'+a['id'])] if kind=='artigo' else []),F('note','Comentário'),extra=dict(id=a['id'],kind=kind))] if a['state']=='Em revisão' and a['author']!=x.actor and x.can('Editar') else [])
    out=[]
    if staff:
        base=[F('conn','Conexão','text',on),F('ticket','Chamado','text',pickT)];tools=[evo.form('t_open','Abrir no GLPI',*base),evo.form('t_comment','Comentar',*base,F('visibility','Visibilidade','text',['Interna','Pública']),F('text','Texto','textarea')),evo.form('t_update','Atualizar impacto e urgência',*base,F('impact','Impacto','text',support89.SCALE),F('urgency','Urgência','text',support89.SCALE)),evo.form('t_assign','Atribuir à fila atual',*base),evo.form('t_attach','Anexar texto',*base,F('name','Nome do arquivo',value='diagnostico.txt'),F('content','Arquivo','textfile'),F('public_ok','O solicitante pode ver este anexo','checkbox')),evo.form('t_solve','Resolver',*base,F('text','Solução','textarea')),evo.form('t_reopen','Reabrir',*base,F('reason','Motivo')),evo.form('t_link','Vincular artigo',*base,F('article','Artigo','text',[dict(id=a['id'],name=a['title']) for a in x.items('artigo').values() if a['state']=='Aprovado'])),evo.form('t_get','Consultar no GLPI',*base)]
        out+=[evo.section('Problemas',cards=[prob(p) for p in sorted(x.items('problema').values(),key=lambda p:p['created'],reverse=True)[:500]],forms=[evo.form('problem','Abrir problema',F('title','Título'),F('tickets','Chamados','multi',pickT)),evo.form('recurring','Procurar recorrências'),evo.form('duplicate','Marcar duplicado',F('ticket','Chamado','text',pickT),F('original','Original','text',pickT)),evo.form('logs','Correlacionar logs',F('ticket','Chamado','text',pickT),F('trace','Trace'))] if team else []),
            evo.section('Conexões GLPI','O teste não grava nada no GLPI. Endereço externo exige credencial no cofre e fornecedor aprovado.',open=False,cards=[conn(k) for k in K[-500:][::-1]] if team else [],forms=[evo.form('connection','Nova conexão',F('name','Nome'),F('base','Endereço',value='contrato local'),F('where','Ambiente','text',ENVS,evo.ENV),F('tools','Ferramentas','multi',TOOLS))] if team else []),
            evo.section('Ferramentas do chamado','Nota interna segue como privada. Resposta pública aparece para o solicitante.',open=False,forms=tools if team and on else [],table=evo.table(['Ferramenta','Chamado','Visibilidade','Situação','Tentativas','Motivo'],[[e['tool'],num.get(e['ticket'],''),'interna' if e['private'] else 'pública',e['state'],e['tries'],e.get('reason','')] for e in sorted(x.items('envio').values(),key=lambda e:e['created'],reverse=True)[:500]],'Envios') if team else None),
            evo.section('Vínculos',open=False,table=evo.table(['Chamado','Número no GLPI','Última alteração lida'],[[num.get(v['ticket'],''),v['external'],v['mod'] or 'ainda não lida'] for v in list(V.values())[-500:][::-1]]) if team else None),
            evo.section('Revisões',open=False,cards=[rev(kind,a) for kind in ('artigo','postmortem') for a in list(x.items(kind).values())[-500:][::-1]])]
        if ambiente.trial() and x.job=='Operações':out.append(evo.section('Ensaio do GLPI','Simula o que outra pessoa faz no GLPI.',open=False,forms=[evo.form('simulate','Executar no servidor de contrato',F('action','Ação','text',['novo chamado','nota pública','nota privada','reabrir','propor solução','perder resposta','indisponível','disponível']),F('external','Número no GLPI','number',value=0),F('text','Texto','textarea',optional=True))]))
    out.append(evo.section('Soluções anteriores',forms=[evo.form('history','Pesquisar',F('query','O que aconteceu'))]))
    return dict(title=AREA,intro='Um incidente restabelece o serviço. Um problema elimina a causa.',sections=out)


OPS={k:globals()[k] for k in ('connection','test','mapping','switch','deliver','t_open','t_comment','t_update','t_assign','t_attach','t_solve','t_reopen','t_get','t_link','sync','sign_event','event','simulate','recurring','duplicate','logs','problem','levar','analyse','prevention','prevention_done','demand','fix','postmortem','suggest','review','finish','history')}
READS=('recurring','history','t_get','simulate','sign_event')
