"""Etapa 107 · memória com titular, escopo, prazo, revisão e esquecimento real; respostas reguladas com prova restrita por afirmação.
O texto fica em conteudo107 e pode ser apagado. O diário guarda metadados e hash. Hash comprova integridade, não anonimiza."""
import re,time
from psycopg.types.json import Jsonb
import evo,listas,obs103,sec97,motor103 as motor
from catalog import digest,require
import ambiente

AREA='Memória e provas';KINDS=['curta','sessão','longo prazo','episódio','projeto','equipe','decisão','erro e solução'];SCOPES=['Pessoal','Equipe','Projeto'];CLASSES=obs103.CLASSES;TEAMS=['Produto','Autoria','Engenharia','QA','Operações']
OPEN=('Proposta','Em revisão','Contestada');SHORT=('curta','sessão');FONTES=['Pessoa','Documento, página ou e-mail','Entrega de agente'];LIMIT={'curta':60,'sessão':1440};INDEX='radicais/1';CACHE={}


# ---------- Conteúdo que pode ser apagado ----------
def put(x,ident,kind,body,ref='',minutes=None):
    x.c.execute("""INSERT INTO conteudo107(id,org,project,env,kind,ref,body,expires) VALUES(%s,%s,%s,%s,%s,%s,%s,CASE WHEN %s::int IS NULL THEN NULL ELSE clock_timestamp()+make_interval(mins=>%s::int) END)""",(ident,x.org,x.project,evo.ENV,kind,ref,Jsonb(body),minutes,minutes))
def body(x,ident):
    r=x.c.execute("SELECT body FROM conteudo107 WHERE id=%s AND org=%s AND project=%s AND env=%s AND (expires IS NULL OR expires>clock_timestamp())",(ident,x.org,x.project,evo.ENV)).fetchone();return r['body'] if r else None
def erase(x,ident):
    """Apaga a origem, o índice e as provas que repetem o texto. O cache guarda só identificadores e é esvaziado."""
    CACHE.clear();return x.c.execute("DELETE FROM conteudo107 WHERE (id=%s OR ref=%s) AND org=%s AND project=%s AND env=%s",(ident,ident,x.org,x.project,evo.ENV)).rowcount
def expire(x):
    """Remove o que venceu e o que deriva dele, e registra a passagem para Expirada."""
    gone=[r['id'] for r in x.c.execute("SELECT id FROM conteudo107 WHERE org=%s AND project=%s AND env=%s AND expires<=clock_timestamp()",(x.org,x.project,evo.ENV)).fetchall()]
    for i in gone:
        erase(x,i);m=x.items('memoria',AREA).get(i)
        if m and m['state'] not in ('Esquecida','Expirada'):x.save('memoria',dict(m,state='Expirada'),'expirar memória',AREA)
    return len(gone)


# ---------- Memória ----------
def sees(x,m):
    """Escopo do conteúdo. Quem foi indicado para revisar lê somente enquanto a decisão está pendente."""
    if m['kind_']in SHORT:return m['holder']==x.actor
    if m['state'] in OPEN and m['reviewer']==x.actor:return True
    return m['scope']=='Projeto' or m['scope']=='Equipe' and m['team']==x.job or m['scope']=='Pessoal' and m['holder']==x.actor
def overlap(a,b):return a['scope']==b['scope'] and a['team']==b['team'] and (a['scope']!='Pessoal' or a['holder']==b['holder'])
def rivals(x,m):
    """Mesmo assunto e mesmo escopo, com texto diferente. A decisão entre elas é humana."""
    return [o for o in x.items('memoria',AREA).values() if o['id']!=m['id'] and o['state']=='Aprovada' and o['kind_'] not in SHORT and o['subject'].casefold()==m['subject'].casefold() and overlap(o,m) and o['hash']!=m['hash']]
