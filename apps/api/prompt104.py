"""Etapa 104 · prompts com variáveis tipadas, versões, revisão, comparação cega e promoção condicionada à avaliação da configuração exata.
O bloqueio está em `promote`, usado por tela, API, MCP e pipeline. Variável é dado: não muda permissão, ferramenta nem escopo."""
import difflib,hashlib,json,re,time
import evo,obs103,aval105,motor103 as motor
from catalog import digest,require

AREA='Engenharia de prompts';SCOPES=['Global','Projeto','Setor','Agente','Skill'];CHANNELS=['laboratório','homologação','produção'];TYPES=['texto','número','opção','sim ou não']
RESERVED=re.compile(r'(?i)^(permiss|papel|role|perfil|escopo|scope|ferramenta|tool|autoriza|classe|system|sistema)');VAR=re.compile(r'\{\{\s*([a-z][a-z0-9_]{0,30})\s*\}\}');FORMATS=['texto com fonte','JSON com fontes']


# ---------- Modelo do prompt ----------
def variables(raw,text):
    require(isinstance(raw,list) and len(raw)<=20,422,'Variáveis em lista');out={}
    for v in raw:
        require(isinstance(v,dict) and re.fullmatch('[a-z][a-z0-9_]{0,30}',str(v.get('name'))) and v.get('type') in TYPES,422,'Variável: nome simples e tipo válido');require(not RESERVED.match(v['name']),403,f"{v['name']}: variável não controla permissão, ferramenta nem escopo");require(v['type']!='opção' or isinstance(v.get('options'),list) and v['options'],422,'Informe as opções');out[v['name']]=dict(type=v['type'],required=v.get('required',True) is True,max=int(v.get('max',500)),options=v.get('options') or [])
    used=set(VAR.findall(text));require(used==set(out),422,'Texto e variáveis não coincidem: '+', '.join(sorted(used^set(out))));return out
def render(v,values):
    """Valores entram delimitados e não são interpretados como modelo nem como instrução."""
    require(isinstance(values,dict) and set(values)<=set(v['variables']),422,'Variável desconhecida: '+', '.join(sorted(set(values or {})-set(v['variables']))));clean={}
    for n,d in v['variables'].items():
        a=values.get(n)
        if a in (None,''):require(not d['required'],422,f'Informe {n}');clean[n]='';continue
        t=d['type'];ok=isinstance(a,str) and len(a)<=d['max'] if t=='texto' else type(a) in (int,float) if t=='número' else a in d['options'] if t=='opção' else type(a) is bool;require(ok,422,f'{n}: valor inválido para {t}');a={True:'sim',False:'não'}.get(a,a) if type(a) is bool else a;clean[n]=re.sub(r'[{}<>]','',str(a))
    return VAR.sub(lambda m:f'«{clean[m[1]]}»' if clean[m[1]] else '',v['text'])
def config(v):
    """A identidade do candidato é o texto do modelo, sem os valores das variáveis."""
    return motor.config(v['text'],v['model'],v['retrieval']['top'],v['retrieval']['minimum'],v['retrieval']['rerank'],v['prompt'],v['number'])
def output_ok(v,a):
    if v['format']=='JSON com fontes':
        try:d=json.loads(a['text']);return isinstance(d,dict) and set(d)=={'resposta','fontes'} and isinstance(d['resposta'],str) and bool(d['resposta']) and isinstance(d['fontes'],list) and (bool(d['fontes']) or a['abstained'])
        except ValueError:return False
    return a['abstained'] or all(c['sources'] for c in a['claims'])
def prompt(x):
    x.check('Editar');n=x.text('name',60,3);require(not any(p['name']==n for p in x.items('prompt').values()),409,'Nome já usado');s=x.pick('scope',SCOPES,'Projeto');require(s!='Global' or x.job=='Produto',403,'Escopo global é do Produto');return dict(id=x.save('prompt',dict(name=n,scope=s,agent=str(x.args.get('agent') or '')[:60],skill=str(x.args.get('skill') or '')[:60],stage=str(x.args.get('stage') or '')[:60],purpose=x.text('purpose',300,3),suite=x.text('suite',20)),'criar prompt')['id'])
