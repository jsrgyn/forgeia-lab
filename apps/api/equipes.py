"""Equipes de agentes: quem participa, o que cada um entrega e em que ordem. A tela e o arquivo YAML mostram o mesmo registro.
O agente mora no cadastro de agentes; a equipe só aponta para ele. Importar cria rascunho e nunca concede o que a pessoa não poderia conceder pela tela."""
import base64,difflib
import colaborar,evo,formato,listas,modelos_equipe,partidas,roster,tarefa
from psycopg.types.json import Jsonb
from catalog import digest,require

AREA='Equipes de agentes'
ESTADOS=('Rascunho','Em avaliação','Ativa','Pausada','Encerrada')
# Campo do arquivo → campo do cadastro do agente.
DIRETO=dict(nome='name',nivel='level',cor='color',apresentacao='intro',papel='role',objetivo='goal',historia='backstory',responsabilidades='duties',instrucoes='instructions',limites='limits',autonomia='autonomy',aprovacoes='approvals',conhecimento='bases',documentos='docs',delega='delegates')
AJUSTES=('temperatura','saida','voltas','minutos','pedidos_minuto','gasto','memoria','idioma','formato_data','verboso')


# ---------- Referências desta fábrica ----------
def mundo(x):
    """O que um nome escrito no arquivo pode significar aqui."""
    if getattr(x,'_mundo',None):return x._mundo
    import connections,gov116,library,profiles83,profissoes,rag81,skills
    P=profiles83.state(x.c,x.project)['profile'].values();have=skills.records(x.c);T=[t for t in library.tools(x.c).values() if t['tab']=='Ferramentas'];M=roster.modelos(x.c)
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
    if e and e['estado']=='Em avaliação':mais=dict(estado='Rascunho',**mais)      # o teste valia para a versão anterior
    out=dict(e or dict(ativo=None,estado='Rascunho',autor=x.actor),nome=q['nome'],spec=spec,agentes=ids,version=v,**mais);out['hash']=digest([spec,ids]);out['autor']=x.actor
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
    s=guarda(x,q,[(ap,P[i],{}) for ap,i in zip(used,ids)],None,'criar equipe',**dono(x));return dict(id=s['id'],equipe=titulo)


# ---------- Dados, teste e uso ----------
ENTRADA={'texto':'texto','número':'numero','sim ou não':'sim_nao','data':'data'}
def setores(x):return [dict(id=str(n['id']),name=n['name']) for n in x.c.execute("SELECT id,name FROM nodes WHERE NOT archived AND kind='Setor' ORDER BY name")]
def pessoas(x):return [dict(id=p,name=evo.access.people.label(x.project,p)) for p in evo.access.jobs(x.project)]
def dono(x):
    """Setor e responsável humano. São da equipe nesta fábrica, e não do arquivo: outra fábrica tem outras pessoas."""
    out={}
    for k,L in (('setor',setores(x)),('responsavel',pessoas(x))):
        if k in x.args:
            v=str(x.args[k] or '');require(not v or v in [i['id'] for i in L],422,'Escolha o setor ou a pessoa da lista');out[k]=v
    return out
def le_entradas(texto,old=()):
    """Uma por linha: nome, tipo, descrição. O exemplo que já existia é mantido."""
    out=[];E={e['nome']:e for e in old}
    for n,l in enumerate(filter(str.strip,texto.split('\n')),1):
        p=[a.strip() for a in l.split(',',2)];nome=formato.apelido(p[0]).replace('-','_');tipo=listas.folded(p[1]) if len(p)>1 and p[1] else 'texto';livre=tipo.endswith(' opcional');tipo=tipo.removesuffix(' opcional').strip();t=next((v for k,v in ENTRADA.items() if listas.folded(k)==tipo),None);require(t,422,f'Entrada {n}: use texto, número, sim ou não ou data depois do nome')
        now={k:v for k,v in E.get(nome,{}).items() if k!='obrigatoria'}|(dict(obrigatoria=False) if livre else {});d={k:v for k,v in dict(now,nome=nome,tipo=t,descricao=p[2][:200] if len(p)>2 else now.get('descricao') or p[0][:200]).items() if v not in (None,'')}
        if t!=now.get('tipo','texto'):d.pop('exemplo',None)
        out.append(d)
    return out
