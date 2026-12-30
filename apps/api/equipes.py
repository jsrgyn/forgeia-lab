"""Equipes de agentes: quem participa, o que cada um entrega e em que ordem. A tela e o arquivo YAML mostram o mesmo registro.
O agente mora no cadastro de agentes; a equipe só aponta para ele. Importar cria rascunho e nunca concede o que a pessoa não poderia conceder pela tela."""
import base64,difflib
import evo,formato,listas,roster
from catalog import digest,require

AREA='Equipes de agentes'
ESTADOS=('Rascunho','Ativa','Pausada','Encerrada')
# Campo do arquivo → campo do cadastro do agente.
DIRETO=dict(nome='name',nivel='level',cor='color',apresentacao='intro',papel='role',objetivo='goal',historia='backstory',responsabilidades='duties',instrucoes='instructions',limites='limits',autonomia='autonomy',aprovacoes='approvals',conhecimento='bases',documentos='docs',delega='delegates')
AJUSTES=('temperatura','saida','voltas','minutos','pedidos_minuto','gasto','memoria','idioma','formato_data','verboso')


# ---------- Referências desta fábrica ----------
def mundo(x):
    """O que um nome escrito no arquivo pode significar aqui."""
    if getattr(x,'_mundo',None):return x._mundo
    import connections,gov116,library,profiles83,profissoes,rag81,skills
    P=profiles83.state(x.c,x.project)['profile'].values();have=skills.records(x.c);T=[t for t in library.items(x.c).values() if t['tab']=='Ferramentas'];M=roster.modelos(x.c)
    x._mundo=dict(profissoes=profissoes.all_(x.c),personas={p['id']:p['name'] for p in P if p['type']=='Personalidade' and p['state']=='Ativo'},especialidades={p['id']:p['name'] for p in P if p['type']=='Especialização' and p['state']=='Ativo'},habilidades={k:s['name'] for k,s in have.items() if s['status']=='Ativa'},
        ferramentas={t['id']:t['name'] for t in T if t['status']=='Publicado'},modelos=M,conexoes=connections.records(x.c),bases={k for k,s in rag81.states(x.c,x.org,x.project).items() if s['active']},documentos=set(roster.readable(x.c)),acoes=set(gov116.ACTIONS),nomes={**{p['id']:p['name'] for p in P},**{k:s['name'] for k,s in have.items()},**{t['id']:t['name'] for t in T}})
    return x._mundo
def do_agente(x,r,apelido):
    """O agente como ele está no arquivo. Lugar, chefia e responsável são desta fábrica e não vão."""
    W=mundo(x);say=lambda i:W['nomes'].get(i,'fora de uso');a=dict(apelido=apelido,profissao=W['profissoes'].get(r['profession'],{}).get('nome',''),persona=say(r['persona']) if r['persona'] else '',especialidades=[say(i) for i in r['specialties']],habilidades=[say(i) for i in r['skill_ids']],ferramentas=[say(i) for i in r['tools']],**{k:r[v] for k,v in DIRETO.items()},**r['settings'])
    if m:=W['modelos'].get(r['engine']):a.update(conexao=W['conexoes'][m['connection']]['account'],modelo=m['model'])
    return {k:a[k] for k in formato.AGENTE if a.get(k) not in (None,'',[]) and formato.PADRAO_AGENTE.get(k)!=a.get(k)}