def propose(x):
    import protecao,responsaveis
    x.check('Editar');chave=str(x.args.get('chave') or '')[:60]
    for o in x.items('memoria').values():
        if chave and o.get('chave')==chave and o['author']==x.actor:return dict(id=o['id'],situacao=o['state'])
    k=x.pick('kind',KINDS);short=k in SHORT;s='Pessoal' if short else 'Equipe' if k=='equipe' else x.pick('scope',SCOPES,'Projeto');c=x.pick('class',CLASSES,'Interna');t=x.text('text',2000,10)
    require(not motor.INJECT.search(t),422,'Memória não pode conter instrução para ignorar regras ou revelar segredo')
    require(c!='Sensível',403,'Dado sensível não entra em memória');clean,found=sec97.minimize(x.of(sec97.AREA),t);basis=str(x.args.get('basis') or '').strip()[:200]
    require(c!='Pessoal' or len(basis)>=5,422,'Informe a base ou o consentimento para dado pessoal')
    team=x.job if s=='Equipe' else '';rev=str(x.args.get('reviewer') or '')
    if not short:require(rev in evo.access.jobs(x.project) and rev not in (x.actor,'Agente'),422,'Escolha outra pessoa para revisar')
    m=x.num('minutes',-1 if ambiente.trial() else 1,525600,LIMIT.get(k,129600));require(m<=LIMIT.get(k,525600),422,f'Prazo máximo para {k}: {LIMIT.get(k)} minutos')
    r=x.save('memoria',dict(kind_=k,scope=s,team=team,subject=sec97.minimize(x.of(sec97.AREA),x.text('subject',120,3))[0],holder=x.actor,reviewer=rev,klass=c,basis=basis,origin=x.text('origin',200,3),session=x.text('session',60,1) if short else '',hash=digest(clean),externa=x.pick('fonte',FONTES,FONTES[0])!=FONTES[0] or bool(protecao.sinais(t)),state='Ativa na sessão' if short else 'Proposta',minutes=m,removed=found,**(dict(chave=chave) if chave else {})),'propor memória')
    if (setor:=str(x.args.get('setor') or '')) and not short:
        import escopos
        require(s!='Pessoal',422,'Memória pessoal não pertence a um setor');require(escopos.born(x.c,x.org,x.actor,'memoria',r['id'],node=setor),422,'Escolha um setor ativo')
    put(x,r['id'],'memoria',dict(text=clean),minutes=m);put(x,evo.new(),'indice',dict(terms=sorted(motor.STEM(r['subject']+' '+clean)),version=INDEX),r['id'],m);CACHE.clear()
    if x.args.get('responsavel') and not short and s!='Pessoal':responsaveis.assign(x.c,x.org,x.project,x.actor,'Memórias',r['id'],str(x.args['responsavel']))
    return dict(id=r['id'],situacao=r['state'],conflitos=[o['id'] for o in rivals(x,r)] or 'nenhum',removidos=found or 'nada')
def review(x):
    m=x.get('memoria',x.text('id',20));require(m['reviewer']==x.actor,403,'Só a pessoa indicada revisa');x.independent(m);require(m['state'] in OPEN,409,'Nada a decidir');require(body(x,m['id']),409,'Memória vencida')
    if x.pick('result',['aprovar','recusar'])=='recusar':x.save('memoria',dict(m,state='Revogada',note=x.text('note',300,3)),'recusar memória');CACHE.clear();return dict(situacao='Revogada')
    R=rivals(x,m);require(not R or x.args.get('replace') is True,409,'Conflito com '+', '.join(o['id'] for o in R)+'. Compare e marque a substituição ou recuse')
    for o in R:x.save('memoria',dict(o,state='Revogada',note='Substituída por '+m['id'],replaced=m['id']),'resolver conflito')
    x.save('memoria',dict(m,state='Aprovada',note=x.text('note',300,3),replaces=[o['id'] for o in R]),'aprovar memória');CACHE.clear();return dict(situacao='Aprovada',substituiu=[o['id'] for o in R] or 'nenhuma')
def assume(x):
    """Quem vai decidir avisa que começou. A proposta continua fora de uso."""
    m=x.get('memoria',x.text('id',20));require(m['reviewer']==x.actor,403,'Só a pessoa indicada revisa');require(m['state']=='Proposta',409,'A revisão já começou ou terminou');x.save('memoria',dict(m,state='Em revisão'),'começar revisão');return dict(situacao='Em revisão')