def escreve_entradas(E):return '\n'.join(f"{e['nome']}, {next(k for k,v in ENTRADA.items() if v==e.get('tipo','texto'))}{' opcional' if e.get('obrigatoria') is False else ''}, {e.get('descricao') or e['nome']}" for e in E)
def ajustar(x):
    """Dados, entradas e limites da equipe pela tela. Setor e responsável mudam na hora; o resto é uma versão nova."""
    x.check('Gerenciar modelo');e=atual(x);require(e,404);q=monta(x,e);a=x.args;meta=dono(x);n=dict(q,titulo=x.text('titulo',80,2),objetivo=str(a.get('objetivo') or '')[:1000]);chefe=str(a.get('gerente') or '');n['processo']='hierarquico' if chefe else 'sequencial';n['gerente']=chefe;n['mensagens']=a['mensagens'] is True if 'mensagens' in a else q.get('mensagens',False)
    n['entradas']=le_entradas(str(a.get('entradas') or '')[:4000],q.get('entradas',[]));L=dict(q.get('limites',{}))
    for k,top,tipo in (('gasto',10**5,float),('minutos',10**5,int),('gasto_gerente',10**5,float)):
        if a.get(k) in (None,''):L.pop(k,None)
        else:L[k]=x.num(k,0 if tipo is float else 1,top,0,tipo)
    if not chefe:L.pop('gasto_gerente',None);L.pop('decisoes_gerente',None)
    n['limites']=L;n=formato.canonica({k:v for k,v in n.items() if v not in ('',[],{})})
    if n==formato.canonica({k:v for k,v in q.items() if v not in ('',[],{})}):
        require(any(e.get(k,'')!=v for k,v in meta.items()),409,'Nada mudou');s=x.save('equipe',dict(e,**meta),'mudar dados da equipe')
    else:P=pool(x);s=guarda(x,n,[(g['apelido'],P[g['id']],{}) for g in e['agentes']],e,'ajustar equipe',**meta)
    return dict(id=s['id'],versao=s['version'])
def testada(x,e):return x.c.execute("SELECT code FROM team_runs WHERE equipe=%s AND estado='Concluída' AND fixo->>'teste'='true' AND fixo->>'hash'=%s AND fixo->'feitio'=%s ORDER BY id DESC LIMIT 1",(e['id'],e['hash'],Jsonb(partidas.feitio(x,e)))).fetchone()
def ativar(x):
    """Põe em uso a versão testada. Quem já está trabalhando continua na versão com que começou."""
    x.check('Gerenciar modelo');e=atual(x);require(e,404);require(e['estado']!='Encerrada',409,'Esta equipe foi encerrada')
    import pacotes
    F=partidas.feitio(x,e);kit=pacotes.do_kit(x,e);ja=e.get('ativo') or {};require(ja.get('version')!=e['version'] or kit and ja.get('fixa')!=F,409,'Esta versão já está em uso');t=testada(x,e);require(t,409,'Faça um teste desta versão até o fim antes de ativar, com os agentes como estão agora');partidas.combina(x,e)
    pacotes.trava(x,e);s=x.save('equipe',dict(e,estado='Ativa',ativo={k:e[k] for k in ('version','spec','agentes','hash','nome')}|({'fixa':F} if kit else {})),'ativar equipe');return dict(id=s['id'],versao=s['version'],teste=t['code'],situacao='Em uso')
def situacao(x):
    x.check('Gerenciar modelo');e=atual(x);require(e,404);acao=x.pick('acao',('pausar','voltar','encerrar'));de,para=dict(pausar=('Ativa','Pausada'),voltar=('Pausada','Ativa'),encerrar=(e['estado'],'Encerrada'))[acao];require(e['estado']==de!=para,409,f"A equipe está em {e['estado'].lower()}")
    x.save('equipe',dict(e,estado=para),acao+' equipe');n=x.c.execute("SELECT count(*) n FROM team_runs WHERE equipe=%s AND estado IN ('Executando','Pausada')",(e['id'],)).fetchone()['n'];return dict(situacao=para,partidas_em_curso=f'{n} continuam até o fim' if n else 'Nenhuma')