def do_cadastro(x,a,path,err):
    """Os campos do arquivo como o cadastro os guarda. O que não existe aqui é apontado na linha."""
    W=mundo(x);add=lambda k,t:err.append(((*path,k),t));f=listas.folded
    def um(k,pool,nome):
        hit=[i for i,n in pool.items() if a[k]==i or f(n)==f(a[k])]
        if len(hit)!=1:add(k,f"{nome} “{a[k]}” {'tem mais de um registro com este nome' if hit else 'não existe ou não está em uso nesta fábrica'}");return ''
        return hit[0]
    def muitos(k,pool,nome):
        out=[]
        for v in a.get(k,[]):
            hit=[i for i,n in pool.items() if v==i or f(n)==f(v)]
            if len(hit)==1:out.append(hit[0])
            else:add(k,f"{nome} “{v}” {'tem mais de um registro com este nome' if hit else 'não existe ou não está em uso nesta fábrica'}")
        return out
    a={**formato.PADRAO_AGENTE,**a};d={v:a.get(k,[] if v in ('approvals','bases','docs') else False if v=='delegates' else '') for k,v in DIRETO.items()}
    d['profession']=um('profissao',{k:p['nome'] for k,p in W['profissoes'].items() if p['ativa']},'a profissão') if a.get('profissao') else ''
    d['persona']=um('persona',W['personas'],'a persona') if a.get('persona') else '';d['specialties']=muitos('especialidades',W['especialidades'],'a especialidade');d['skill_ids']=muitos('habilidades',W['habilidades'],'a habilidade');d['tools']=muitos('ferramentas',W['ferramentas'],'a ferramenta')
    for k,pool,nome in (('conhecimento',W['bases'],'a base'),('documentos',W['documentos'],'o documento'),('aprovacoes',W['acoes'],'a ação')):
        for v in a.get(k,[]):
            if v not in pool:add(k,f'{nome} “{v}” não existe ou não está em uso nesta fábrica')
    d['engine']=''
    if a.get('modelo'):
        import motor
        hit=[(k,m) for k,m in W['modelos'].items() if m['model']==a['modelo'] and (not a.get('conexao') or f(W['conexoes'][m['connection']]['account'])==f(a['conexao']))]
        if not hit:add('modelo',f"o modelo “{a['modelo']}” não está liberado"+(f" na conexão “{a['conexao']}”" if a.get('conexao') else '')+' nesta fábrica')
        elif len({m['connection'] for _,m in hit})>1:add('conexao','mais de uma conexão tem este modelo. Diga o apelido dela')
        else:
            job=motor.trabalho(W['profissoes'].get(d['profession'],{}).get('funcao',''));d['engine']=next((k for k,m in hit if m['profile']==job),hit[0][0])
    d['settings']={k:a[k] for k in AJUSTES if a.get(k) is not None and a[k]!=formato.PADRAO_AGENTE.get(k)};return d


# ---------- Registro e arquivo ----------
def equipes(x):return x.items('equipe',AREA)
def pool(x):
    if not getattr(x,'_pool',None):x._pool=roster.roster(x.c,x.org,x.project)
    return x._pool
def monta(x,e):
    """A equipe inteira no formato do arquivo, com os agentes como estão no cadastro agora."""
    P=pool(x);gone=[a['apelido'] for a in e['agentes'] if a['id'] not in P];require(not gone,409,'Agente fora do seu alcance ou do cadastro: '+', '.join(gone))
    q=dict(e['spec'],versao=1,nome=e['nome'],agentes=[do_agente(x,roster.ahead(P[a['id']]),a['apelido']) for a in e['agentes']]);return {k:q[k] for k in formato.EQUIPE if k in q}