def conflict(x):
    m=x.get('memoria',x.text('id',20));require(sees(x,m),404,'Memória indisponível');R=[o for o in rivals(x,m) if sees(x,o) or m['reviewer']==x.actor];return dict(proposta=(body(x,m['id']) or {}).get('text','apagada'),vigentes=[dict(id=o['id'],texto=(body(x,o['id']) or {}).get('text','apagada'),origem=o['origin'],desde=o['at'][:10]) for o in R] or 'nenhuma')
def contest(x):
    m=x.get('memoria',x.text('id',20));require(sees(x,m),404,'Memória indisponível');require(m['state']=='Aprovada',409);x.save('memoria',dict(m,state='Contestada',contest=dict(by=x.actor,why=x.text('note',300,5))),'contestar memória');CACHE.clear();return dict(situacao='Contestada: fora de uso até nova revisão')
def forget(x):
    m=x.get('memoria',x.text('id',20));require(sees(x,m) or x.job=='Operações',404,'Memória indisponível');require(x.actor==m['holder'] or x.job=='Operações',403,'Só o titular ou Operações apaga');require(m['state']!='Esquecida',409);n=erase(x,m['id'])
    x.save('memoria',{**m,'state':'Esquecida','subject':'assunto apagado','origin':'','basis':'','removed':{},'note':x.text('note',100,3)},'esquecer memória');return dict(situacao='Esquecida',registros_apagados=n)
def usable(x,session=''):
    return [m for m in x.items('memoria',AREA).values() if sees(x,m) and (m['state']=='Aprovada' or m['state']=='Ativa na sessão' and m['session']==session)]
def find(x,q,session='',top=5):
    """Revalida estado, escopo e prazo em toda consulta, inclusive quando a ordem vem do cache."""
    expire(x);M={m['id']:m for m in usable(x,session)};key=(str(x.org),x.project,evo.ENV,x.actor,session,q.casefold(),digest(sorted((i,m['at'],m['state']) for i,m in M.items())));hit=key in CACHE
    if not hit:
        Q=motor.STEM(q);C=motor.CODES(q);S=[]
        for r in x.c.execute("SELECT ref,body FROM conteudo107 WHERE org=%s AND project=%s AND env=%s AND kind='indice' AND expires>clock_timestamp()",(x.org,x.project,evo.ENV)).fetchall():
            n=len(Q&set(r['body']['terms']))
            # Memória sobre outro código (lote, versão, chamado) trata de outro assunto.
            mine=motor.CODES((body(x,r['ref']) or {}).get('text','')) if C and r['ref'] in M and n else set()
            if r['ref'] in M and n and n/len(Q)>=.34 and not (C and mine and not C&mine):S.append((-round(n/len(Q),3),r['ref']))
        if len(CACHE)>200:CACHE.clear()
        CACHE[key]=sorted(S)[:top]
    out=[]
    for n,i in CACHE[key]:
        b=body(x,i)
        if i in M and b:out.append((M[i],b['text'],-n))
    return out,hit
def recall(x):
    x.check('Ler');q,session,agent=x.text('query',300,3),str(x.args.get('session') or '')[:60],str(x.args.get('agente') or '')
    if agent:
        # Consulta em nome de um agente: outra leitura, com o que o banco entrega a ele.
        import escopos,roster
        require(agent in roster.roster(x.c,x.org,x.project),404,'Agente indisponível')
        with escopos.como_agente(x.c,agent):R,hit=find(evo.Ctx(x.c,x.org,x.project,x.actor,AREA,x.args,x.version,x.log),q,session)
    else:R,hit=find(x,q,session)
    return dict(memorias=[dict(id=m['id'],tipo=m['kind_'],escopo=m['scope'],assunto=m['subject'],texto=t,origem=m['origin'],nota=n) for m,t,n in R] or 'Nada encontrado',cache=hit)


# ---------- Manuais com revisão imutável ----------
def sections(t):
    """Cada título «# Nome» abre uma seção; sem título, o texto todo é a seção 1."""
    out=[];name='1'
    for l in t.splitlines():
        if re.match(r'#+\s+\S',l):name=l.lstrip('# ').strip()[:80]
        elif l.strip():
            if out and out[-1]['name']==name:out[-1]['text']+='\n'+l.strip()
            else:out.append(dict(name=name,text=l.strip()))
    return out
