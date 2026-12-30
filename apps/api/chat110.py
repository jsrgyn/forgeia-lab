"""Etapa 110 · conversas entre pessoas e agentes, com escopo, limite, prazo e prevenção de ciclo.
Mensagem nunca vale como aprovação: decisão formal é um registro separado, feito por pessoa com função para isso."""
import base64,re,time
from collections import Counter
from types import SimpleNamespace
import evo,mem107,obs103,sec97,motor103 as motor
from catalog import digest,require

AREA='Conversas';KINDS=['Setor','Demanda','Reunião','Direta'];SKILLS=['analisar','propor','validar'];HOPS=4;FILES={'md','txt','csv','json','log'};MENTION=re.compile(r'(?<![\w.])@([A-Za-zÀ-ÿ][\wÀ-ÿ-]{1,29})')
people=lambda x:[p for p in evo.access.jobs(x.project) if p!='Agente'];fold=str.casefold


# ---------- Sala ----------
def room(x,ident=None,write=False):
    r=x.get('sala',ident or x.text('room',20),AREA);require(x.actor in r['people'],404,'Sala indisponível');require(not write or r['state']=='Aberta',409,'Sala encerrada');return r
def create(x):
    x.check('Editar');k=x.pick('kind',KINDS);P=x.many('people',people(x));sector=str(x.args.get('sector') or '')
    if k=='Setor':require(sector in evo.access.jobs(x.project).values() and sector!='Agente',422,'Escolha o setor');P+=[p for p,j in evo.access.jobs(x.project).items() if j==sector]
    d=str(x.args.get('demand') or '').strip()
    if k=='Demanda' or d:require(d in evo.backlog.history(x.c),422,'Demanda inexistente neste projeto')
    r=x.save('sala',dict(name=x.text('name',80,3),kind_=k,sector=sector,demand=d,people=sorted({x.actor,*P}),agents={},owner=x.actor,agenda=[l.strip()[:200] for l in str(x.args.get('agenda') or '').splitlines() if l.strip()][:20],max_messages=x.num('max_messages',2,500,200),max_calls=x.num('max_calls',0,200,40),budget=x.num('budget',0,1000,None,float) if x.args.get('budget') is not None else None,days=x.num('days',1,365,90),state='Aberta'),'abrir sala');require(k!='Reunião' or r['agenda'],422,'Reunião exige pauta');return dict(id=r['id'],pessoas=r['people'])
def invite(x):
    r=room(x,write=True);require(x.actor==r['owner'],403,'Só quem responde pela sala convida');x.save('sala',dict(r,people=sorted({*r['people'],*x.many('people',people(x))})),'convidar')
def leave(x):
    r=room(x,write=True);p=x.pick('person',r['people']);require(x.actor in (p,r['owner']) and p!=r['owner'],403,'Transfira a sala antes de sair');x.save('sala',dict(r,people=[k for k in r['people'] if k!=p]),'retirar pessoa')
def transfer(x):
    r=room(x,write=True);require(x.actor==r['owner'],403,'Só quem responde pela sala transfere');to=x.pick('to',r['people']);require(to!=x.actor,422);x.save('sala',dict(r,owner=to),'transferir responsabilidade');say(x,r,'sistema',f"{x.actor} transferiu a sala para {to}: {x.text('note',300,3)}")
def agent(x):
    """Convoca especialista. O agente não ganha acesso: lê só o que todas as pessoas da sala podem ler."""
    import personas88,roster
    r=room(x,write=True);require(x.actor==r['owner'],403,'Só quem responde pela sala convoca');h=x.text('handle',30,2);require(re.fullmatch(r'[A-Za-zÀ-ÿ][\wÀ-ÿ-]+',h),422,'Nome sem espaços');require(fold(h) not in {fold(p) for p in people(x)},409,'Já existe pessoa com este nome')
    a=str(x.args.get('persona') or '');require(not a or a in personas88.personas(x),422,'Persona não instalada');require(h not in r['agents'] or r['agents'][h]['agent']==str(x.args.get('agent') or ''),409,'Já há outro especialista com este apelido na sala. Use outro, como '+h+'-2');human=x.pick('human',r['people'],x.actor);F=x.many('forward');link=str(x.args.get('agent') or '')
    if link:k=roster.roster(x.c,x.org,x.project).get(link);require(k and k['status']=='Ativo',422,'Agente inativo ou inexistente')
    x.save('sala',dict(r,agents={**r['agents'],h:dict(persona=a,skills=x.many('skills',SKILLS) or ['analisar'],human=human,forward=F,agent=link)}),'convocar especialista')