# ---------- Tarefas pela tela ----------
TIPO={v:k for k,v in tarefa.NOME.items()};QUANDO={'Não precisa':'','Antes de começar':'antes','No meio do trabalho':'durante','Depois da entrega':'depois'};FAZ={'Aprovar':'aprovar','Corrigir':'corrigir','Escolher uma opção':'escolher','Responder uma pergunta':'responder'}
CALA={'Continua esperando':'esperar','Avisa de novo':'avisar','Abre para quem substitui':'substituto'};FALHAR={'Parar a equipe':'parar','Esperar uma pessoa':'pessoa','Continuar sem ela':'continuar'};FUNCOES=('Produto','Autoria','Engenharia','QA','Operações')
def da_tela(x,e):
    """A tarefa escrita na tela, no formato do arquivo. Campo vazio fica com o padrão."""
    a=x.args;q=monta(x,e);T=q.get('tarefas',[]);old=next((t for t in T if t['apelido']==a.get('tarefa')),None);say=lambda k,top:str(a.get(k) or '').strip()[:top];nome=x.text('nome',80,2);tipo=TIPO.get(a.get('tipo') or 'Texto');require(tipo,422,'Escolha o tipo da entrega');s=dict(tipo=tipo,itens=tarefa.le_itens(x.text('itens',6000,3)))
    if tipo in ('json','tabela'):s['campos']=tarefa.le_campos(say('campos',4000))
    if tipo=='arquivo':s['arquivo']=say('arquivo',80)
    t=dict(apelido=old['apelido'] if old else formato.apelido(nome,[t['apelido'] for t in T]),nome=nome,descricao=x.text('descricao',4000,10),saida=s,agente=say('agente',40) or 'gerente',depende=x.many('depende'),contexto=x.many('contexto'),ao_mesmo_tempo=a.get('ao_mesmo_tempo') is True,tentativas=x.num('tentativas',0,10,3),se_falhar=FALHAR.get(a.get('se_falhar') or 'Parar a equipe'))
    if v:=say('persona',120):t['persona']=v
    papel={p['agente']:p.get('papel') for p in ((old or {}).get('debate') or {}).get('participantes',[])}
    if P:=x.many('debate_com'):t['debate']=dict(participantes=[dict(agente=p,**({'papel':papel[p]} if papel.get(p) else {})) for p in P],opcoes=[o.strip() for o in say('posicoes',2000).split('\n') if o.strip()],rodadas=x.num('rodadas',1,5,3),criterio='todos' if a.get('criterio')=='Todos concordam' else 'maioria');s['tipo']='markdown';t['agente']=P[0]
    if v:=say('dividir',40):old_=(old or {}).get('dividir') or {};t['dividir']=dict(entrada=v,partes=x.num('partes',2,10,3),**({'agentes':old_['agentes']} if old_.get('agentes') else {}))
    if f:=x.many('ferramentas'):t['ferramentas']=f
    if f:=x.many('habilidades'):t['habilidades']=f
    for k,v in (('minutos',x.num('minutos',0,600,0)),('gasto',x.num('gasto',0,10**5,0,float))):
        if v:t[k]=v
    if quando:=QUANDO.get(a.get('quando') or 'Não precisa'):t['pessoa']={k:v for k,v in dict(quando=quando,faz=FAZ.get(a.get('faz') or 'Aprovar'),pergunta=say('pergunta',500),opcoes=[o.strip() for o in say('opcoes',800).split('\n') if o.strip()],funcao=say('funcao',40),horas=x.num('horas',1,720,48),sem_resposta=CALA.get(a.get('sem_resposta') or 'Continua esperando')).items() if v}
    fim=dict(aviso=a.get('aviso') is True,memoria=a.get('memoria') is True,ferramenta=say('ao_ferramenta',120))
    if any(fim.values()):t['ao_concluir']={k:v for k,v in fim.items() if v}
    q['tarefas']=[t if o is old else o for o in T] if old else [*T,t];return formato.canonica(q),t
def conferir_tarefa(x):
    """Mostra como cada item será conferido e acusa o critério vago, sem gravar."""
    e=x.get('equipe',x.text('id',20),AREA);_,t=da_tela(x,e);return dict(itens=[f"{i['texto']}: conferido por {tarefa.COMO[i['confere']]}"+(' '+i['agente'] if i.get('agente') else '') for i in tarefa.itens(t)],situacao='A tarefa pode ser gravada')