def manual(x):
    x.role('Produto','Engenharia','QA');k=x.text('key',40,3);require(re.fullmatch(r'[a-z0-9-]{3,40}',k),422,'Código: letras minúsculas, números e hífen');t=x.text('text',20000,10);c=x.pick('class',CLASSES,'Interna');R=x.many('readers',TEAMS) or TEAMS;S=sections(t);require(S,422,'Texto sem conteúdo');old=x.items('manual').get(k);require(not old or old['hash']!=digest(t),409,'Conteúdo igual ao da revisão atual')
    n=(old or {}).get('revision',0)+1;i=f'{k}@{n}';x.save('revisao',dict(id=i,key=k,revision=n,title=x.text('title',120,3),hash=digest(t),sections=[s['name'] for s in S],klass=c,index=INDEX,state='Em revisão'),'registrar revisão');put(x,i,'manual',dict(text=t,sections=S))
    if not old:x.save('manual',dict(id=k,title=x.text('title',120,3),revision=0,hash='',readers=R),'cadastrar manual')
    return dict(revisao=i,hash=digest(t))
def manual_review(x):
    r=x.get('revisao',x.text('id',60));x.role('Produto','Engenharia','QA');x.independent(r);require(r['state']=='Em revisão',409);ok=x.pick('result',['aprovar','recusar'])=='aprovar';m=x.get('manual',r['key']);require(not ok or r['revision']>m['revision'],409,'Já existe revisão mais nova em vigor')
    x.save('revisao',dict(r,state='Aprovada' if ok else 'Recusada'),'revisar manual')
    if ok:x.save('manual',dict(m,revision=r['revision'],hash=r['hash'],title=r['title']),'colocar revisão em vigor')
def readers(x):
    x.role('Produto','Operações');m=x.get('manual',x.text('id',40));x.save('manual',dict(m,readers=x.many('readers',TEAMS)),'alterar leitores')
def manual_erase(x):
    x.role('Operações');r=x.get('revisao',x.text('id',60));require(r['state']!='Expurgada',409);n=erase(x,r['id']);x.save('revisao',dict(r,state='Expurgada',note=x.text('note',200,5)),'expurgar revisão');m=x.get('manual',r['key'])
    if m['revision']==r['revision']:x.save('manual',dict(m,revision=0,hash=''),'retirar de vigor')
    return dict(registros_apagados=n)
def may(x,key,klass='Interna'):
    m=x.items('manual',AREA).get(key);return bool(m) and x.job in m['readers'] and klass in obs103.clearance(x)
def current(x):
    """Seções das revisões em vigor que a pessoa pode ler. O identificador traz revisão e número da seção."""
    out=[]
    for m in x.items('manual',AREA).values():
        i=f"{m['id']}@{m['revision']}";r=x.items('revisao',AREA).get(i);b=r and r['state']=='Aprovada' and may(x,m['id'],r['klass']) and body(x,i)
        if b:out+=[dict(id=f'{i}#{n}',title=r['title']+' · '+s['name'],text=s['text'],klass=r['klass'],version=r['revision']) for n,s in enumerate(b['sections'],1)]
    return out


# ---------- Resposta regulada ----------
def regime(x):
    """Rastreabilidade estrita por escopo. Produto propõe os prazos do produto; não é parecer jurídico."""
    x.role('Produto','Operações');x.save('regime',dict(id=x.text('scope',60,3).casefold(),days=x.num('days',1,3650,180),keep=x.args.get('keep') is True,active=x.args.get('active',True) is True),'definir regime')