def close(x):
    r=room(x,write=True);require(x.actor==r['owner'],403,'Só quem responde pela sala encerra');x.save('sala',dict(r,state='Encerrada'),'encerrar sala')


# ---------- Mensagens ----------
def log_of(x,r):return [m for m in x.items('mensagem',AREA).values() if m['room']==r['id']]
def texts(x,r):return {k['id']:k['body']['text'] for k in x.c.execute("SELECT id,body FROM conteudo107 WHERE org=%s AND project=%s AND env=%s AND kind='mensagem' AND ref=%s AND expires>clock_timestamp()",(x.org,x.project,evo.ENV,r['id'])).fetchall()}
def say(x,r,who,text,mentions=(),**k):
    m=x.save('mensagem',dict(room=r['id'],by=who,mentions=list(mentions),hash=digest(text),hop=k.pop('hop',0),**k),'registrar mensagem',AREA);mem107.put(x,m['id'],'mensagem',dict(text=text),r['id'],r['days']*1440);return m
def reads(r,x):
    """Menor leitura entre as pessoas da sala: a resposta do agente não revela a ninguém o que essa pessoa não leria."""
    jobs={evo.access.jobs(x.project)[p] for p in r['people']};least=min((obs103.clearance(SimpleNamespace(job=j)) for j in jobs),key=len);M=x.items('manual',mem107.AREA)
    D=[d for d in obs103.knowledge(x) if d.get('klass','Interna') in least]+[d for d in mem107.current(x) if jobs<=set(M[d['id'].split('@')[0]]['readers'])];return D,least
def spent(x,r):
    L=[m for m in log_of(x,r) if m.get('request')];return sum(m['calls'] for m in L),sum(m['cost'] or 0 for m in L)
def approved(x,r):
    """A última decisão formal da sala. Uma recusa posterior derruba a aprovação."""
    d=next((d for d in reversed(list(x.items('decisao',AREA).values())) if d['room']==r['id'] and d['formal']),None);return d if d and d['result']=='aprovada' else None
def turn(x,r,h,q,chain,out):
    a=r['agents'][h]
    def stop(why):out.append(dict(agente=h,situacao=why));say(x,r,'sistema',f'{h}: {why}',hop=len(chain))
    if h in chain:return stop('Ciclo de delegação evitado: '+' → '.join([*chain,h]))
    if len(chain)>=HOPS:return stop(f'Limite de {HOPS} passagens atingido')
    n,cost=spent(x,r)
    if n>=r['max_calls']:return stop('Limite de chamadas da sala atingido')
    if len(log_of(x,r))>=r['max_messages']-1:return stop('Limite de mensagens da sala atingido')
    cfg=motor.config()
    if r['budget'] is not None:
        t=obs103.price(x,motor.MODELS[cfg['model']]['provider'],cfg['model'],time.time())
        if not t or t['currency']!='BRL':return stop('Custo desconhecido com teto definido')
        if cost+(cfg['retrieval']['top']*300*t['input']+500*t['output'])/1e6>r['budget']:return stop('Teto de custo da sala atingido')
    ok=approved(x,r)
    if a['skills']==['propor'] and not ok:return stop('Aguarda aprovação formal da análise. Mensagem no chat não vale como aprovação')
    D,least=reads(r,x)
    if a.get('agent'):
        # Convocado por uma pessoa, ele responde. O que o lugar dele define pode calar ou estreitar a leitura.
        import escopos
        s=escopos.value(x.c,x.org,x.project,a['agent'],'autonomia')
        if s and s['valor']==escopos.AUTONOMY[0]:return stop('Só observa, por '+escopos.where(s['origem']))
        s=escopos.value(x.c,x.org,x.project,a['agent'],'classe')
        if s:least=[k for k in least if escopos.CLASSES.index(k)<=escopos.CLASSES.index(s['valor'])];D=[d for d in D if d.get('klass','Interna') in least]
    rec,res,_=obs103.ask(x,q,cfg,'chat',dict(demanda=r['demand'],agente=a.get('agent') or h,apelido=h,sessao=r['id']),docs=D,classes=least);t=res['text'] if res and not res['problems'] else 'Não consegui uma resposta com fonte. Encaminhe a '+a['human']+'.'
    if a['persona']:
        import personas88
        p=personas88.personas(x).get(a['persona']);f=p and p['profile']['state']=='Ativo' and personas88.answer(p,q);t+=' Orientação: '+'; '.join(f['achados'])+'.' if f and f['achados'] else ''
    kind='proposta' if 'propor' in a['skills'] and ok else '';m=say(x,r,h,t,a['forward'],hop=len(chain)+1,request=rec['id'],trace=rec['trace'],calls=max(1,rec['attempts']),cost=rec['usage']['custos'].get('BRL'),human=a['human'],answer=kind)
    out.append(dict(agente=h,situacao='abstenção' if res and res['abstained'] else 'respondeu',resposta=t))
    import fatos;fatos.registra(x.c,x.org,a.get('agent'),'Conversa','conversa-'+r['id'],'conversa','Conversando',de=a.get('agent'),para=r['agents'][chain[-1]].get('agent') if chain else x.actor,texto='Respondeu em uma sala',demanda=r['demand'] or None)
    if kind:p=x.save('proposta',dict(room=r['id'],message=m['id'],agent=h,human=a['human'],approval=ok['id'],state='Aguardando validação'),'propor alteração',AREA);out[-1]['proposta']=p['id']
    for f in a['forward']:
        if f in r['agents']:turn(x,r,f,q,[*chain,h],out)
        elif f in r['people']:x.save('aviso',dict(room=r['id'],to=f,message=m['id'],read=False),'avisar',AREA)