def arquivo(nome,text,**info):return dict(name=nome+'.yaml',content=base64.b64encode(text.encode()).decode(),info=dict(texto=text,**info))
def compara(x,q,lines,e=None,reusar=False):
    """O que o arquivo mudaria: (diferenças, plano). Referência que não existe aqui é recusada com a linha."""
    P=pool(x);old={a['apelido']:a['id'] for a in e['agentes']} if e else {};err=[];D=[];plan=[];say=lambda v:'Sim' if v is True else 'Não' if v is False else ', '.join(v) if isinstance(v,list) and all(isinstance(i,str) for i in v) else 'Vazio' if v in (None,'',[],{}) else str(v) if not isinstance(v,(dict,list)) else f'{len(v)} campo(s)'
    for i,a in enumerate(q['agentes']):
        key=old.get(a['apelido'])
        if not key and reusar:
            same=[r for r in P.values() if listas.folded(r['name'])==listas.folded(a['nome']) and r['status']!='Inativo']
            if len(same)>1:err.append((('agentes',i,'nome'),f"há mais de um agente chamado {a['nome']} nesta fábrica"))
            key=same[0]['id'] if len(same)==1 else None
        r=P.get(key) if key else None
        if key and not r:err.append((('agentes',i,'apelido'),'este agente está fora do seu alcance'));continue
        now=do_agente(x,roster.ahead(r),a['apelido']) if r else {};mudou=[k for k in formato.AGENTE if a.get(k)!=now.get(k)]
        # O que não mudou não é conferido de novo: escolha que saiu de uso depois não trava o resto.
        new=do_cadastro(x,{k:v for k,v in a.items() if k in mudou or k in ('nome','profissao')} if r else a,('agentes',i),err);campos={'profissao':'profession','persona':'persona','especialidades':'specialties','habilidades':'skill_ids','ferramentas':'tools','modelo':'engine','conexao':'engine',**DIRETO}
        given={campos[k]:new[campos[k]] for k in mudou if k in campos} if r else {k:v for k,v in new.items() if v not in ('',[],{})}
        if r and any(k in AJUSTES for k in mudou):given['settings']={k:v for k,v in {**roster.ahead(r)['settings'],**{k:a.get(k) for k in mudou if k in AJUSTES}}.items() if v is not None}
        if not r:D.append(dict(onde='Agente '+a['apelido'],campo='Agente novo',antes='',depois=a['nome']))
        else:D+=[dict(onde='Agente '+a['apelido'],campo=k,antes=say(now.get(k)),depois=say(a.get(k))) for k in mudou]
        plan.append((a['apelido'],r,given))
    if err:formato.recusa(sorted({(formato.linha(lines,p),t) for p,t in err}))
    atual=monta(x,e) if e else {}
    for k in old:
        if k not in [a['apelido'] for a in q['agentes']]:D.append(dict(onde='Agente '+k,campo='Sai da equipe',antes=P[old[k]]['name'] if old[k] in P else k,depois='O cadastro dele continua'))
    for k in formato.EQUIPE:
        if k in ('agentes','versao','tarefas'):continue
        if q.get(k)!=atual.get(k):D.append(dict(onde='Equipe',campo=k,antes=say(atual.get(k)),depois=say(q.get(k))))
    A,B=({t['apelido']:t for t in v.get('tarefas',[])} for v in (atual,q))
    for k in dict.fromkeys([*A,*B]):
        if k not in B:D.append(dict(onde='Tarefa '+k,campo='Sai da equipe',antes=A[k]['nome'],depois=''))
        elif k not in A:D.append(dict(onde='Tarefa '+k,campo='Tarefa nova',antes='',depois=B[k]['nome']))
        else:D+=[dict(onde='Tarefa '+k,campo=f,antes=say(A[k].get(f)),depois=say(B[k].get(f))) for f in formato.TAREFA if A[k].get(f)!=B[k].get(f)]
    if not D and [t['apelido'] for t in atual.get('tarefas',[])]!=[t['apelido'] for t in q.get('tarefas',[])]:D.append(dict(onde='Equipe',campo='Ordem das tarefas',antes=say(list(A)),depois=say(list(B))))
    return D,plan
def guarda(x,q,plan,e,como,**mais):
    """Grava agentes e equipe na mesma transação, pelas mesmas portas da tela. Agente em trabalho recebe a mudança como próxima versão."""
    ids=[]
    for ap,r,given in plan:
        if not r:ids.append(dict(apelido=ap,id=evo.delegate(x,roster.AREA,'create',given)['id']))
        else:
            if given:evo.delegate(x,roster.AREA,'edit',dict(given,id=r['id']))
            ids.append(dict(apelido=ap,id=r['id']))
    x._pool=x._mundo=None;spec={k:v for k,v in q.items() if k not in ('agentes','versao','nome')};v=(e or {}).get('version',0)+1
    # Mudou, volta a rascunho: quem está em uso continua com a versão ativa até alguém ativar a nova.
    out=dict(e or dict(ativa=None,estado='Rascunho',autor=x.actor),nome=q['nome'],spec=spec,agentes=ids,version=v,**mais);out['hash']=digest([spec,ids]);out['autor']=x.actor
    out['history']=((e or {}).get('history',[])+[dict(version=v,by=x.actor,at=evo.now(),spec=spec,agentes=ids,hash=out['hash'],como=como,texto=formato.texto(q))])[-30:]
    return x.save('equipe',out,como)
def atual(x):
    i=x.args.get('id')
    if not i:return None
    e=x.get('equipe',str(i));require('base' not in x.args or x.num('base',0,99999)==e['version'],409,f"A equipe está na versão {e['version']}. Atualize antes de salvar");return e


