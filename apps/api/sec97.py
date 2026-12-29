"""Etapa 97 · referências de cofre, permissões com escopo, SBOM, relatórios defensivos, assinatura, privacidade e porta única de saída de dados.
Nada aqui explora vulnerabilidade nem emite parecer jurídico. Conteúdo bloqueado ou enviado nunca é gravado, só o hash."""
import datetime as dt,hashlib,hmac,importlib.metadata as md,json,re,time
import access,evo
from catalog import digest,require

AREA='Segurança e privacidade'
CLASSES=['Pública','Interna','Pessoal','Sensível'];SEV=['Crítica','Alta','Média','Baixa'];ACTIONS=['ler','executar','publicar','exportar'];ENVS=['simulation','staging','production']
PURPOSES=['modelo','avaliação','observabilidade','integração','armazenamento'];DUE={'Crítica':7,'Alta':30,'Média':90,'Baixa':180}
REPORTS={'código':['sarif'],'dependências':['npm','osv','trivy'],'imagem':['trivy']}
DENY_LICENSE=re.compile(r'\b(AGPL|SSPL|BUSL|Commons Clause)',re.I)
# Identificadores comuns. Os marcadores cadastrados completam a lista para dados fictícios de ensaio.
PATTERNS=[('email',r'[\w.+-]+@[\w-]+\.[\w.-]+'),('cpf',r'\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b'),('cnpj',r'\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}\b'),('cns',r'\b[1-9]\d{2} ?\d{4} ?\d{4} ?\d{4}\b'),('telefone',r'(?<!\d)(?:\+?55 ?)?\(?\d{2}\)? ?9?\d{4}[- ]?\d{4}(?!\d)'),('cartao',r'\b(?:\d{4}[ -]?){3}\d{4}\b'),('nascimento',r'(?i)nascid[oa] em \d{2}/\d{2}/\d{4}')]
day=lambda v,n='data':dt.date.fromisoformat(v) if isinstance(v,str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}',v) else require(False,422,n+': use AAAA-MM-DD')
today=lambda:evo.now()[:10]


# ---------- Minimização ----------
def regras(x):
    """(nome, padrão) de cada identificador pessoal, com os marcadores cadastrados."""
    return [('marcador',re.escape(m['value'])) for m in x.items('marcador',AREA).values() if m['active']]+PATTERNS
def minimize(x,text,pseudonym=False):
    """Remove segredos e identificadores. Pseudônimo usa chave do cofre, fora deste registro: continua sendo dado pessoal."""
    text=str(text);found={};key=None
    if pseudonym:
        import library
        key=library.secret(x.org,x.project,'pseudonimo97')
    rules=[('segredo',evo.SECRET.pattern)]+regras(x)
    for name,rx in rules:
        def sub(m):
            found[name]=found.get(name,0)+1
            return '['+name+(':'+hmac.new(key,m[0].lower().encode(),hashlib.sha256).hexdigest()[:10] if key and name!='segredo' else '')+']'
        text=re.sub(rx,sub,text)
    return text,found