def post(x):
    """Grava uma vez por chave. Menção repetida na mesma mensagem aciona e avisa uma vez só."""
    r=room(x,write=True);x.check('Editar');t=x.text('text',3000,1);k=str(x.args.get('key') or '')[:60];old=k and next((m for m in log_of(x,r) if m.get('key')==digest([x.actor,k])),None)
    if old:return dict(mensagem=old['id'],situacao='Já registrada')
    require(len(log_of(x,r))<r['max_messages'],409,'Limite de mensagens da sala atingido');names={fold(n):n for n in [*r['people'],*r['agents']]};seen=dict.fromkeys(names.get(fold(m)) or '@'+m for m in MENTION.findall(t));unknown=[m[1:] for m in seen if m.startswith('@')];M=[m for m in seen if not m.startswith('@') and m!=x.actor];clean=sec97.minimize(x.of(sec97.AREA),t)[0]
    F=[];f=x.args.get('file')
    if f:
        n=str(x.args.get('file_name') or '')[:80];require('.' in n and n.rsplit('.',1)[1].casefold() in FILES,422,'Anexos: '+', '.join(sorted(FILES)))
        try:raw=base64.b64decode(f,validate=True);body=raw.decode('utf-8')
        except ValueError:require(False,422,'Anexo deve ser texto UTF-8')
        require(0<len(raw)<=200000,422,'Anexo de até 200 KB');evo.safe(body);i=evo.new();mem107.put(x,i,'anexo',dict(text=body),r['id'],r['days']*1440);F=[dict(id=i,name=n,size=len(raw),hash=digest(body))]
    m=say(x,r,x.actor,clean,M,key=digest([x.actor,k]) if k else '',files=F);out=[]
    for n in M:
        if n in r['people']:x.save('aviso',dict(room=r['id'],to=n,message=m['id'],read=False),'avisar')
    for n in M:
        if n in r['agents']:turn(x,r,n,re.sub(MENTION,'',clean).strip() or clean,[],out)
    return dict(mensagem=m['id'],avisados=[n for n in M if n in r['people']] or 'ninguém',respostas=out or 'nenhuma',sem_acesso_ou_inexistentes=unknown or 'nenhum')
def attachment(x):
    r=room(x);f=next((f for m in log_of(x,r) for f in m.get('files',[]) if f['id']==x.text('id',20)),None);require(f,404,'Anexo indisponível');b=mem107.body(x,f['id']);require(b,404,'Anexo vencido ou apagado');return dict(name=f['name'],content=base64.b64encode(b['text'].encode()).decode(),info=dict(tamanho=f['size'],hash=f['hash'][:16]))