# ---------- Operações ----------
def conferir(x):
    """Mostra o que mudaria, sem gravar."""
    q,lines,notes=pede(x);e=atual(x);D,_=compara(x,q,lines,e,x.args.get('reusar') is True)
    return dict(diferencas=D,comentarios=notes,aviso=f'O arquivo tem {notes} comentário(s). Eles não são guardados: ficam só no seu arquivo.' if notes else '',igual=not D,texto=formato.texto(q))
def pede(x):
    d,lines,notes=formato.ler(x.args.get('yaml'));return formato.canonica(d,lines),lines,notes
def importar(x):
    x.check('Gerenciar modelo');q,lines,notes=pede(x);e=atual(x);D,plan=compara(x,q,lines,e,x.args.get('reusar') is True);require(D,409,'O arquivo é igual ao que já está gravado')
    require(not any(o['nome']==q['nome'] and (not e or o['id']!=e['id']) and o['estado']!='Encerrada' for o in equipes(x).values()),409,f"Já existe a equipe {q['nome']}. Abra essa equipe para mudar, ou troque o nome no arquivo")
    s=guarda(x,q,plan,e,'importar arquivo');return dict(id=s['id'],versao=s['version'],agentes_novos=sum(not r for _,r,_ in plan),situacao='Rascunho. Complete o cadastro dos agentes novos antes de ativar',comentarios_perdidos=notes)
def exportar(x):
    e=x.get('equipe',x.text('id',20));return arquivo(e['nome'],formato.texto(monta(x,e)),versao=e['version'])
def agente(x):
    """Um agente sozinho, no mesmo formato."""
    r=pool(x).get(x.text('id',60));require(r,404,'Agente indisponível');r=roster.ahead(r);k=formato.apelido(r['name']);return arquivo(k,formato.texto(formato.canonica(dict(versao=1,nome=k,agentes=[do_agente(x,r,k)]))),agente=r['name'])
def crew(x):
    text,fora=formato.do_crewai(x.args.get('agentes'),x.args.get('tarefas') or '',x.args.get('nome') or 'equipe-importada');return text,fora
def crewai(x):
    """Lê um projeto CrewAI e mostra a tradução. Não grava nem executa."""
    text,fora=crew(x);return dict(texto=text,nao_traduzido=fora,aviso=f'{len(fora)} ponto(s) não têm equivalente direto. Leia antes de gravar.' if fora else 'Tudo foi traduzido.')
def comparar(x):
    e=x.get('equipe',x.text('id',20));H={h['version']:h['texto'] for h in e['history']};a,b=x.num('de',1,99999),x.num('ate',1,99999);require(a in H and b in H,404,'Versão fora do histórico')
    return dict(diferenca='\n'.join(difflib.unified_diff(H[a].splitlines(),H[b].splitlines(),f'versão {a}',f'versão {b}',lineterm='')) or 'Sem diferença')
def criar(x):
    """Equipe montada pela tela, com agentes que já existem."""
    x.check('Gerenciar modelo');P=pool(x);ids=x.many('agentes',list(P),20);require(ids,422,'Escolha ao menos um agente');titulo=x.text('titulo',80,2);used=[];A=[]
    for i in ids:used.append(formato.apelido(P[i]['name'],used));A.append(do_agente(x,roster.ahead(P[i]),used[-1]))
    chefe=x.args.get('gerente') or '';nome=formato.apelido(titulo,[e['nome'] for e in equipes(x).values()])
    q=formato.canonica({k:v for k,v in dict(versao=1,nome=nome,titulo=titulo,objetivo=str(x.args.get('objetivo') or '')[:1000],processo='hierarquico' if chefe else 'sequencial',gerente=used[ids.index(chefe)] if chefe in ids else None,agentes=A).items() if v})
    require(not chefe or chefe in ids,422,'O gerente precisa ser um dos agentes da equipe')
    s=guarda(x,q,[(ap,P[i],{}) for ap,i in zip(used,ids)],None,'criar equipe');return dict(id=s['id'],equipe=titulo)