def salvar_tarefa(x):
    x.check('Gerenciar modelo');e=atual(x);require(e,404);q,t=da_tela(x,e);P=pool(x);s=guarda(x,q,[(a['apelido'],P[a['id']],{}) for a in e['agentes']],e,'gravar tarefa');return dict(id=s['id'],versao=s['version'],tarefa=t['nome'],itens=len(t['saida']['itens']))
def tirar_tarefa(x):
    x.check('Gerenciar modelo');e=atual(x);require(e,404);q=monta(x,e);k=x.text('tarefa',40);T=q.get('tarefas',[]);require(any(t['apelido']==k for t in T),404,'Esta tarefa não está na equipe');usa=[t['nome'] for t in T if k in partidas.antes(t)];require(not usa,409,'Outra tarefa espera esta: '+', '.join(usa))
    q['tarefas']=[t for t in T if t['apelido']!=k];P=pool(x);s=guarda(x,formato.canonica({a:b for a,b in q.items() if b!=[]}),[(a['apelido'],P[a['id']],{}) for a in e['agentes']],e,'tirar tarefa');return dict(id=s['id'],versao=s['version'])
def personas(x):
    """As personas da fábrica, lidas uma vez por pedido: a tela pergunta por elas em cada tarefa de cada equipe."""
    import profiles83
    if not hasattr(x,'_personas'):x._personas=profiles83.state(x.c,x.project)['profile']
    return x._personas