def remove(x):
    """A pessoa apaga a própria mensagem. O registro fica sem o texto."""
    m=x.get('mensagem',x.text('id',20));r=room(x,m['room']);require(x.actor in (m['by'],r['owner']),403);mem107.erase(x,m['id']);[mem107.erase(x,f['id']) for f in m.get('files',[])];x.save('mensagem',dict(m,removed=x.actor,files=[]),'apagar mensagem')
def seen(x):
    for a in list(x.items('aviso').values()):
        if a['to']==x.actor and not a['read']:x.save('aviso',dict(a,read=True),'marcar lido')


# ---------- Decisões, revisão e reunião ----------
def decide(x):
    """Aprovação formal da análise. Fica fora do texto do chat e exige função diferente da autoria."""
    r=room(x,write=True);x.role('Engenharia','Operações','QA');x.save('decisao',dict(room=r['id'],topic=x.text('topic',200,3),result='aprovada' if x.pick('result',['aprovar','recusar'])=='aprovar' else 'recusada',note=evo.mask(x.text('note',400,3)),formal=True),'decidir formalmente')
def validate(x):
    p=x.get('proposta',x.text('id',20));r=room(x,p['room'],True);x.role('Produto','QA');require(p['state']=='Aguardando validação',409);d=x.get('decisao',p['approval']);require(x.actor not in (d['author'],p['human']),403,'Quem aprovou a análise ou responde pelo agente não valida');ok=x.pick('result',['validar','devolver'])=='validar'
    x.save('proposta',dict(p,state='Validada' if ok else 'Devolvida',by=x.actor,evidence=evo.mask(x.text('evidence',400,5))),'validar proposta');say(x,r,'sistema',f"{x.actor} {'validou' if ok else 'devolveu'} a proposta de {p['agent']}.");return dict(situacao=p['agent']+': '+('validada' if ok else 'devolvida'),proximo_passo='Siga a fila de demandas. Esta validação não libera código nem publicação')
def ask_help(x):
    r=room(x,write=True);x.save('ajuda',dict(room=r['id'],need=evo.mask(x.text('need',400,5)),skill=x.text('skill',80,2),state='Aberto',taker=''),'pedir ajuda')
def take(x):
    a=x.get('ajuda',x.text('id',20));room(x,a['room'],True);require(a['state']=='Aberto',409,'Outra pessoa já assumiu');x.independent(a,'Outra pessoa precisa assumir');x.save('ajuda',dict(a,state='Assumido',taker=x.actor),'assumir ajuda')
def options(x):
    r=room(x,write=True);O=[l.strip()[:200] for l in x.text('options',1500,3).splitlines() if l.strip()];require(2<=len(O)<=6,422,'De duas a seis alternativas, uma por linha');return dict(id=x.save('alternativa',dict(room=r['id'],question=x.text('question',200,5),options=O,votes={},state='Em discussão',chosen=None),'abrir alternativas')['id'])
def vote(x):
    a=x.get('alternativa',x.text('id',20));room(x,a['room'],True);require(a['state']=='Em discussão',409);x.save('alternativa',dict(a,votes={**a['votes'],x.actor:dict(option=x.num('option',1,len(a['options'])),why=evo.mask(x.text('why',300,3)))}),'opinar')
def choose(x):
    a=x.get('alternativa',x.text('id',20));r=room(x,a['room'],True);require(x.actor==r['owner'],403,'A escolha é de quem responde pela sala');require(a['state']=='Em discussão',409);n=x.num('option',1,len(a['options']));x.save('alternativa',dict(a,state='Escolhida',chosen=n),'escolher alternativa');x.save('decisao',dict(room=r['id'],topic=a['question'],result=a['options'][n-1],note=evo.mask(x.text('note',400,3)),formal=False),'registrar escolha')
def minutes(x):
    """A ata reúne pauta, decisões e pendências já registradas. Não resume conversa nem inventa consenso."""
    r=room(x);require(r['kind_']=='Reunião',409,'Só reunião gera ata');x.save('ata',dict(id='ata-'+r['id'],room=r['id'],agenda=r['agenda'],people=r['people'],decisions=[dict(assunto=d['topic'],resultado=d['result'],tipo='formal' if d['formal'] else 'escolha da sala',por=d['author']) for d in x.items('decisao').values() if d['room']==r['id']],open=[a['need'] for a in x.items('ajuda').values() if a['room']==r['id'] and a['state']=='Aberto'],messages=len(log_of(x,r)),notes=evo.mask(x.text('notes',2000,3)),state='Em revisão',by=x.actor),'gerar ata')