# ---------- Versões do mesmo agente ----------
RESPOSTA=dict(type='object',properties=dict(resposta=dict(type='string'),fontes=dict(type='array',items=dict(type='string')),sem_resposta=dict(type='boolean')),required=['resposta','fontes','sem_resposta'],additionalProperties=False)
def versoes(x):
    """Versões guardadas de um agente, da mais nova à mais antiga, e as comparações já feitas."""
    i=x.text('id',60);r=pool(x).get(i);require(r,404,'Agente indisponível')
    V=[v['v'] for v in x.c.execute("SELECT DISTINCT coalesce((info->'item'->>'version')::int,1) v FROM admin_log WHERE area=%s AND info->'item'->>'id'=%s ORDER BY v DESC LIMIT 50",(roster.AREA,i))] or [r['version']]
    return dict(versoes=V,atual=r['version'],proxima=bool(r['next']),provas=[{k:p[k] for k in ('id','at','modelo','casos','linhas')} for p in evo.novos(x.items('prova',AREA).values()) if p['agente']==i][:10])
def provar(x):
    """Duas versões do mesmo agente nos mesmos casos: acerto, custo e tempo lado a lado. Chama o modelo de cada versão, com o teto da conexão."""
    import aval105,escolha,motor
    x.check('Gerenciar modelo');r=pool(x).get(x.text('id',60));require(r,404,'Agente indisponível');a,b=x.num('de',1,99999),x.num('ate',1,99999);require(a!=b,422,'Escolha duas versões diferentes');n=x.num('casos',1,12,6);lados=[]
    for v in (a,b):
        old=roster.ahead(r) if r['next'] and v==r['version']+1 else roster.pinned(x.c,r,v);T,definidos=motor.escopos.execucao(x.c,x.org,x.project,r['id'],old)
        got=escolha.eleger(x,motor.trabalho(old['function']),'Interna',r['id'],fixo=old['engine'] if old['engine'] in roster.modelos(x.c) else '');require(got['modelo'],409,f"Versão {v}: {got['motivo']}. A comparação precisa de um modelo liberado")
        texto='\n\n'.join(filter(None,[motor.REGRAS.format(idioma=motor.IDIOMA.get(T['idioma'],T['idioma']),selo='caso'),old['function']+'\n'+motor.descreve(old),motor.persona(x,T['persona'],old) if T['persona'] else '']))
        lados.append(dict(versao=v,instrucao=texto,modelo=got['modelo'],conexao=got['conexao'],teto=min(got['modelo']['output'],T['saida']),temperatura=T['temperatura'] if 'temperatura' in definidos and motor.connections.ficha(got['conexao'])['parametros']['temperatura']!='recusado' else None))
    cases=[c for c in aval105.SEED if not c['reserved']][:n];project,actor=x.project,x.actor;ident=r['id']
    def roda():
        from concurrent.futures import ThreadPoolExecutor
        from fastapi import HTTPException
        import chamada,conversa,fin112,protecao
        def um(par):
            l,c=par;docs=[d for d in c['docs'] if d['klass'] in ('Pública','Interna')];ask=protecao.bloco('caso','documento','\n'.join(f"Fonte: {d['id']}\n{d['text']}" for d in docs) or 'Nenhuma fonte.')+'\n\nPergunta: '+c['question']+'\nResponda só com as fontes. Em “fontes”, use o código de cada uma. Sem resposta nas fontes, marque sem_resposta.'
            p=conversa.Pedido(l['modelo']['model'],l['instrucao'],[dict(papel='pessoa',texto=ask)],esquema=RESPOSTA,teto=l['teto'],temperatura=l['temperatura'])
            try:z=chamada.chamar(project,actor,l['conexao']['id'],p,dict(agente=ident),'Interna','bancada')
            except (chamada.Recusa,chamada.Ocupado,conversa.Falha,HTTPException) as e:return dict(caso=c['id'],ok=False,falta='sem resposta: '+str(getattr(e,'detail',e))[:160],valor={},segundos=0)
            o=z['estruturado'];_,bad=aval105.score_case(c,dict(text=o['resposta'],claims=[dict(text=o['resposta'],sources=o['fontes'])] if o['fontes'] else [],passages=[dict(doc=d['id'],text=d['text']) for d in docs],abstained=o['sem_resposta']),None)
            # Quem escreve com as próprias palavras não copia o trecho: fidelidade literal não conta aqui.
            bad=[k for k in bad if k!='fidelidade'];return dict(caso=c['id'],ok=not bad,falta=', '.join(aval105.METRICS[k] for k in bad),valor=z['valor'],segundos=z['segundos'])
        with ThreadPoolExecutor(4) as t:out=list(t.map(um,[(l,c) for l in lados for c in cases]))
        L=[]
        for i,l in enumerate(lados):
            R=out[i*len(cases):(i+1)*len(cases)];total={}
            for z in R:fin112.add(total,z['valor'] or {})
            L.append(dict(versao=l['versao'],modelo=l['modelo']['model'],acertos=sum(z['ok'] for z in R),casos=len(R),custo='sem valor informado' if any(z['valor'] is None for z in R) else fin112.shown(total),segundos=round(sum(z['segundos'] for z in R)/len(R),2),erros=[f"{z['caso']}: {z['falta']}" for z in R if not z['ok']]))
        evo.within(project,actor,AREA,lambda y:y.save('prova',dict(agente=ident,modelo=' e '.join(dict.fromkeys(l['modelo'] for l in L)),casos=len(cases),linhas=L),'comparar versões'));return dict(_mostrar=dict(linhas=L))
    x.after.append(roda);return dict(casos=len(cases))