def clean(x,value):
    """Aplica a minimização a cada texto de uma estrutura, inclusive chaves."""
    if isinstance(value,str):return minimize(x,value)[0]
    if isinstance(value,dict):return {clean(x,str(k)):clean(x,v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):return [clean(x,v) for v in value]
    return value
def marker(x):x.role('QA','Produto');return dict(id=x.save('marcador',dict(value=x.text('value',80,6),active=True),'cadastrar marcador fictício')['id'])


# ---------- Porta única de saída ----------
def vendor_ok(v,purpose,klass):
    if v['state']!='Aprovado':return 'Fornecedor sem aprovação vigente'
    if v['valid_until']<today():return 'Aprovação do fornecedor vencida'
    if purpose not in v['purposes']:return 'Finalidade não aprovada: '+purpose
    if CLASSES.index(klass)>CLASSES.index(v['max_class']):return f"Classe {klass} acima do aprovado ({v['max_class']})"
    return ''
def standing(x,destination,purpose,klass,needed=True):
    """Situação do fornecedor agora, para reavaliar envio que esperava. `needed`: destino externo exige cadastro."""
    v=next((v for v in x.items('fornecedor',AREA).values() if v['name'].casefold()==destination.casefold()),None)
    if not v:return 'Destino sem cadastro de fornecedor' if needed else ''
    return vendor_ok(v,purpose,klass) or term_ok(x,v,purpose)
def term_ok(x,v,purpose):
    """Termos e tratamento de dados revisados por pessoa, por finalidade e para esta versão do cadastro."""
    t=x.items('termo',AREA).get(digest([v['id'],purpose])[:20])
    if not t:return 'Termos sem revisão humana para: '+purpose
    if t['state']!='Aceito':return 'Termos recusados para: '+purpose
    if t['vendor_hash']!=v['hash'] or t['until']<today():return 'Revisão de termos vencida para: '+purpose
    return ''
def write_term(x,v,purpose,state,basis,until):return x.save('termo',dict(id=digest([v['id'],purpose])[:20],vendor=v['id'],name=v['name'],purpose=purpose,state=state,basis=basis,until=until,vendor_hash=v['hash'],reviewer=x.actor),'revisar termos',AREA)
def term(x):
    v=x.get('fornecedor',x.text('id',20));x.role('Produto');x.independent(v);p=x.pick('purpose',v['purposes']);until=day(x.args.get('until') or v['valid_until'],'validade').isoformat();require(until>today(),422,'A validade precisa ser futura');write_term(x,v,p,'Aceito' if x.pick('result',['aceitar','recusar'])=='aceitar' else 'Recusado',x.text('note',400,3),min(until,v['valid_until']))
def egress(x,destination,purpose,klass,payload,subject='',envio=None,interno=False):
    """Decide antes do envio e devolve o conteúdo já minimizado. Bloqueio traz alternativa local. Registra só hash e contagem.
    `envio` (destino, caminho, item) pede também o recibo do serviço de saída. Com `corpo`, a decisão vale para `payload` e o que sai é o corpo já montado para o provedor. `interno`: servidor de modelos do próprio Mac, sem fornecedor."""
    require(klass in CLASSES and purpose in PURPOSES,422);text=payload if isinstance(payload,str) else json.dumps(payload,ensure_ascii=False);out,found=minimize(x,text);personal=[k for k in found if k!='segredo'];real=klass
    # A classe declarada não pode ser menor que a evidência encontrada no próprio conteúdo.
    if personal and CLASSES.index(klass)<CLASSES.index('Pessoal'):real='Pessoal'
    v=next((v for v in x.items('fornecedor',AREA).values() if v['name']==destination),None);why='' if interno else 'Dado classificado como Sensível não sai deste computador' if envio and purpose=='modelo' and real=='Sensível' else 'Destino sem cadastro de fornecedor' if not v else vendor_ok(v,purpose,real) or term_ok(x,v,purpose)
    import gov116,fin112
    y=x.of(fin112.AREA);why=why or gov116.blocked(x.c,x.project,x.actor,vendor=destination,**{k:str(v) for k,v in (('agent',(envio or {}).get('agente')),('tool',(envio or {}).get('ferramenta'))) if v}) or fin112.room(y,fin112.chain(y,dict(conexao=(envio or {}).get('item'),agente=(envio or {}).get('agente')),purpose,destination),dict(money={},tokens=0,calls=0,seconds=0))[0]
    done=x.save('saida',dict(destination=destination,purpose=purpose,declared=klass,klass=real,decision='bloqueada' if why else 'permitida',reason=why,vendor=v and v['id'],policy=v and v.get('hash'),size=len((envio or {}).get('corpo') or out),hash=hashlib.sha256(envio['corpo']).hexdigest() if isinstance((envio or {}).get('corpo'),bytes) else digest((envio or {}).get('corpo') or out),removed=found,subject=digest(subject) if subject else ''),'decidir saída',AREA);pair=None
    if envio and not why:
        import cofre
        pair=cofre.ticket(x.c,x.org,envio,envio.get('corpo') or out,dict(Fornecedor=destination,Setor=x.job,Agente=envio.get('agente'),Ferramenta=envio.get('ferramenta'),Pedido=envio.get('pedido'),**{'Conexão':envio['item']}))
    return dict(ok=not why,motivo=why,conteudo=None if why else out,removidos=found,classe=real,alternativa='Modelo ou serviço local aprovado, sem saída de dados' if why else '',registro=done['id'],envio=pair)
def guard(c,org,project,actor,log,destination,purpose,klass,payload):
    """Para módulos anteriores. A negativa interrompe o envio."""
    r=egress(evo.Ctx(c,org,project,actor,AREA,{},0,log),destination,purpose,klass,payload);require(r['ok'],403,f"Saída bloqueada para {destination}: {r['motivo']}. {r['alternativa']}");return r
def try_egress(x):
    x.check('Executar');r=egress(x,x.text('destination',80,2),x.pick('purpose',PURPOSES),x.pick('class',CLASSES),x.text('payload',8000,1));return {k:v for k,v in r.items() if v not in (None,'')}|dict(efeito='Ensaio: nada foi enviado')
def vendor(x):
    x.check('Editar');name=x.text('name',80,2);old=next((v for v in x.items('fornecedor').values() if v['name']==name),{});until=day(x.args.get('valid_until'),'validade').isoformat();d=dict(old,name=name,purposes=x.many('purposes',PURPOSES),max_class=x.pick('max_class',CLASSES),terms=x.text('terms',300,3),training=x.pick('training',['não usa','usa']),retention=x.text('retention',120,2),suboperators=x.text('suboperators',400,2),region=x.text('region',80,2),safeguards=x.text('safeguards',600,5),valid_until=until,owner=x.text('owner',60,2),evidence=x.text('evidence',400,5),state='Em revisão',version=old.get('version',0)+1,author=x.actor)
    require(d['purposes'],422,'Informe ao menos uma finalidade');d['hash']=digest({k:d[k] for k in ('name','purposes','max_class','terms','training','retention','suboperators','region','safeguards','valid_until')});return dict(id=x.save('fornecedor',d,'propor fornecedor')['id'],estado='Em revisão')
ALONE='Você é a única pessoa ativa desta instância. A decisão fica registrada como exceção, sem segunda pessoa.'
def judge(x,v):
    """Quem pode decidir sobre o fornecedor e, com uma pessoa só na instância, a exceção que fica registrada."""
    if v['author']!=x.actor:return x.job=='Produto',''
    return (True,ALONE) if access.people.alone(x.c) else (False,'')
def vendor_decide(x):
    v=x.get('fornecedor',x.text('id',20));able,alone=judge(x,v)
    if not able:x.role('Produto');x.independent(v)
    require(v['state'] in ('Em revisão','Aprovado'),409);r=x.pick('result',['aprovar','recusar','revogar'])
    if r=='aprovar':
        require(v['state']=='Em revisão',409);require(v['valid_until']>today(),422,'A validade precisa ser futura');require(v['training']=='não usa' or CLASSES.index(v['max_class'])<CLASSES.index('Pessoal'),409,'Fornecedor que treina com os dados não recebe dado pessoal')
    x.save('fornecedor',dict(v,state=dict(aprovar='Aprovado',recusar='Recusado',revogar='Revogado')[r],decided=x.actor,note=x.text('note',400,3),excecao=alone),r+' fornecedor'+(' sem segunda pessoa' if alone else ''))
    # A aprovação registra, finalidade por finalidade, a revisão humana dos termos lidos.
    if r=='aprovar':
        for p in v['purposes']:write_term(x,v,p,'Aceito',x.text('note',400,3),v['valid_until'])


# ---------- Cofre por referência, certificados e acessos ----------
def secret(x):
    x.check('Editar');ref=x.text('ref',70,9);require(re.fullmatch('cofre:[a-z0-9/-]{3,60}',ref),422,'Informe a referência no formato cofre:nome, nunca o valor');old=x.items('segredo').get(ref,{});x.save('segredo',dict(old,id=ref,use=x.text('use',120,3),where=x.pick('env',ENVS),owner=x.text('owner',60,2),days=x.num('days',1,365,90),rotated=old.get('rotated') or today(),version=old.get('version',0)+1,state='Ativo'),'registrar referência')
def rotate(x):
    x.role('Operações');s=x.get('segredo',x.text('id',70));x.save('segredo',dict(s,rotated=today(),version=s['version']+1,evidence=x.text('evidence',300,5)),'registrar rotação')
def certificate(x):
    """Lê somente o certificado público. Chave privada é recusada pelo filtro de segredos."""
    from cryptography import x509
    raw=x.text('pem',12000,50);require('PRIVATE' not in raw,422,'Envie só o certificado público')
    try:c=x509.load_pem_x509_certificate(raw.encode())
    except ValueError:require(False,422,'Certificado inválido')
    return dict(id=x.save('certificado',dict(id=c.fingerprint(__import__('cryptography.hazmat.primitives.hashes',fromlist=['x']).SHA256()).hex()[:24],subject=c.subject.rfc4514_string()[:200],until=c.not_valid_after_utc.date().isoformat(),where=x.pick('env',ENVS),owner=x.text('owner',60,2)),'cadastrar certificado')['id'])
def grant(x):
    """Conta de serviço ou runner: ação, ambiente e recurso explícitos, com prazo."""
    x.check('Autorizar ferramenta');until=day(x.args.get('until'),'validade').isoformat();require(until>today() and (day(until)-day(today())).days<=180,422,'Prazo de até 180 dias');res=x.text('resource',80,2);require('*' not in res,422,'Informe um recurso, sem curinga');return dict(id=x.save('concessao',dict(account=x.text('account',60,3),where=x.pick('env',ENVS),action=x.pick('action',ACTIONS),resource=res,until=until,state='Ativa'),'conceder acesso')['id'])
def allowed(x,account,env,action,resource):
    g=[g for g in x.items('concessao',AREA).values() if g['account']==account and g.get('where')==env and g['action']==action and g['resource']==resource];ok=next((k for k in g if k['state']=='Ativa' and k['until']>=today()),None);why='' if ok else 'Conta revogada' if any(k['state']=='Revogada' for k in g) else 'Concessão vencida' if g else 'Sem concessão para esta combinação'
    x.save('acesso',dict(who=account,what=f'{action} {resource}',purpose=env,policy=ok and ok['id'],decision='permitido' if ok else 'negado',reason=why),'verificar acesso',AREA);return dict(ok=bool(ok),motivo=why)
def try_access(x):return allowed(x,x.text('account',60),x.pick('env',ENVS),x.pick('action',ACTIONS),x.text('resource',80))
def review(x):
    """Revisão periódica: cada concessão ativa recebe decisão de outra pessoa. O que não for confirmado é revogado."""
    x.role('Produto');keep=x.many('keep');active=[g for g in x.items('concessao').values() if g['state']=='Ativa'];require(all(g['author']!=x.actor for g in active if g['id'] in keep),403,'Não confirme acesso que você mesmo concedeu');gone=[]
    for g in active:
        if g['id'] in keep:x.save('concessao',dict(g,reviewed=evo.now(),reviewer=x.actor),'confirmar acesso')
        else:x.save('concessao',dict(g,state='Revogada',reviewer=x.actor),'revogar na revisão');gone.append(g['id'])
    x.save('revisao',dict(kept=keep,revoked=gone,note=x.text('note',300,3)),'revisar acessos');return dict(mantidos=len(keep),revogados=len(gone))


# ---------- SBOM, relatórios, exceções e assinatura ----------
def sbom(x):
    """CycloneDX 1.5. A lista do serviço vem dos metadados instalados; a do portal, do package-lock enviado."""
    src=x.pick('source',['API deste ambiente','package-lock']);comps=[];direct=set()
    if src=='package-lock':
        try:p=json.loads(x.args.get('content') or '')['packages']
        except (ValueError,KeyError,TypeError):require(False,422,'package-lock versão 2 ou 3 inválido')
        direct=set(p.get('',{}).get('dependencies',{}))|set(p.get('',{}).get('devDependencies',{}))
        for k,v in p.items():
            if k:n=k.split('node_modules/')[-1];comps.append(dict(n=n,v=v.get('version',''),l=str(v.get('license','')),d=n in direct and k.count('node_modules/')==1,purl=f"pkg:npm/{n.replace('@','%40')}@{v.get('version','')}",h=v.get('integrity','')))
    else:
        norm=lambda n:re.sub('[-_.]+','-',n).lower();dists={norm(d.metadata['Name']):d for d in md.distributions()};child={norm(re.split(r'[\s;<>=!~\[(]',r)[0]) for d in dists.values() for r in d.requires or [] if 'extra ==' not in r}
        for n,d in sorted(dists.items()):
            m=d.metadata;lic=m.get('License-Expression') or '; '.join(c.split(' :: ')[-1] for c in m.get_all('Classifier') or [] if c.startswith('License')) or (m.get('License') or '')[:60];comps.append(dict(n=n,v=d.version,l=lic,d=n not in child,purl=f'pkg:pypi/{n}@{d.version}',h=''))
    doc=dict(bomFormat='CycloneDX',specVersion='1.5',version=1,metadata=dict(timestamp=evo.now(),component=dict(type='application',name='forgeia-lab',version=x.args.get('version') or 'laboratório')),components=[dict({'type':'library','bom-ref':c['purl'],'name':c['n'],'version':c['v'],'purl':c['purl'],'properties':[dict(name='forgeia:direta',value=str(c['d']).lower())]},**({'licenses':[dict(license=dict(name=c['l']))]} if c['l'] else {})) for c in comps])
    bad=[c['n'] for c in comps if DENY_LICENSE.search(c['l'])];unknown=[c['n'] for c in comps if not c['l']];x.save('sbom',dict(source=src,components=len(comps),direct=sum(c['d'] for c in comps),hash=digest(doc['components']),denied=bad,unknown=unknown[:60]),'gerar SBOM');import base64
    return dict(name='sbom-cyclonedx.json',content=base64.b64encode(json.dumps(doc,ensure_ascii=False,indent=1).encode()).decode(),info=dict(componentes=len(comps),diretas=sum(c['d'] for c in comps),transitivas=sum(not c['d'] for c in comps),licencas_recusadas=bad or 'nenhuma',sem_licenca_declarada=len(unknown)))
def findings(fmt,t):
    lvl=lambda s:{'critical':'Crítica','high':'Alta','error':'Alta','medium':'Média','moderate':'Média','warning':'Média'}.get(str(s).lower(),'Baixa')
    try:
        d=json.loads(t)
        if fmt=='sarif':return [dict(id=r['ruleId'],component=r['locations'][0]['physicalLocation']['artifactLocation']['uri'],severity=lvl(r.get('level','warning'))) for k in d['runs'] for r in k['results']]
        if fmt=='npm':return [dict(id=str(n),component=n,severity=lvl(v['severity'])) for n,v in d['vulnerabilities'].items()]
        if fmt=='osv':return [dict(id=v['id'],component=p['package']['name'],severity=lvl((v.get('database_specific') or {}).get('severity','medium'))) for r in d['results'] for p in r['packages'] for v in p['vulnerabilities']]
        if fmt=='trivy':return [dict(id=v['VulnerabilityID'],component=v['PkgName'],severity=lvl(v['Severity'])) for r in d['Results'] for v in r.get('Vulnerabilities') or []]
    except (ValueError,KeyError,TypeError,AttributeError,IndexError):pass
    require(False,422,f'Relatório {fmt} fora do formato esperado')
def scan(x):
    x.role('QA','Operações','Engenharia');kind=x.pick('kind',list(REPORTS));dig=x.text('digest',80,71);require(re.fullmatch('sha256:[0-9a-f]{64}',dig),422,'Digest inválido')
    if x.args.get('unavailable') is True:x.save('relatorio',dict(type=kind,digest=dig,status='indisponível',findings=[],ts=time.time()),'relatório indisponível');return dict(situacao='indisponível: não equivale a aprovação')
    fmt=x.pick('format',REPORTS[kind]);require(len(x.args.get('content') or '')<=900000,413);f=findings(fmt,x.args.get('content') or '');r=x.save('relatorio',dict(type=kind,digest=dig,format=fmt,status='concluído',findings=[dict(i,owner=x.args.get('owner') or 'Engenharia',due=(dt.date.today()+dt.timedelta(DUE[i['severity']])).isoformat()) for i in f][:300],ts=time.time(),hash=digest(f)),'importar relatório');return dict(id=r['id'],achados={s:sum(i['severity']==s for i in f) for s in SEV})
def exception(x):x.check('Editar');until=day(x.args.get('until'),'validade').isoformat();require(until>today() and (day(until)-day(today())).days<=90,422,'Exceção de até 90 dias');return dict(id=x.save('excecao',dict(finding=x.text('finding',80,2),component=x.text('component',160,1),reason=x.text('reason',600,10),mitigation=x.text('mitigation',600,5),until=until,state='Pendente'),'pedir exceção')['id'])
def exception_decide(x):e=x.get('excecao',x.text('id',20));x.role('QA','Produto');x.independent(e);require(e['state']=='Pendente',409);x.save('excecao',dict(e,state='Aprovada' if x.pick('result',['aprovar','recusar'])=='aprovar' else 'Recusada',decided=x.actor),'decidir exceção')
def sign(x):
    """ECDSA P-256 com a chave de exportação do perfil (biblioteca cryptography)."""
    x.role('Operações');dig=x.text('digest',80,71);require(re.fullmatch('sha256:[0-9a-f]{64}',dig),422);x.save('assinatura',dict(digest=dig,env=evo.ENV,signature=evo.sign(dig.encode())),'assinar pacote',livre=('signature',));return dict(digest=dig,origem=evo.ENV)
def assess(x,dig,artifact=True):
    """Situação de segurança de um pacote. Ausência de relatório, relatório velho ou assinatura ruim bloqueiam."""
    why=[];rs=list(x.items('relatorio',AREA).values());exc=[e for e in x.items('excecao',AREA).values() if e['state']=='Aprovada']
    for kind in ('código','dependências')+(('imagem',) if artifact=='imagem' else ()):
        r=next((r for r in reversed(rs) if r['digest']==dig and r['type']==kind),None)
        if not r:why.append(f'Sem relatório de {kind}');continue
        if r['status']!='concluído':why.append(f'Relatório de {kind} indisponível');continue
        if r['ts']<time.time()-30*86400:why.append(f'Relatório de {kind} com mais de 30 dias')
        for f in r['findings']:
            e=[k for k in exc if k['finding']==f['id'] and k['component']==f['component']]
            if f['severity'] in ('Crítica','Alta') and not any(k['until']>=today() for k in e):why.append(f"{f['severity']}: {f['id']} em {f['component']}"+(' (exceção vencida)' if e else ''))
    s=[s for s in x.items('assinatura',AREA).values() if s['digest']==dig]
    if not s:why.append('Pacote sem assinatura')
    elif not evo.verify(dig.encode(),s[-1]['signature'],s[-1]['env']):why.append('Assinatura inválida')
    return not why,why
def check(x):ok,why=assess(x,x.text('digest',80,71),x.args.get('artifact') or True);return dict(situacao='Liberado pela segurança' if ok else 'Bloqueado',motivos=why or ['nenhum'])


# ---------- Privacidade ----------
def processing(x):
    x.check('Editar');i=x.args.get('id');old=x.get('tratamento',i) if i else {};x.save('tratamento',dict(old,purpose=x.text('purpose',200,5),categories=x.many('categories'),klass=x.pick('class',CLASSES),basis=x.text('basis',200,5),responsible=x.text('responsible',60,2),days=x.num('days',1,3650),place=x.text('place',120,2),operators=x.text('operators',300,2),recipients=x.text('recipients',300,2),transfer=x.text('transfer',300,2),review=day(x.args.get('review'),'próxima revisão').isoformat(),version=old.get('version',0)+1),'registrar tratamento')
RIGHTS=['acesso','correção','eliminação','restrição']
def subject(x):
    """O titular é guardado como pseudônimo. O atendimento e a eventual retenção são decisões humanas."""
    x.check('Editar');p,_=minimize(x,x.text('subject',120,3),True);ref=p if p.startswith('[') else '[titular:'+digest([x.project,x.args['subject'].strip().lower()])[:10]+']';return dict(id=x.save('titular',dict(subject=ref,right=x.pick('right',RIGHTS),due=(dt.date.today()+dt.timedelta(15)).isoformat(),state='Em análise',description=minimize(x,x.text('description',600,3))[0]),'abrir solicitação de titular')['id'],titular=ref)
def subject_decide(x):
    s=x.get('titular',x.text('id',20));x.role('Produto');x.independent(s);require(s['state']=='Em análise',409);r=x.pick('result',['atender','atender em parte','manter por retenção']);basis=x.args.get('basis') or '';require(r=='atender' or len(basis)>=10,422,'Informe o fundamento da retenção');x.save('titular',dict(s,state='Concluída',result=r,basis=basis,evidence=x.text('evidence',600,5),decided=x.actor),'decidir solicitação de titular')


def view(x):
    F=evo.field;now_=today();soon=lambda d,n:(day(d)-day(now_)).days<=n;V=evo.novos(x.items("fornecedor").values());G=evo.novos(x.items("concessao").values());alerts=[]
    alerts+=[f"Certificado {c['subject']} vence em {(day(c['until'])-day(now_)).days} dia(s)" for c in x.items('certificado').values() if soon(c['until'],30)];alerts+=[f"Rotação vencida: {s['id']}" for s in x.items('segredo').values() if (day(now_)-day(s['rotated'])).days>s['days']];alerts+=[f"Fornecedor {v['name']} vence em {v['valid_until']}" for v in V if v['state']=='Aprovado' and soon(v['valid_until'],30)];alerts+=[f"Revisão de tratamento vencida: {t['purpose']}" for t in x.items('tratamento').values() if t['review']<now_];alerts+=[f"Solicitação de titular {s['id']} vence em {s['due']}" for s in x.items('titular').values() if s['state']=='Em análise' and soon(s['due'],5)]
    return dict(title=AREA,intro='Toda saída de dados passa por uma única decisão. Sem fornecedor aprovado, o envio é bloqueado.',sections=[
        evo.section('Alertas',table=evo.table(['Alerta'],[[a] for a in alerts])),
        evo.section('Fornecedores e saída de dados',forms=[evo.form('try_egress','Testar uma saída',F('destination','Destino'),F('purpose','Finalidade','text',PURPOSES),F('class','Classe declarada','text',CLASSES),F('payload','Conteúdo de teste fictício','textarea')),evo.form('vendor','Propor fornecedor',F('name','Nome do destino'),F('purposes','Finalidades','multi',PURPOSES),F('max_class','Classe máxima','text',CLASSES),F('terms','Termos e versão'),F('training','Uso para treinamento','text',['não usa','usa']),F('retention','Retenção'),F('suboperators','Suboperadores'),F('region','Região'),F('safeguards','Salvaguardas','textarea'),F('valid_until','Validade','date'),F('owner','Responsável'),F('evidence','Evidência da revisão','textarea'))],
            cards=[evo.card(v['name'],f"Finalidades: {', '.join(v['purposes'])} · até {v['max_class']}",f"Região {v['region']} · retenção {v['retention']} · treinamento: {v['training']}",'Salvaguardas: '+v['safeguards'],f"Válido até {v['valid_until']}",badge='Vencido' if v['state']=='Aprovado' and v['valid_until']<now_ else v['state'],key=v['id'],forms=[evo.form('vendor_decide','Decidir',F('result','Decisão','text',['aprovar','recusar'] if v['state']=='Em revisão' else ['revogar']),F('note','Motivo'),extra=dict(id=v['id']))] +[evo.form('term','Revisar termos por finalidade',F('purpose','Finalidade','text',v['purposes'],v['purposes'][0]),F('result','Decisão','text',['aceitar','recusar'],'aceitar'),F('until','Validade','date',value=v['valid_until']),F('note','O que foi lido e concluído'),extra=dict(id=v['id']))]*(v['state']=='Aprovado' and v['author']!=x.actor) if judge(x,v)[0] and v['state'] in ('Em revisão','Aprovado') else [],table=evo.table(['Finalidade','Termos','Até','Quem leu'],[[t['purpose'],'vencida' if t['vendor_hash']!=v['hash'] else t['state'],t['until'],t['reviewer']] for t in x.items('termo').values() if t['vendor']==v['id']])) for v in V],
            table=evo.table(['Quando','Destino','Finalidade','Classe','Decisão','Motivo','Removidos'],[[evo.hora(s['at']),s['destination'],s['purpose'],s['klass'],s['decision'],s['reason'],', '.join(f'{k} {n}' for k,n in s['removed'].items())] for s in list(x.items('saida').values())[-500:][::-1]])),
        evo.section('Código, dependências e pacotes',open=False,forms=[evo.form('sbom','Gerar SBOM',F('source','Origem','text',['API deste ambiente','package-lock'],'API deste ambiente'),F('content','package-lock.json','textfile',optional=True)),evo.form('scan','Importar relatório defensivo',F('kind','Tipo','text',list(REPORTS)),F('format','Formato','text',['sarif','npm','osv','trivy'],optional=True),F('digest','Digest do pacote'),F('unavailable','Ferramenta indisponível','checkbox'),F('content','Relatório','textfile',optional=True)),evo.form('check','Conferir pacote',F('digest','Digest')),*([evo.form('sign','Assinar pacote',F('digest','Digest'))] if x.job=='Operações' else []),evo.form('exception','Pedir exceção',F('finding','Achado'),F('component','Componente'),F('reason','Motivo','textarea'),F('mitigation','Mitigação','textarea'),F('until','Validade','date'))],
            cards=[evo.card(e['finding']+' · '+e['component'],e['reason'],'Mitigação: '+e['mitigation'],'Até '+e['until'],badge='Vencida' if e['until']<now_ else e['state'],key=e['id'],forms=[evo.form('exception_decide','Decidir exceção',F('result','Decisão','text',['aprovar','recusar']),extra=dict(id=e['id']))] if e['state']=='Pendente' and x.job in ('QA','Produto') and e['author']!=x.actor else []) for e in evo.novos(x.items('excecao').values())]),
        evo.section('Acessos, referências e certificados',open=False,forms=[evo.form('grant','Conceder acesso de serviço',F('account','Conta'),F('env','Ambiente','text',ENVS,evo.ENV),F('action','Ação','text',ACTIONS),F('resource','Recurso'),F('until','Validade','date')),evo.form('try_access','Verificar acesso',F('account','Conta'),F('env','Ambiente','text',ENVS,evo.ENV),F('action','Ação','text',ACTIONS),F('resource','Recurso')),*([evo.form('review','Revisar acessos',F('keep','Manter','multi',[dict(id=g['id'],name=f"{g['account']} · {g['action']} {g['resource']} · {g.get('where','não informado')}") for g in G if g['state']=='Ativa']),F('note','Observação'),confirm=True)] if x.job=='Produto' else []),evo.form('secret','Registrar referência de segredo',F('ref','Referência',value='cofre:'),F('use','Uso'),F('env','Ambiente','text',ENVS,evo.ENV),F('owner','Responsável'),F('days','Rotação em dias','number',value=90)),evo.form('certificate','Cadastrar certificado',F('pem','Certificado público (PEM)','textarea'),F('env','Ambiente','text',ENVS,evo.ENV),F('owner','Responsável'))],
            table=evo.table(['Conta','Ação','Recurso','Ambiente','Até','Situação'],[[g['account'],g['action'],g['resource'],g.get('where','não informado'),g['until'],g['state']] for g in G])),
        evo.section('Privacidade e LGPD','Registro de apoio. A avaliação jurídica é de pessoa qualificada.',open=False,forms=[evo.form('processing','Registrar tratamento',F('purpose','Finalidade'),F('categories','Categorias, separadas por vírgula'),F('class','Classe','text',CLASSES),F('basis','Base legal informada pelo responsável'),F('responsible','Responsável'),F('days','Retenção em dias','number'),F('place','Local de tratamento'),F('operators','Operadores'),F('recipients','Destinatários'),F('transfer','Transferência internacional'),F('review','Próxima revisão','date')),evo.form('subject','Abrir solicitação de titular',F('subject','Identificador do titular (guardado como pseudônimo)'),F('right','Direito','text',RIGHTS),F('description','Descrição','textarea'))],
            cards=[evo.card(s['subject'],s['description'],f"{s['right']} · prazo {s['due']}",s.get('result') and s['result']+' · '+s['basis'],badge=s['state'],key=s['id'],forms=[evo.form('subject_decide','Decidir',F('result','Resultado','text',['atender','atender em parte','manter por retenção']),F('basis','Fundamento da retenção',optional=True),F('evidence','Evidência'),extra=dict(id=s['id']))] if s['state']=='Em análise' and x.job=='Produto' and s['author']!=x.actor else []) for s in evo.novos(x.items('titular').values())],
            table=evo.table(['Finalidade','Categorias','Classe','Base legal','Responsável','Retenção','Transferência','Revisão'],[[t['purpose'],', '.join(t['categories']),t['klass'],t['basis'],t['responsible'],f"{t['days']} dias",t['transfer'],t['review']] for t in x.items('tratamento').values()])),
        evo.section('Quem acessou',open=False,table=evo.table(['Quando','Quem','O quê','Ambiente','Decisão','Política'],[[evo.hora(a['at']),a['who'],a['what'],a['purpose'],a['decision'],a['policy'] or a['reason']] for a in list(x.items('acesso').values())[-500:][::-1]]))])


OPS={k:globals()[k] for k in ('try_egress','vendor','vendor_decide','term','marker','secret','rotate','certificate','grant','try_access','review','sbom','scan','exception','exception_decide','sign','check','processing','subject','subject_decide')}
READS=('check',)