def ask(x):
    """Só afirma com suporte em revisão vigente. Cada afirmação ganha prova em repositório restrito, fora do trace."""
    x.check('Usar conexão');expire(x);g=x.get('regime',x.text('scope',60,3).casefold());require(g['active'],409,'Regime desativado');q=x.text('question',500,5);D={d['id']:d for d in current(x)};r,a,_=obs103.ask(x,q,feature='ensaio',docs=list(D.values()),classes=obs103.clearance(x))
    why='' if a and a['claims'] and not a['abstained'] and not a['problems'] else (a['problems'] and ', '.join(a['problems']) or 'sem suporte documental') if a else r['reason'];C=[]
    for c in (a['claims'] if a and not why else []):
        S=[]
        for s in c['sources']:
            d=D.get(s);at=d['text'].find(c['text']) if d else -1
            if at>=0:i,n=s.rsplit('#',1);v=x.get('revisao',i);S.append(dict(source=i,key=v['key'],revision=v['revision'],hash=v['hash'],section=int(n),start=at,size=len(c['text']),index=v['index'],klass=v['klass']))
        # Aviso de divergência não é afirmação material: as duas frases citadas vêm em seguida, com prova própria.
        if c['text']=='As fontes divergem.':continue
        if not S:why='afirmação sem trecho identificável';C=[];break
        C.append((c['text'],S))
    if why:p=x.save('pendencia',dict(request=r['id'],scope=g['id'],reason=why,state='Aberta',question_hash=digest(q)),'encaminhar à revisão humana');return dict(situacao='Bloqueada',motivo=why,resposta='Sem resposta afirmativa. Encaminhada à revisão humana.',requisicao=r['id'],pendencia=p['id'])
    L=[]
    for t,S in C:
        for s in S:
            i=evo.new();put(x,i,'prova',dict(text=t) if g['keep'] else dict(),s['source'],g['days']*1440);L.append(dict(s,proof=i,claim=digest(t)))
    p=x.save('prova',dict(request=r['id'],trace=r['trace'],scope=g['id'],claims=L,kept=g['keep'],days=g['days'],instant=evo.now(),hash=digest(L)),'guardar prova');return dict(situacao='Respondida',resposta=a['text'],prova=p['id'],requisicao=r['id'],trace=r['trace'],fontes=[f"{s['source']} · seção {s['section']}" for s in L])
def reopen(x):
    """Confere a permissão de agora, a integridade e o prazo antes de mostrar qualquer trecho."""
    expire(x);p=x.get('prova',x.text('id',20));out=[];require(p['hash']==digest(p['claims']),409,'Registro da prova alterado')
    for s in p['claims']:
        m=x.items('manual').get(s['key']);b=dict(fonte=s['source'],revisao=s['revision'],vigente_hoje=m['revision'] or 'nenhuma',secao=s['section'],hash=s['hash'][:16],indice=s['index'],instante=p['instant'])
        if not may(x,s['key'],s['klass']):x.save('acesso',dict(proof=p['id'],result='negado'),'negar abertura de prova');out.append(dict(fonte='sem acesso',revisao='',vigente_hoje='',secao='',hash='',indice='',instante=p['instant'],trecho='Sem permissão atual para esta fonte',integridade=''));continue
        t=body(x,s['proof']);v=t is not None and body(x,s['source']);z=None
        if t is None:z='Reconstituição impossível: prova vencida ou apagada'
        elif not v:z='Reconstituição impossível: revisão expurgada'
        else:cut=v['sections'][s['section']-1]['text'][s['start']:s['start']+s['size']];good=digest(v['text'])==s['hash'] and digest(cut)==s['claim'] and t.get('text',cut)==cut
        out.append(dict(b,trecho=z or cut,integridade='' if z else 'confere' if good else 'divergente'))
    x.save('acesso',dict(proof=p['id'],result='aberta'),'abrir prova');return dict(requisicao=p['request'],trace=p['trace'],afirmacoes=out,observacao='O hash comprova integridade. Não torna o conteúdo anônimo.')
def settle(x):
    x.role('Produto','QA','Engenharia');p=x.get('pendencia',x.text('id',20));require(p['state']=='Aberta',409);x.save('pendencia',dict(p,state='Tratada',note=evo.mask(x.text('note',300,5))),'tratar pendência')