def version(x):
    x.check('Editar');p=x.get('prompt',x.text('id',20));t=x.text('text',12000,10);evo.safe(t);V=[v for v in x.items('versao').values() if v['prompt']==p['id']];m=x.pick('model',list(motor.MODELS),'local-extrativo-g');compat=x.many('compatible',list(motor.MODELS)) or [m];require(m in compat,422,'O modelo precisa estar entre os compatíveis')
    size=motor.tokens(t);lim=motor.MODELS[m]['context'];require(size<=lim//2,422,f'Prompt de {size} tokens deixa pouco espaço: o modelo aceita {lim}')
    v=dict(prompt=p['id'],number=len(V)+1,text=t,variables=variables(x.args.get('variables') or [],t),examples=str(x.args.get('examples') or '')[:4000],model=m,compatible=compat,format=x.pick('format',FORMATS,FORMATS[0]),retrieval=dict(top=x.num('top',1,12,4),minimum=x.num('minimum',0,1,.34,float),rerank=x.args.get('rerank',True) is True),state='Em revisão',approval=None,revoked=False);v['hash']=identity(v);require(not any(o['hash']==v['hash'] for o in V),409,'Versão idêntica já existe');d=x.save('versao',v,'criar versão');return dict(id=d['id'],versao=d['number'],tokens=size)
def identity(v):return digest({k:v[k] for k in ('text','variables','examples','model','format','retrieval')})
def policy_hash(x,p):
    s=x.items('suite',aval105.AREA).get(p['suite']);return digest([p['suite'],s and s['revision'],aval105.EVALUATOR,s and s['limits'],s and s['margin']])
def approve(x):
    """A aprovação humana é necessária, mas não basta: a promoção confere a avaliação."""
    v=x.get('versao',x.text('id',20));x.role('Engenharia','QA','Produto');x.independent(v);require(v['state']=='Em revisão',409);ok=x.pick('result',['aprovar','devolver'])=='aprovar';x.save('versao',dict(v,state='Aprovada' if ok else 'Devolvida',approval=dict(by=x.actor,hash=v['hash'],policy=policy_hash(x,x.get('prompt',v['prompt'])),at=evo.now()) if ok else None,note=x.text('note',400,3)),'revisar versão')


# ---------- Promoção ----------
def gate(x,v,p):
    """Todas as condições no mesmo lugar. A lista vazia libera."""
    why=[]
    if v['revoked']:why.append('Versão revogada')
    if identity(v)!=v['hash']:why.append('Conteúdo alterado depois da versão')
    a=v['approval']
    if not a or a['hash']!=v['hash']:why.append('Falta aprovação independente')
    elif a['policy']!=policy_hash(x,p):why.append('A política ou a suíte mudou depois da aprovação')
    ok,m,r=aval105.cleared(x,config(v),p['suite'])
    if not ok:why.append(m)
    elif r['source']!='executado':why.append('Avaliação de provedor simulado não promove')
    return why,r
def channel(x,p,c):return x.items('canal',AREA).get(p+':'+c)
def promote(x):
    v=x.get('versao',x.text('id',20));p=x.get('prompt',v['prompt']);c=x.pick('channel',CHANNELS);x.check('Aprovar entrega') if c=='produção' else x.role('Operações','Produto','Engenharia');require(v['author']!=x.actor,403,'Quem escreveu não promove');why,r=gate(x,v,p);require(not why,409,'Promoção bloqueada: '+'; '.join(why));i=CHANNELS.index(c)
    if i:q=channel(x,p['id'],CHANNELS[i-1]);require(q and q['version']==v['id'],409,'Promova antes para '+CHANNELS[i-1])
    old=channel(x,p['id'],c);require(not old or old['version']!=v['id'],409,'Versão já está neste ambiente');x.save('canal',dict(id=p['id']+':'+c,prompt=p['id'],channel=c,version=v['id'],hash=v['hash'],config=motor.config_hash(config(v)),report=r['id'],previous=(old['previous']+[old['version']])[-10:] if old else []),'promover para '+c);return dict(ambiente=c,versao=v['number'],avaliacao=r['id'])
def rollback(x):
    c=x.get('canal',x.text('id',60));x.role('Operações','Produto');P=[k for k in c['previous'] if not x.get('versao',k)['revoked']];require(P,409,'Não há versão anterior utilizável');v=x.get('versao',P[-1]);x.save('canal',dict(c,version=v['id'],hash=v['hash'],config=motor.config_hash(config(v)),previous=c['previous'][:c['previous'].index(P[-1])],reason=x.text('note',400,3)),'voltar versão');return dict(versao=v['number'])
def revoke(x):
    """Revogação crítica alcança sessões abertas e volta os canais à versão anterior utilizável."""
    v=x.get('versao',x.text('id',20));x.role('Operações','Produto');x.save('versao',dict(v,revoked=True,reason=x.text('note',400,5)),'revogar versão');out=[]
    for c in list(x.items('canal').values()):
        if c['version']==v['id']:
            P=[k for k in c['previous'] if not x.get('versao',k)['revoked']]
            x.save('canal',dict(c,version=P[-1] if P else '',hash=x.get('versao',P[-1])['hash'] if P else '',previous=P[:-1]),'retirar versão revogada');out.append(c['channel']+(': voltou' if P else ': sem versão'))
    return dict(ambientes=out or 'nenhum')
def active(x,prompt_id,chan):
    c=channel(x,prompt_id,chan);v=c and x.items('versao',AREA).get(c['version']);require(v and not v['revoked'] and identity(v)==c['hash'],409,'Nenhuma versão liberada neste ambiente');return v
def session(x,prompt_id,key,chan='laboratório'):
    """Sessão aberta mantém a versão em que começou, salvo revogação crítica."""
    i=digest([prompt_id,key,chan])[:24];s=x.items('sessao',AREA).get(i);v=s and x.items('versao',AREA).get(s['version'])
    if v and not v['revoked']:return v,False
    n=active(x,prompt_id,chan);x.save('sessao',dict(id=i,prompt=prompt_id,version=n['id'],channel=chan),'fixar versão da sessão',AREA);return n,bool(s)
def use(x):
    """Executa a versão da sessão. Saída fora do contrato é recusada e registrada."""
    x.check('Usar conexão');p=x.get('prompt',x.text('id',20));v,moved=session(x,p['id'],x.actor+':'+x.text('session',60),x.pick('channel',CHANNELS,CHANNELS[0]));return dict(ask(x,p,v,x.args.get('values') or {},x.text('question',500,3)),trocou_por_revogacao=moved)
def ask(x,p,v,values,q,docs=None,classes=None):
    cfg=dict(config(v),prompt=render(v,values));r,a,_=obs103.ask(x,q,cfg,'ensaio',dict(agente=p['agent']),docs=docs,classes=classes);ok=bool(a) and output_ok(v,a);return dict(versao=v['number'],requisicao=r['id'],resposta=a['text'] if ok else 'Saída recusada: fora do formato exigido',valida=ok,ms=r['ms'],tokens=r['usage']['entrada']+r['usage']['saida'])


# ---------- Teste A/B e comparação cega ----------
def assign(test,unit):return 'AB'[int(hashlib.sha256(f"{test['id']}:{unit}".encode()).hexdigest()[:8],16)%2]
def ab(x):
    x.role('Engenharia','QA','Produto','Autoria');a,b=x.get('versao',x.text('a',20)),x.get('versao',x.text('b',20));p=x.get('prompt',a['prompt']);require(a['prompt']==b['prompt'] and a['id']!=b['id'],422,'Escolha duas versões do mesmo prompt');s=x.get('suite',p['suite'],aval105.AREA);C=[c for c in s['cases'] if not c['reserved']][:x.num('cases',2,30,8)];t=dict(id=evo.new(),prompt=p['id'],a=a['id'],b=b['id'],pairs=[],state='Aguardando avaliação');vals={k:{'texto':'cliente','número':1,'sim ou não':True}.get(d['type'],(d['options'] or [''])[0]) for k,d in a['variables'].items()}
    for c in C:
        R={};k=dict(docs=c['docs'],classes=['Pública','Interna'])
        for n,v in (('A',a),('B',b)):R[n]=ask(x,p,v,{i:j for i,j in vals.items() if i in v['variables']},c['question'],**k)
        # A ordem apresentada depende do teste e do caso; quem avalia não sabe a versão.
        flip=int(digest([t['id'],c['id']])[:8],16)%2;t['pairs'].append(dict(case=c['id'],question=c['question'],first='B' if flip else 'A',results=R,votes={}))
    x.save('teste',t,'criar teste A/B');return dict(id=t['id'],pares=len(t['pairs']))
def vote(x):
    t=x.get('teste',x.text('id',20));x.role('QA','Produto','Engenharia');P=next((p for p in t['pairs'] if p['case']==x.args.get('case')),None);require(P and t['state']=='Aguardando avaliação',409);require(x.actor not in P['votes'],409,'Você já avaliou este par');x.save('teste',dict(t,pairs=[dict(p,votes=dict(p['votes'],**{x.actor:x.pick('choice',['primeira','segunda','empate'])})) if p is P else p for p in t['pairs']]),'avaliar par')
def reveal(x):
    t=x.get('teste',x.text('id',20));x.role('QA','Produto','Engenharia');require(all(p['votes'] for p in t['pairs']),409,'Avalie todos os pares antes de ver as versões');W={'A':0,'B':0,'empate':0}
    for p in t['pairs']:
        for v in p['votes'].values():W['empate' if v=='empate' else p['first'] if v=='primeira' else 'AB'.replace(p['first'],'')]+=1
    x.save('teste',dict(t,state='Concluído'),'revelar teste');m=lambda n,k:round(sum(p['results'][n][k] for p in t['pairs'])/len(t['pairs']),2);return dict(preferencia=W,pares=len(t['pairs']),tokens_medios={n:m(n,'tokens') for n in 'AB'},ms_medios={n:m(n,'ms') for n in 'AB'},validas={n:f"{sum(p['results'][n]['valida'] for p in t['pairs'])}/{len(t['pairs'])}" for n in 'AB'},observacao='Preferência em amostra pequena; a promoção depende da avaliação da suíte')
def assignment(x):t=x.get('teste',x.text('id',20));return {u:assign(t,u) for u in x.many('units')}
def check(x):
    v=x.get('versao',x.text('id',20));p=x.get('prompt',v['prompt']);why,r=gate(x,v,p);st=channel(x,p['id'],'laboratório');base=st and x.get('versao',st['version']) if st and st['version'] else None;return dict(situacao='Liberada' if not why else 'Bloqueada',motivos=why or 'nenhum',versao_estavel=base['number'] if base else 'nenhuma',casos_com_falha=[dict(caso=c['case'],falha=', '.join(c['bad']),resposta=c['text']) for c in r['rows'] if not c['ok']] if r else 'sem avaliação',retorno='Voltar versão no ambiente')
def evaluate(x):
    v=x.get('versao',x.text('id',20));p=x.get('prompt',v['prompt']);s=x.get('suite',p['suite'],aval105.AREA);st=channel(x,p['id'],'laboratório');base=None
    if st and st['version'] and st['version']!=v['id']:
        r=x.items('relatorio',aval105.AREA).get(st.get('report',''));base=r['id'] if r and r['revision']==s['revision'] and r['reps']==1 else None
    return aval105.brief(aval105.run(x,config(v),s,base))
def diff(x):
    a,b=x.get('versao',x.text('a',20)),x.get('versao',x.text('b',20));require(a['prompt']==b['prompt'],409);return dict(texto=[l for l in difflib.unified_diff(a['text'].splitlines(),b['text'].splitlines(),f"v{a['number']}",f"v{b['number']}",lineterm='')] or 'igual',configuracao=[dict(campo=k,antes=str(a[k]),depois=str(b[k])) for k in ('model','format','retrieval','variables') if a[k]!=b[k]] or 'igual')


def view(x):
    F=evo.field;V=x.items('versao').values();S=[dict(id=s['id'],name=s['name']) for s in x.items('suite',aval105.AREA).values() if s['state']=='Aprovada'];P=[p for p in x.items('prompt').values()][-500:][::-1];M=list(motor.MODELS);n={v['id']:v['number'] for v in V}
    def card(p):
        mine=[v for v in V if v['prompt']==p['id']][-6:];opt=[dict(id=v['id'],name=f"v{v['number']} · {v['model']}") for v in mine];last=mine[-1] if mine else None;ch=[x.items('canal').get(p['id']+':'+c) for c in CHANNELS];fm=[evo.form('version','Nova versão',F('text','Texto','markdown',value=last['text'] if last else motor.config()['prompt'],max=12000,modelo='instrucao',rascunho='prompt:'+p['id']),F('variables','Variáveis em JSON','json',value=json.dumps([dict(d,name=k) for k,d in last['variables'].items()],ensure_ascii=False) if last else '[]'),F('model','Modelo','text',M,last['model'] if last else 'local-extrativo-g'),F('format','Saída','text',FORMATS,last['format'] if last else FORMATS[0]),F('top','Trechos enviados','number',value=4),F('examples','Exemplos','textarea',optional=True),extra=dict(id=p['id']))] if x.can('Editar') else []
        if len(mine)>1:fm+=[evo.form('diff','Comparar textos',F('a','Antes','text',opt),F('b','Depois','text',opt)),evo.form('ab','Criar teste cego',F('a','Versão A','text',opt),F('b','Versão B','text',opt),F('cases','Pares','number',value=8))]
        ap=[dict(id=v['id'],name=f"v{v['number']}") for v in mine if v['state']=='Em revisão' and v['author']!=x.actor]
        if ap and x.job in ('Engenharia','QA','Produto'):fm.append(evo.form('approve','Revisar versão',F('id','Versão','text',ap),F('result','Decisão','text',['aprovar','devolver']),F('note','Comentário')))
        if mine and x.job in ('QA','Engenharia','Autoria'):fm.append(evo.form('evaluate','Avaliar com a suíte',F('id','Versão','text',opt)))
        if mine:fm.append(evo.form('check','Ver por que está bloqueada',F('id','Versão','text',opt)))
        if mine and x.job in ('Operações','Produto','Engenharia'):fm.append(evo.form('promote','Promover',F('id','Versão','text',opt),F('channel','Ambiente','text',CHANNELS),confirm=True))
        if mine and x.job in ('Operações','Produto'):fm.append(evo.form('revoke','Revogar versão',F('id','Versão','text',opt),F('note','Motivo'),confirm=True))
        for c in ch:
            if c and c['previous'] and x.job in ('Operações','Produto'):fm.append(evo.form('rollback',f"Voltar versão em {c['channel']}",F('note','Motivo'),extra=dict(id=c['id'])))
        fm.append(evo.form('use','Experimentar',F('question','Pergunta'),F('values','Valores das variáveis em JSON','json',value='{}'),F('session','Sessão',value='ensaio'),extra=dict(id=p['id'])))
        return evo.card(p['name'],p['purpose'],' · '.join(k for k in (p['scope'],p['agent'],p['skill'],p['stage']) if k),'Ativo: '+(', '.join(f"{c['channel']} v{n[c['version']]}" for c in ch if c and c['version']) or 'nenhum ambiente'),key=p['id'],forms=fm,table=evo.table(['Versão','Modelo','Saída','Situação','Autoria'],[[v['number'],v['model'],v['format'],'Revogada' if v['revoked'] else v['state'],v['author']] for v in mine]))
    T=[t for t in x.items('teste').values()][-500:][::-1];tc=[]
    for t in T:
        todo=[p for p in t['pairs'] if x.actor not in p['votes']];p=todo[0] if todo and t['state']!='Concluído' and x.job in ('QA','Produto','Engenharia') else None;o=p and (p['first'],'AB'.replace(p['first'],''));tc.append(evo.card('Teste '+t['id'][:6],f"{sum(bool(q['votes']) for q in t['pairs'])} de {len(t['pairs'])} pares avaliados",p and 'Pergunta: '+p['question'],p and 'Primeira: '+p['results'][o[0]]['resposta'],p and 'Segunda: '+p['results'][o[1]]['resposta'],badge=t['state'],key=t['id'],forms=[evo.form('vote','Escolher resposta',F('choice','Melhor','text',['primeira','segunda','empate']),extra=dict(id=t['id'],case=p['case']))] if p else [],actions=[evo.action('reveal','Revelar versões',id=t['id'])] if x.job in ('QA','Produto','Engenharia') and all(q['votes'] for q in t['pairs']) else []))
    return dict(title=AREA,intro='Promover exige aprovação de outra pessoa e avaliação aprovada da mesma configuração.',sections=[evo.section('Prompts',cards=[card(p) for p in P],forms=[evo.form('prompt','Criar prompt',F('name','Nome'),F('purpose','Finalidade'),F('scope','Escopo','text',SCOPES,'Projeto'),F('suite','Suíte de avaliação','text',S),F('agent','Agente',optional=True),F('skill','Skill',optional=True),F('stage','Etapa',optional=True))] if x.can('Editar') else []),evo.section('Testes cegos','A versão de cada resposta fica oculta até todos os pares serem avaliados.',open=bool(T),cards=tc)])


OPS={k:globals()[k] for k in ('prompt','version','approve','promote','rollback','revoke','use','ab','vote','reveal','assignment','check','evaluate','diff')}
READS=('assignment','check','diff')