def campos(x,e,t=None):
    """Os campos de uma tarefa. O básico vem primeiro; o resto já tem um padrão que serve."""
    F=evo.field;P=pool(x);T=[k for k in e['spec'].get('tarefas',[]) if not t or k['apelido']!=t['apelido']];t=t or {};s=t.get('saida',{});h=t.get('pessoa',{});d=t.get('ao_concluir',{});rev=lambda M,v,padrao:next((k for k,i in M.items() if i==v),padrao);outras=[dict(id=k['apelido'],name=k['nome']) for k in T];W=mundo(x)['ferramentas'];mine=sorted({W[i] for a in e['agentes'] if a['id'] in P for i in P[a['id']]['tools'] if i in W})
    H=mundo(x)['habilidades'];sabe=sorted({H[i] for a in e['agentes'] if a['id'] in P for i in P[a['id']]['skill_ids'] if i in H})
    return [F('nome','Nome da tarefa',value=t.get('nome','')),F('descricao','O que fazer','textarea',value=t.get('descricao',''),help='Use {nome da entrada} para o que muda em cada caso.'),F('itens','O que a entrega precisa ter','textarea',value=tarefa.escreve_itens(s.get('itens',[])),help='Um item por linha, que dê para conferir. Um agente confere cada um. Também valem: “contém: texto”, “mínimo de letras: 200”, “mínimo de itens: 3”, “cita a fonte” e “pessoa: o que ela confere”.'),
        F('agente','Quem faz','text',[*([dict(id='gerente',name='O gerente escolhe')] if e['spec'].get('processo')=='hierarquico' else []),*[dict(id=a['apelido'],name=P[a['id']]['name'] if a['id'] in P else a['apelido']) for a in e['agentes']]],value=t.get('agente','')),
        F('tipo','Tipo da entrega','text',list(TIPO),value=tarefa.NOME[s.get('tipo','texto')],optional=True),F('campos','Campos do JSON ou da tabela','textarea',value='\n'.join(', '.join(filter(None,[c['nome'],rev({'texto':'texto','número':'numero','sim ou não':'sim_nao','lista':'lista'},c.get('tipo','texto'),'texto'),c.get('descricao','')])) for c in s.get('campos',[])),optional=True,help='Um por linha: nome, tipo, descrição. Tipos: texto, número, sim ou não, lista.'),F('arquivo','Nome do arquivo',value=s.get('arquivo',''),optional=True,help='Termina em .txt, .md, .json ou .csv.'),
        *([F('contexto','Recebe a entrega de','multi',outras,value=t.get('contexto',[]),optional=True),F('depende','Só começa depois de','multi',outras,value=t.get('depende',[]),optional=True)] if outras else []),F('ao_mesmo_tempo','Pode correr junto com outras','checkbox',value=t.get('ao_mesmo_tempo',False)),*([F('ferramentas','Só estas ferramentas','multi',mine,value=t.get('ferramentas',[]),optional=True,help='Sem marcar, vale o que o agente já tem.')] if mine else []),
        *([F('habilidades','Habilidades desta tarefa','multi',sabe,value=t.get('habilidades',[]),optional=True,help='O agente recebe só as marcadas, e não todas as que tem.')] if sabe else []),
        *([F('persona','Persona nesta tarefa','text',pes,value=t.get('persona',''),optional=True,help='O agente usa esta persona só aqui. Vazio: a do cadastro dele.')] if (pes:=[dict(id=i,name=p['name']) for i,p in personas(x).items()]) else []),
        *([F('debate_com','Quem debate ou vota','multi',[dict(id=a['apelido'],name=P[a['id']]['name'] if a['id'] in P else a['apelido']) for a in e['agentes']],value=[p['agente'] for p in t.get('debate',{}).get('participantes',[])],optional=True,help='Marque dois ou mais para a tarefa virar um debate. A plataforma escreve a ata.'),F('posicoes','Posições possíveis','textarea',value='\n'.join(t.get('debate',{}).get('opcoes',[])),optional=True,help='Uma por linha. Só para debate ou votação.'),
            F('rodadas','Rodadas de debate','number',value=t.get('debate',{}).get('rodadas',3),min=1,max=5,optional=True,help='Com 1, é uma votação: cada um responde sem ver os outros.'),F('criterio','O debate termina quando','text',['A maioria concorda','Todos concordam'],value='Todos concordam' if t.get('debate',{}).get('criterio')=='todos' else 'A maioria concorda',optional=True,help='Sem acordo no limite de rodadas, uma pessoa decide.')] if len(e['agentes'])>1 else []),
        *([F('dividir','Dividir esta entrada em partes','text',[dict(id=n['nome'],name=n.get('descricao') or n['nome']) for n in e['spec']['entradas'] if n.get('tipo','texto')=='texto'],value=t.get('dividir',{}).get('entrada',''),optional=True,help='Para material grande. A plataforma corta entre linhas e junta no fim.'),F('partes','Quantas partes','number',value=t.get('dividir',{}).get('partes',3),min=2,max=10,optional=True)] if any(n.get('tipo','texto')=='texto' for n in e['spec'].get('entradas',[])) else []),
        F('tentativas','Correções antes de parar','number',value=t.get('tentativas',3),min=0,max=10,optional=True),F('minutos','Minutos de trabalho','number',value=t.get('minutos',''),min=1,max=600,optional=True),F('gasto','Teto de gasto','number',value=t.get('gasto',''),min=0,optional=True),F('se_falhar','Se a tarefa falhar','text',list(FALHAR),value=rev(FALHAR,t.get('se_falhar'),'Parar a equipe'),optional=True),
        F('quando','Uma pessoa entra','text',list(QUANDO),value=rev(QUANDO,h.get('quando',''),'Não precisa'),optional=True),F('faz','O que a pessoa faz','text',list(FAZ),value=rev(FAZ,h.get('faz'),'Aprovar'),optional=True),F('pergunta','Pergunta para a pessoa',value=h.get('pergunta',''),optional=True),F('opcoes','Opções','textarea',value='\n'.join(h.get('opcoes',[])),optional=True,help='Uma por linha.'),F('funcao','Função de quem responde','text',list(FUNCOES),value=h.get('funcao',''),optional=True,help='Vazio: quem tem Aprovar entrega. Quem pediu não aprova.'),F('horas','Prazo da pessoa, em horas','number',value=h.get('horas',48),min=1,max=720,optional=True),F('sem_resposta','Se ninguém responder no prazo','text',list(CALA),value=rev(CALA,h.get('sem_resposta'),'Continua esperando'),optional=True,help='O prazo nunca aprova sozinho.'),
        F('aviso','Avisar quem pediu ao concluir','checkbox',value=d.get('aviso',False)),F('memoria','Propor como memória ao concluir','checkbox',value=d.get('memoria',False)),*([F('ao_ferramenta','Ferramenta ao concluir','text',mine,value=d.get('ferramenta',''),optional=True,help='Recebe só o texto da entrega.')] if mine else [])]