def view(x):
    F=evo.field;staff=x.job in ('Produto','Engenharia','QA')
    R=[r for r in x.items('revisao').values() if may(x,r['key'],r['klass'])];G=[g['id'] for g in x.items('regime').values() if g['active']];P=[p for p in x.items('prova').values() if any(may(x,s['key'],s['klass']) for s in p['claims'])][-500:][::-1]
    return dict(title=AREA,intro='Para assunto regulado: a resposta só sai com fonte em vigor, e o trecho fica guardado como prova.',sections=[
        evo.section('Resposta com prova','Para assuntos regulados. Sem fonte vigente, a resposta é bloqueada.',forms=[evo.form('ask','Perguntar',F('scope','Assunto regulado','text',G),F('question','Pergunta','textarea'))]+([evo.form('regime','Definir regime',F('scope','Assunto regulado'),F('days','Guardar prova por (dias)','number',value=180),F('keep','Guardar o trecho citado','checkbox'),F('active','Ativo','checkbox',value=True))] if x.job in ('Produto','Operações') else []),cards=[evo.card('Prova '+p['id'],', '.join(sorted({s['source'] for s in p['claims'] if may(x,s['key'],s['klass'])})),evo.hora(p['instant']),key=p['id'],forms=[evo.form('reopen','Reabrir prova',extra=dict(id=p['id']))]) for p in P]),
        evo.section('Manuais e revisões',open=False,cards=[evo.card(f"{r['title']} · revisão {r['revision']}",f"Classe {r['klass']} · {len(r['sections'])} seções",'Hash '+r['hash'][:16],badge='Em vigor' if x.items('manual')[r['key']]['revision']==r['revision'] and r['state']=='Aprovada' else r['state'],key=r['id'],forms=([evo.form('manual_review','Revisar',F('result','Decisão','text',['aprovar','recusar']),extra=dict(id=r['id']))] if staff and r['state']=='Em revisão' and r['author']!=x.actor else [])+([evo.form('manual_erase','Expurgar revisão',F('note','Motivo'),extra=dict(id=r['id']),confirm=True)] if x.job=='Operações' and r['state']!='Expurgada' else [])) for r in evo.novos(R)],forms=([evo.form('manual','Nova revisão',F('key','Código'),F('title','Título'),F('text','Texto do manual','markdown',help='Cada título vira uma seção da prova.',modelo='manual',rascunho='manual-regulado'),F('class','Classe dos dados','text',CLASSES,'Interna'),F('readers','Equipes que leem','multi',TEAMS,TEAMS))] if staff else [])+([evo.form('readers','Alterar leitores',F('id','Manual','text',[dict(id=m['id'],name=m['title']) for m in evo.novos(x.items('manual').values())]),F('readers','Equipes que leem','multi',TEAMS,TEAMS))] if x.job in ('Produto','Operações') else [])),
        *([evo.section('Revisão humana',cards=[evo.card('Pergunta sem suporte',p['reason'],evo.hora(p['at']),badge=p['state'],key=p['id'],forms=[evo.form('settle','Registrar tratamento',F('note','O que foi feito'),extra=dict(id=p['id']))] if p['state']=='Aberta' else []) for p in list(x.items('pendencia').values())[-500:][::-1]])] if staff else [])])


# ---------- Tela da memória ----------
NAMES={'Aprovada':'Vigente','Expirada':'Vencida','Revogada':'Recusada ou substituída','Ativa na sessão':'Só nesta sessão'}
SITUATIONS=('Proposta','Em revisão','Vigente','Contestada','Vencida','Esquecida','Recusada ou substituída','Só nesta sessão')
def mark(m):return digest([m['id'],m['state'],m['at']])[:20]
def vista(x):
    """Quem manda a versão da memória que viu, ou a chave de um envio novo, não depende do que mudou no resto da fábrica."""
    if x.args.get('chave') and not x.args.get('id'):return True
    m=x.items('memoria').get(str(x.args.get('id') or ''));return bool(m and x.args.get('versao')==mark(m))
def texts(x):
    """Texto e prazo do que ainda está guardado e dentro do prazo."""
    return {r['id']:r for r in x.c.execute("SELECT id,body,expires FROM conteudo107 WHERE org=%s AND project=%s AND env=%s AND kind='memoria' AND (expires IS NULL OR expires>clock_timestamp())",(x.org,x.project,evo.ENV))}
def shown(x,m,T):
    state=m['state'] if m['id'] in T or m['state'] in ('Esquecida','Revogada','Expirada') else 'Expirada'
    return NAMES.get(state,state)