def minutes_ok(x):
    a=x.get('ata',x.text('id',30));room(x,a['room']);require(a['by']!=x.actor,403,'Outra pessoa confere a ata');require(a['state']=='Em revisão',409);x.save('ata',dict(a,state='Aprovada',approved=x.actor),'aprovar ata')
def levar(x):
    """Uma mensagem da sala vira trabalho de um setor. Só quem está na sala leva."""
    import percurso
    r=room(x);i=x.text('mensagem',20);m=next((m for m in log_of(x,r) if m['id']==i),None);t=texts(x,r).get(i);require(m and t,404,'Mensagem fora desta sala ou já apagada pelo prazo')
    return percurso.leva(x,'conversa',i,x.text('titulo',120,3),t,externo=m['by'] in r['agents'])


def view(x):
    import personas88,roster
    F=evo.field;mem107.expire(x);S=[r for r in x.items('sala').values() if x.actor in r['people']];cards=[];P=people(x);A=[a for a in x.items('aviso').values() if a['to']==x.actor and not a['read']];names={r['id']:r['name'] for r in S};bots=[dict(id=k,name=v['label']) for k,v in roster.roster(x.c,x.org,x.project).items() if v['status']=='Ativo'];per=[dict(id=k,name=v['name']) for k,v in personas88.personas(x).items() if v['profile']['state']=='Ativo']
    for r in sorted(S,key=lambda r:r['at'],reverse=True)[:500]:
        e=dict(room=r['id']);T=texts(x,r);L=log_of(x,r);n,c=spent(x,r);f=[];own=x.actor==r['owner'];acts=[]
        for m in L[-30:]:acts+=[evo.action('attachment','Baixar '+k['name'],room=r['id'],id=k['id']) for k in m.get('files',[])]
        if r['state']=='Aberta':
            f=[evo.form('post','Enviar mensagem',F('text','Mensagem. Use @nome para chamar','textarea'),F('file','Anexo de texto','file',optional=True),extra=e)]
            if x.job in ('Engenharia','Operações','QA'):f.append(evo.form('decide','Decidir formalmente',F('topic','Assunto'),F('result','Decisão','text',['aprovar','recusar']),F('note','Motivo'),extra=e))
            for p in x.items('proposta').values():
                if p['room']==r['id'] and p['state']=='Aguardando validação' and x.job in ('Produto','QA'):f.append(evo.form('validate','Validar proposta de '+p['agent'],F('result','Resultado','text',['validar','devolver']),F('evidence','Evidência da regressão'),extra=dict(id=p['id'])))
            f+=[evo.form('ask_help','Pedir ajuda',F('skill','Especialidade'),F('need','O que é preciso'),extra=e),evo.form('options','Discutir alternativas',F('question','Pergunta'),F('options','Uma por linha','textarea'),extra=e)]
            for a in x.items('ajuda').values():
                if a['room']==r['id'] and a['state']=='Aberto' and a['author']!=x.actor:acts.append(evo.action('take','Assumir: '+a['need'][:40],id=a['id']))
            for a in x.items('alternativa').values():
                if a['room']==r['id'] and a['state']=='Em discussão':
                    O=F('option','Alternativa','number',min=1,max=len(a['options']));f.append(evo.form('vote','Opinar: '+a['question'][:50],O,F('why','Motivo'),extra=dict(id=a['id'])))
                    if own:f.append(evo.form('choose','Escolher: '+a['question'][:50],O,F('note','Motivo'),extra=dict(id=a['id'])))
            if x.can('Editar') and (V:=[dict(id=m['id'],name=f"{m['by']}: {T[m['id']][:80]}") for m in L[-20:][::-1] if m['id'] in T and m['by']!='sistema' and len(T[m['id']].strip())>2]):f.append(evo.form('levar','Levar mensagem a um setor',F('mensagem','Mensagem','text',V),F('titulo','Nome do trabalho'),extra=e))
            if own:f+=[evo.form('agent','Convocar especialista',F('handle','Nome no chat'),F('persona','Persona','text',per,optional=True),F('agent','Agente do quadro','text',bots,optional=True),F('skills','Pode','multi',SKILLS,['analisar']),F('human','Responsável humano','text',r['people'],x.actor),F('forward','Repassa para, separado por vírgula',optional=True),extra=e),evo.form('invite','Convidar pessoas',F('people','Pessoas','multi',[p for p in P if p not in r['people']]),extra=e),evo.form('transfer','Transferir responsabilidade',F('to','Para','text',[p for p in r['people'] if p!=x.actor]),F('note','Motivo'),extra=e),evo.form('close','Encerrar sala',extra=e,confirm=True)]
        if r['kind_']=='Reunião':f.append(evo.form('minutes','Gerar ata',F('notes','Anotações de quem registra','textarea'),extra=e))
        a=x.items('ata').get('ata-'+r['id'])
        if a and a['state']=='Em revisão' and a['by']!=x.actor:acts.append(evo.action('minutes_ok','Aprovar ata',id=a['id']))
        opts=[f"{o['question']} ({o['state']}): "+'; '.join(f"{n}. {t}, {Counter(v['option'] for v in o['votes'].values())[n]} opinião(ões)" for n,t in enumerate(o['options'],1)) for o in x.items('alternativa').values() if o['room']==r['id']]
        cards.append(evo.card(r['name'],f"{r['kind_']}{' · '+r['demand'] if r['demand'] else ''} · responde {r['owner']} · pessoas: {', '.join(r['people'])}",r['agents'] and 'Agentes: '+'; '.join(f"{h} ({', '.join(a['skills'])}, com {a['human']})" for h,a in r['agents'].items()),f"Uso: {len(L)} de {r['max_messages']} mensagens, {n} de {r['max_calls']} chamadas"+(f", BRL {c:.4f} de {r['budget']}" if r['budget'] is not None else ''),r['agenda'] and 'Pauta: '+'; '.join(r['agenda']),*opts,a and f"Ata {a['state'].lower()}: {a['notes']} Decisões: "+('; '.join(f"{d['assunto']}: {d['resultado']} ({d['tipo']}, {d['por']})" for d in a['decisions']) or 'nenhuma'),badge=r['state'],key=r['id'],forms=f,actions=acts,widget=dict(name='Conversa',messages=[dict(id=m['id'],by=m['by'],kind='sistema' if m['by']=='sistema' else 'agente' if m['by'] in r['agents'] else 'pessoa',at=m['created'],text=T.get(m['id'],'Mensagem apagada ou fora do prazo'),mine=m['by']==x.actor or m['by']!='sistema' and own,gone=m['id'] not in T,note=(f"Responsável {m['human']}. Requisição {m['request']}" if m.get('request') else '')) for m in L[-30:]])))
    return dict(title=AREA,intro='O que se escreve aqui não aprova nada. Aprovações usam decisão formal ou a fila de demandas.',sections=[
        *([evo.section(f'Chamaram você · {len(A)}',cards=[evo.card(names.get(a['room'],'Sala encerrada para você'),evo.hora(a['at']),key=a['id']) for a in A[-500:][::-1]],forms=[evo.form('seen','Marcar como lidas')])] if A else []),
        evo.section(f'Salas · {len(S)}',cards=cards,forms=[evo.form('create','Abrir sala',F('name','Nome'),F('kind','Tipo','text',KINDS),F('sector','Setor','text',sorted(set(evo.access.jobs(x.project).values())-{'Agente'}),optional=True),F('demand','Demanda',optional=True),F('people','Pessoas','multi',[p for p in P if p!=x.actor]),F('agenda','Pauta, um item por linha','textarea'),F('max_messages','Limite de mensagens','number',value=200),F('max_calls','Limite de chamadas a modelos','number',value=40),F('budget','Teto em BRL','number',optional=True),F('days','Guardar por (dias)','number',value=90))]),
        evo.section('Histórico de decisões',open=False,table=evo.table(['Sala','Assunto','Resultado','Tipo','Por','Motivo','Quando'],[[names[d['room']],d['topic'],d['result'],'formal' if d['formal'] else 'escolha da sala',d['author'],d['note'],evo.hora(d['created'])] for d in x.items('decisao').values() if d['room'] in names]))])


OPS={k:globals()[k] for k in ('create','invite','leave','transfer','agent','close','post','attachment','remove','seen','decide','validate','ask_help','take','options','vote','choose','minutes','minutes_ok','levar')}
READS=('attachment',)