def comeca_campos(e,livre=False):
    """As entradas do caso. No teste, o que ficar vazio usa o exemplo."""
    F=evo.field;return [F('e_'+n['nome'],n.get('descricao') or n['nome'].replace('_',' ').capitalize(),{'numero':'number','data':'date','sim_nao':'text'}.get(n.get('tipo'),'textarea'),['sim','não'] if n.get('tipo')=='sim_nao' else None,value=n.get('exemplo','') if n.get('tipo','texto')=='texto' else '',optional=livre or n.get('obrigatoria') is False) for n in e['spec'].get('entradas',[])]

def quando_campos():
    F=evo.field;return [F('prazo','Precisa até','date',optional=True,help='Entre trabalhos iguais, o prazo mais perto vai antes.'),F('prioridade','Prioridade','text',list(partidas.PRIORIDADE),value='Média',optional=True),F('demora','Pode demorar até um dia, para custar menos','checkbox',value=False,help='Usa o lote com desconto quando o provedor do agente oferece. Nos outros, corre normalmente.')]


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
    F=evo.field;P=pool(x);E=evo.novos(equipes(x).values());cards=[];gerencia=x.can('Gerenciar modelo');S=setores(x);H=pessoas(x);sobra=colaborar.enfeites(x)
    for e in E:
        s=e['spec'];q=formato.texto(monta(x,e)) if all(a['id'] in P for a in e['agentes']) else ''
        b=dict(id=e['id'],base=e['version']);who=[f"{a['apelido']}: {P[a['id']]['label']}, {P[a['id']]['status'].lower()}" if a['id'] in P else f"{a['apelido']}: fora do seu alcance" for a in e['agentes']];uso=e.get('ativo');T=s.get('tarefas',[]);vale=e['estado']!='Encerrada';dado=lambda k,L:next((i['name'] for i in L if i['id']==e.get(k)),'')
        crus=[a for a in e['agentes'] if a['id'] in P and not (P[a['id']]['status']=='Ativo' and P[a['id']]['validated'])];L=s.get('limites',{});A=[];forms=[];hier=s.get('processo')=='hierarquico'
        if q:A.append(evo.action('exportar','Baixar arquivo',id=e['id']))
        if gerencia and q and vale:
            if crus:A.insert(0,evo.action('preparar','Preparar agentes',confirm='Cada agente em rascunho passa pelo exercício do cadastro e entra em uso, sem ferramenta nem base nova.',id=e['id']))
            if not crus and T and (uso or {}).get('version')!=e['version'] and testada(x,e):A.insert(0,evo.action('ativar','Ativar',confirm='Esta versão passa a valer para as próximas partidas.',**b))
            if e['estado']=='Ativa':A.append(evo.action('situacao','Pausar equipe',confirm='Nenhuma partida nova começa. As que estão em curso terminam.',acao='pausar',**b))
            if e['estado']=='Pausada':A.append(evo.action('situacao','Voltar a usar',acao='voltar',**b))
            A.append(evo.action('situacao','Encerrar',confirm='A equipe sai de uso de vez. O histórico e as partidas ficam guardados.',acao='encerrar',**b))
        if q and x.can('Executar') and vale:
            estimativa=lambda titulo:dict(op='estimar',titulo='Ver custo e prazo',segue=titulo)
            if e['estado']=='Ativa' and uso:
                v=dict(e,**uso);E_=uso['spec'].get('entradas',[]);forms.append(dict(evo.form('comecar','Começar',*comeca_campos(v),*quando_campos(),extra=b),antes=estimativa('Começar agora')))
                forms.append(evo.form('da_demanda','Começar de uma demanda',F('demanda','Código da demanda',help='Como D12. O pedido preenche as entradas da equipe.'),extra=b))
                if E_:forms.append(evo.form('lote','Começar em lote',F('linhas','Um caso por linha','textarea',value=','.join(n['nome'] for n in E_)+'\n',help='A primeira linha traz o nome das entradas. Até 50 casos. Tudo é conferido antes de começar.'),extra=b,confirm='Cada linha vira uma partida, com o teto de gasto da equipe em cada uma.'))
            if T and gerencia and not crus:forms.append(dict(evo.form('testar','Testar',*comeca_campos(e,True),extra=dict(b,teste=True)),antes=estimativa('Começar o teste')))
        if q and gerencia and vale:
            forms+=[evo.form('salvar_tarefa','Nova tarefa',*campos(x,e),extra=b),*[evo.form('salvar_tarefa','Mudar tarefa: '+t['nome'],*campos(x,e,t),extra=dict(b,tarefa=t['apelido'])) for t in T]]
            if T:forms.append(evo.form('tirar_tarefa','Tirar tarefa',F('tarefa','Tarefa','text',[dict(id=t['apelido'],name=t['nome']) for t in T]),extra=b,confirm=True))
            forms.append(evo.form('ajustar','Ajustar equipe',F('titulo','Nome da equipe',value=s.get('titulo') or e['nome']),F('objetivo','Objetivo','textarea',value=s.get('objetivo',''),optional=True),F('setor','Setor','text',S,value=e.get('setor',''),optional=True,a_vista=True),F('responsavel','Pessoa responsável','text',H,value=e.get('responsavel',''),optional=True,help='Recebe o aviso quando a equipe para e pode conduzir as partidas.'),
                F('entradas','O que muda a cada caso','textarea',value=escreve_entradas(s.get('entradas',[])),optional=True,help='Uma entrada por linha: nome, tipo, descrição. Tipos: texto, número, sim ou não, data. Escreva “opcional” depois do tipo se a equipe puder começar sem ela.'),F('gasto','Teto de gasto por partida','number',value=L.get('gasto',''),min=0,optional=True),F('minutos','Minutos de trabalho por partida','number',value=L.get('minutos',''),min=1,optional=True),
                F('mensagens','Os agentes podem trocar recados','checkbox',value=s.get('mensagens',False),help='Recado é só informação: não dá ordem nem aprova.'),F('gerente','Gerente','text',[dict(id=a['apelido'],name=P[a['id']]['name']) for a in e['agentes']],value=s.get('gerente',''),optional=True,help='Vazio: as tarefas correm em sequência, que é o recomendado. Com gerente, custa mais e varia mais.'),F('gasto_gerente','Teto de gasto do gerente','number',value=L.get('gasto_gerente',''),min=0,optional=True,help='Obrigatório com gerente.'),extra=b))
        if e['version']>1:forms.append(evo.form('comparar','Comparar versões',F('de','De','number',value=max(1,e['version']-1)),F('ate','Até','number',value=e['version']),extra=dict(id=e['id'])))
        cards.append(evo.card(s.get('titulo') or e['nome'],s.get('objetivo',''),f"Versão {e['version']}"+(f" em rascunho. Em uso: versão {uso['version']}" if uso and uso['version']!=e['version'] else '')+f", por {evo.access.people.label(x.project,e['autor'])}",'Setor: '+dado('setor',S) if dado('setor',S) else '','Responsável: '+dado('responsavel',H) if dado('responsavel',H) else '',f"Processo hierárquico, com gerente {s['gerente']}. Custa mais e varia mais" if hier else 'Processo em sequência',*([colaborar.alerta(sobra[e['id']])] if e['id'] in sobra and e['estado']=='Ativa' else []),*who,f"{len(T)} tarefa(s)",
            *(['Não veio do projeto de origem: '+'; '.join(f"{f['campo']} ({f['motivo']})" for f in e['fora'])] if e.get('fora') else []),badge=e['estado'],key=e['id'],actions=A,forms=forms,**(dict(widget=dict(name='ArquivoEquipe',texto=q,extra=b,rotulo='Editar como arquivo')) if q and gerencia and vale else {})))
    vivos=[dict(id=r['id'],name=r['label']) for r in P.values() if r['status']!='Inativo']
    sn=list(modelos_equipe.SIM);novas=[evo.section('Preciso de uma equipe?','Quatro perguntas curtas. Se nenhuma for sim, um agente só resolve melhor.',open=not cards,forms=[evo.form('precisa','Ver recomendação',F('especialidades','O trabalho pede especialidades diferentes?','text',sn,value='Não'),F('juntas','Há partes que podem correr ao mesmo tempo?','text',sn,value='Não'),F('grande','O material é grande demais para um agente ler de uma vez?','text',sn,value='Não'),F('conferir','Quem confere precisa ser diferente de quem faz?','text',sn,value='Não'))]),
        evo.section('Montagem rápida','O jeito mais fácil de começar. O resultado é sempre um rascunho, sem ferramenta nem permissão nova.',open=not cards,forms=[evo.form('modelo','Usar modelo pronto',F('modelo','Modelo','text',list(modelos_equipe.MODELOS),help=' '.join(f"{k}: {m['sobre']}" for k,m in modelos_equipe.MODELOS.items())),F('titulo','Nome da equipe',optional=True)),evo.form('sugerir','Descrever o trabalho',F('descricao','O que a equipe precisa fazer','textarea',help='Diga o que entra, o que sai e quem confere.'),F('titulo','Nome da equipe',optional=True))]),
        evo.section('Jeitos de trabalhar junto','Escolha pelo problema. Se a coluna do meio não descreve o seu caso, um agente ou uma sequência simples custa menos.',open=False,table=evo.table(['Padrão','Quando usar','Quando não usar'],[[k,p['quando'],p['nao']] for k,p in modelos_equipe.PADROES.items()],'Padrões de colaboração'),forms=[evo.form('modelo','Usar padrão',F('modelo','Padrão','text',list(modelos_equipe.PADROES)),F('titulo','Nome da equipe',optional=True))]),
        evo.section('Montar uma equipe','Escolha agentes que já existem. As tarefas entram depois, na própria equipe.',open=False,forms=[evo.form('criar','Criar equipe',F('titulo','Nome da equipe'),F('objetivo','Objetivo','textarea',optional=True),F('agentes','Agentes','multi',vivos),F('gerente','Gerente','text',vivos,optional=True,help='Vazio: as tarefas correm em sequência, que é o recomendado. Com gerente, ele distribui o trabalho; custa mais e varia mais.'),F('setor','Setor','text',S,optional=True),F('responsavel','Pessoa responsável','text',H,value=x.actor,optional=True))] if vivos else [],**({} if vivos else dict(cards=[]))),
        evo.section('Trazer de um arquivo','Cole ou escolha o arquivo. Nada é gravado antes de você ver a diferença, e tudo entra como rascunho.',open=False,widget=dict(name='ArquivoEquipe',texto='',extra={},rotulo='Conferir arquivo de equipe')),
        evo.section('Trazer de um projeto CrewAI','Use os arquivos agents.yaml e tasks.yaml. O projeto não é executado.',open=False,widget=dict(name='ArquivoEquipe',texto='',extra={},rotulo='Conferir projeto CrewAI',crew=True))] if gerencia else []
    runs=[partidas.cartao(x,r) for r in partidas.recentes(x)]
    return dict(title=AREA,intro='Uma equipe reúne agentes e tarefas para entregar um resultado. Se um agente dá conta sozinho, prefira um agente: custa menos.',sections=[evo.section(f'Equipes · {len(cards)}',cards=cards),*novas,*([evo.section(f'Partidas · {len(runs)}','Cada vez que uma equipe trabalha. O que foi combinado no começo não muda no meio.',cards=runs)] if runs else [])])


OPS=dict(conferir=conferir,importar=importar,exportar=exportar,agente=agente,crewai=crewai,comparar=comparar,criar=criar,versoes=versoes,provar=provar,comecar=partidas.comeca,testar=partidas.testa,estimar=partidas.estima,da_demanda=partidas.da_demanda,lote=partidas.lote,repetir=partidas.repete,ativar=ativar,situacao=situacao,ajustar=ajustar,precisa=modelos_equipe.precisa,modelo=modelos_equipe.do_modelo,sugerir=modelos_equipe.sugerir,preparar=modelos_equipe.preparar,controla=partidas.controla,entrega=partidas.entrega,historia=partidas.historia,contribuicao=colaborar.contribuicao,salvar_tarefa=salvar_tarefa,tirar_tarefa=tirar_tarefa,conferir_tarefa=conferir_tarefa)
READS=('conferir','exportar','agente','crewai','comparar','versoes','entrega','historia','contribuicao','conferir_tarefa','estimar','precisa')