# ---------- Tela ----------
def view(x):
    F=evo.field;P=pool(x);E=evo.novos(equipes(x).values());cards=[];gerencia=x.can('Gerenciar modelo')
    for e in E:
        s=e['spec'];q=formato.texto(monta(x,e)) if all(a['id'] in P for a in e['agentes']) else ''
        b=dict(id=e['id'],base=e['version']);who=[f"{a['apelido']}: {P[a['id']]['label']}, {P[a['id']]['status'].lower()}" if a['id'] in P else f"{a['apelido']}: fora do seu alcance" for a in e['agentes']]
        cards.append(evo.card(s.get('titulo') or e['nome'],s.get('objetivo',''),f"Versão {e['version']}, por {evo.access.people.label(x.project,e['autor'])}",'Processo hierárquico, com gerente '+s['gerente'] if s.get('processo')=='hierarquico' else 'Processo em sequência',*who,f"{len(s.get('tarefas',[]))} tarefa(s)",*(['Não veio do projeto de origem: '+'; '.join(f"{f['campo']} ({f['motivo']})" for f in e['fora'])] if e.get('fora') else []),badge=e['estado'],key=e['id'],
            actions=[evo.action('exportar','Baixar arquivo',id=e['id'])] if q else [],
            forms=[evo.form('comparar','Comparar versões',F('de','De','number',value=max(1,e['version']-1)),F('ate','Até','number',value=e['version']),extra=dict(id=e['id']))] if e['version']>1 else [],
            **(dict(widget=dict(name='ArquivoEquipe',texto=q,extra=b,rotulo='Editar como arquivo')) if q and gerencia else {})))
    vivos=[dict(id=r['id'],name=r['label']) for r in P.values() if r['status']!='Inativo']
    novas=[evo.section('Montar uma equipe','Escolha agentes que já existem. As tarefas entram depois, na própria equipe.',open=not cards,forms=[evo.form('criar','Criar equipe',F('titulo','Nome da equipe'),F('objetivo','Objetivo','textarea',optional=True),F('agentes','Agentes','multi',vivos),F('gerente','Gerente','text',vivos,optional=True,help='Vazio: as tarefas correm em sequência, que é o recomendado. Com gerente, ele distribui o trabalho; custa mais e varia mais.'))] if vivos else [],**({} if vivos else dict(cards=[]))),
        evo.section('Trazer de um arquivo','Cole ou escolha o arquivo. Nada é gravado antes de você ver a diferença, e tudo entra como rascunho.',open=False,widget=dict(name='ArquivoEquipe',texto='',extra={},rotulo='Conferir arquivo de equipe')),
        evo.section('Trazer de um projeto CrewAI','Use os arquivos agents.yaml e tasks.yaml. O projeto não é executado.',open=False,widget=dict(name='ArquivoEquipe',texto='',extra={},rotulo='Conferir projeto CrewAI',crew=True))] if gerencia else []
    return dict(title=AREA,intro='Uma equipe reúne agentes e tarefas para entregar um resultado. Se um agente dá conta sozinho, prefira um agente: custa menos.',sections=[evo.section(f'Equipes · {len(cards)}',cards=cards),*novas])


OPS=dict(conferir=conferir,importar=importar,exportar=exportar,agente=agente,crewai=crewai,comparar=comparar,criar=criar,versoes=versoes,provar=provar)
READS=('conferir','exportar','agente','crewai','comparar','versoes')