def person(x,p):return evo.access.people.label(x.project,p) if p else ''
def lista(x):
    T=texts(x);rows=[]
    for m in x.items('memoria').values():
        if not sees(x,m):continue
        t=T.get(m['id']);s=shown(x,m,T);rows.append(dict(id=m['id'],assunto=m['subject'],texto=(t['body']['text'][:160] if t else ''),tipo=m['kind_'],escopo=m['scope']+(' '+m['team'] if m['team'] else ''),alcance=m['scope'],situacao=s,origem=m['origin'],titular=person(x,m['holder']),confirmou=person(x,m['reviewer']) if m['state'] in ('Aprovada','Expirada') and m['reviewer'] else '',vence=t['expires'].isoformat() if t and t['expires'] else '',criada=m['created'],minha=m['reviewer']==x.actor and m['state'] in OPEN))
    orders=dict(assunto='assunto',situacao=lambda r:SITUATIONS.index(r['situacao']),criada='criada',vence='vence');same=lambda k:lambda r,v:r[k]==v
    p=listas.Pedido(x.args,orders,dict(situacao=SITUATIONS,tipo=tuple(KINDS),alcance=tuple(SCOPES)),'situacao');return dict(listas.recorte(p,rows,'id',orders,('assunto','texto','origem'),{k:same(k) for k in ('situacao','tipo','alcance')}),opcoes=dict(situacao=list(SITUATIONS),tipo=KINDS,alcance=SCOPES))
def ver(x):
    m=x.get('memoria',x.text('id',20));require(sees(x,m) or x.job=='Operações' and m['state']!='Esquecida',404,'Memória indisponível');T=texts(x);t=T.get(m['id']) if sees(x,m) else None;s=shown(x,m,T);R=[o for o in rivals(x,m) if m['state'] in OPEN and (sees(x,o) or m['reviewer']==x.actor)]
    return dict(id=m['id'],versao=mark(m),assunto=m['subject'],texto=t['body']['text'] if t else '',tipo=m['kind_'],escopo=m['scope'],equipe=m['team'],situacao=s,origem=m['origin'],titular=person(x,m['holder']),autor=person(x,m['author']),revisor=person(x,m['reviewer']),classe=m['klass'],base=m['basis'],criada=m['created'],vence=t['expires'].isoformat() if t and t['expires'] else '',nota=m.get('note',''),
        contestacao=dict(quem=person(x,m['contest']['by']),motivo=m['contest']['why']) if m.get('contest') else None,conflitos=[dict(id=o['id'],assunto=o['subject'],texto=(T.get(o['id']) or {}).get('body',{}).get('text','apagada'),origem=o['origin']) for o in R],removidos=[str(k) for k in (m['removed'] or [])],
        pode=dict(comecar=m['state']=='Proposta' and m['reviewer']==x.actor and bool(t),decidir=m['state'] in OPEN and m['reviewer']==x.actor and bool(t),contestar=s=='Vigente' and sees(x,m),esquecer=m['state']!='Esquecida' and (m['holder']==x.actor or x.job=='Operações')),responde=m['kind_'] not in SHORT and m['scope']!='Pessoal' and m['state']!='Esquecida')
def opcoes(x):
    import responsaveis
    able=responsaveis.able(x.c,x.project,'Memórias');return dict(tipos=[dict(id=k,nome=k.capitalize()) for k in KINDS],escopos=[dict(id='Pessoal',nome='Pessoal',sobre='Só você vê'),dict(id='Equipe',nome='Equipe',sobre='Quem tem a sua função'),dict(id='Projeto',nome='Fábrica',sobre='Todos da fábrica')],fontes=FONTES,classes=[k for k in CLASSES if k!='Sensível'],pessoas=able,revisores=[p for p in able if p['id']!=x.actor],limites={k:LIMIT.get(k,525600) for k in KINDS},eu=x.actor,
        setores=[dict(id=str(r['id']),nome=r['name']) for r in x.c.execute("SELECT id,name FROM nodes WHERE kind='Setor' AND NOT archived ORDER BY name")])


OPS={k:globals()[k] for k in ('lista','ver','opcoes','assume','propose','review','conflict','contest','forget','recall','manual','manual_review','readers','manual_erase','regime','ask','reopen','settle')}
READS=('conflict','recall','lista','ver','opcoes')
