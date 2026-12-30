"""Partidas de equipe: cada partida fixa o que foi combinado e leva as tarefas, uma a uma ou juntas, até a entrega.
Aqui não há outra fila nem outro motor: cada tarefa vira um trabalho em `jobs`, com as mesmas vagas, permissões, tetos e proteção. Este módulo só decide o que vem depois."""
import json,sys,time
from datetime import datetime,timedelta,timezone
from fastapi import HTTPException
from psycopg import Error
from psycopg.types.json import Jsonb
import access,ausencias,backlog,colaborar,evo,fin112,formato,gerente,mem107,roster,tarefa
from agents import Contract,SPECIALTIES,TEAMS
from catalog import connect,dict_row,digest,require

AREA='Partidas de equipe'
VIVAS=('Executando','Pausada');FIM=('Concluída','Dispensada','Cancelada')
SITUACAO={'Espera':'Na fila','Trabalhando':'Em andamento','Concluída':'Finalizada','Falhou':'Bloqueada','Dispensada':'Cancelada','Cancelada':'Cancelada'}
FALHA=('Tentar de novo','Seguir sem esta tarefa','Parar a equipe')
agora=lambda:datetime.now(timezone.utc)
_aqui=sys.modules[__name__]


# ---------- Leitura ----------
def linha(x,i,trava=False):
    r=x.c.execute('SELECT * FROM team_runs WHERE id=%s'+(' FOR UPDATE' if trava else ''),(i,)).fetchone();require(r,404,'Partida não encontrada');return r
def tarefas(x,i,trava=False):return x.c.execute('SELECT * FROM team_tasks WHERE run=%s ORDER BY ordem,tarefa'+(' FOR UPDATE' if trava else ''),(i,)).fetchall()
def trabalhos(x,T):return {j['id']:j for j in x.c.execute('SELECT * FROM jobs WHERE id=ANY(%s)',([t['job'] for t in T if t['job']],))}
def eventos(x,i):return x.c.execute('SELECT * FROM team_events WHERE run=%s ORDER BY n',(i,)).fetchall()
def feitos(x,run):return [r['id'] for r in x.c.execute("SELECT id FROM jobs WHERE code=%s AND tarefa<>''",(run['code'],))]
def gastos(x,ids):
    """Por trabalho: dinheiro por moeda e tokens, do mesmo livro que cuida do teto."""
    out={i:dict(money={},tokens=0) for i in ids}
    for r in x.of(fin112.AREA).items('reserva',fin112.AREA).values():
        k=str(r['scope'].get('Execução') or '').partition('.')[0]
        if r['state']!='Liberada' and k.isdigit() and int(k) in out:u=r['used'] or r['est'];o=out[int(k)];o['tokens']+=u['tokens'];fin112.add(o['money'],u['money'] or {})
    return out
def contas(x,run):
    """Por trabalho da partida: a tarefa, o teto que recebeu e o que já gastou."""
    R=x.c.execute("SELECT id,tarefa,state,payload->'tarefa'->'tetos' tetos FROM jobs WHERE code=%s AND tarefa<>''",(run['code'],)).fetchall();ids=[r['id'] for r in R];G=gastos(x,ids);S={s['job']:s['m'] for s in x.c.execute("SELECT job,coalesce(sum((info->>'ms')::numeric),0)::float8/60000 m FROM agent_turns WHERE job=ANY(%s) GROUP BY job",(ids,)).fetchall()}
    return {r['id']:dict(tarefa=r['tarefa'],estado=r['state'],tetos=r['tetos'] or {},uso=dict(gasto=max(G[r['id']]['money'].values(),default=0),tokens=G[r['id']]['tokens'],minutos=S.get(r['id'],0))) for r in R}
def dos_colegas(C,j):
    """O que gastaram os colegas que este trabalho acionou. Sai do teto dele."""
    L=[a['uso'] for i,a in C.items() if i>j and a['tarefa'].startswith(C[j]['tarefa']+'.')];return {k:sum(u[k] for u in L) for k in ('gasto','tokens','minutos')}
def folga(C,j):
    """O que ainda resta do teto de um trabalho."""
    f=dos_colegas(C,j);return {k:max(0,C[j]['tetos'].get(k,0)-C[j]['uso'][k]-f[k]) for k in f}
def teto(x,job):
    """O teto do trabalho sem o que os colegas acionados já gastaram."""
    T=job['payload']['tarefa']['tetos']
    if not job['payload']['tarefa'].get('delega'):return T
    f=dos_colegas(contas(x,dict(code=job['code'])),job['id']);return {k:max(0,v-f[k]) if v is not None else v for k,v in T.items()}
def soma(G):
    total={}
    for g in G.values():fin112.add(total,g['money'])
    return total,sum(g['tokens'] for g in G.values())


# ---------- Escrita ----------
def evento(x,run,tipo,quem='Plataforma',tarefa_='',**info):
    x.c.execute('INSERT INTO team_events(run,n,project,tarefa,tipo,quem,info) SELECT %s,coalesce(max(n)+1,0),%s,%s,%s,%s,%s FROM team_events WHERE run=%s',(run['id'],x.project,tarefa_,tipo,quem,Jsonb(evo.scrub(info)),run['id']))
def muda(x,t,estado,**k):
    k={'pedido':None,**k,'estado':estado};v={a:Jsonb(b) if a in ('pedido','entrega','info') and b is not None else b for a,b in k.items()}
    t.update(x.c.execute('UPDATE team_tasks SET '+','.join(a+'=%s' for a in v)+' WHERE run=%s AND tarefa=%s RETURNING *',(*v.values(),t['run'],t['tarefa'])).fetchone())
def encerra(x,run,estado,motivo='',quem='Plataforma'):
    run.update(x.c.execute('UPDATE team_runs SET estado=%s,motivo=%s WHERE id=%s RETURNING *',(estado,motivo[:600],run['id'])).fetchone());evento(x,run,estado.lower(),quem,motivo=motivo[:600])
def solta(x,run,motivo,quem):
    """Interrompe os trabalhos em curso desta partida."""
    x.c.execute("UPDATE jobs SET state='cancelado',slot=NULL,token=NULL,lease=NULL,audit=audit||%s WHERE code=%s AND tarefa<>'' AND state IN ('fila','executando','pausado','aguardando','falhas')",(Jsonb([{'ator':quem,'ação':'cancelar','motivo':motivo[:300],'utc':evo.now()}]),run['code']))
def avisa(x,run,pessoas,texto,marca,t=None):
    """Um aviso por pessoa e por acontecimento. Leva o código, nunca o conteúdo."""
    ref=f"equipe-{run['id']}.{t['tarefa'] if t else tarefas(x,run['id'])[-1]['tarefa']}"
    for p in dict.fromkeys(pessoas):x.c.execute("INSERT INTO activity_notices(org,id,person,kind,ref,note) VALUES(%s,%s,%s,'Alerta de agente',%s,%s) ON CONFLICT DO NOTHING",(x.org,digest([p,run['code'],marca]),p,ref,f"{run['code']}: {texto}"[:200]))


# ---------- Começar ----------
def entradas(q,given,topo=8000):
    """Entradas do caso, conferidas pelo tipo. O valor é dado: entra na descrição da tarefa, e não nas regras."""
    out={};E=q.get('entradas',[]);require(isinstance(given,dict) and set(given)<={e['nome'] for e in E},422,'Esta equipe não pede alguma das entradas enviadas')
    for e in E:
        k,tipo=e['nome'],e.get('tipo','texto');v=given.get(k);nome=e.get('descricao') or k
        if v is None or isinstance(v,str) and not v.strip():require(e.get('obrigatoria') is False,422,f'Preencha a entrada: {nome}');out[k]='não informado';continue
        if tipo=='numero':
            try:v=float(str(v).replace(',','.'));v=int(v) if v==int(v) else v
            except (ValueError,OverflowError):require(False,422,f'{nome}: use um número')
        elif tipo=='sim_nao':
            if isinstance(v,str):v={'sim':True,'não':False,'nao':False}.get(v.strip().casefold(),v)
            require(type(v) is bool,422,f'{nome}: responda sim ou não');v='sim' if v else 'não'
        elif tipo=='data':
            try:v=datetime.strptime(str(v),'%Y-%m-%d').strftime('%d/%m/%Y')
            except ValueError:require(False,422,f'{nome}: use uma data válida')
        else:require(isinstance(v,str) and len(v)<=topo,422,f'{nome}: use até {topo} letras');require(not evo.SECRET.search(v),422,f'{nome}: há um texto com cara de senha ou chave')
        out[k]=v
    return out
def argumentos(f,nome,conteudo):
    """O que uma ferramenta recebe quando a tarefa termina: só o texto da entrega. Nenhum endereço nem código vem do arquivo da equipe."""
    P=f.entrada.get('properties',{});R=f.entrada.get('required',[])
    if f.nome=='gravar_arquivo':return dict(caminho=nome,texto=conteudo)
    if len(R)==1 and P[R[0]].get('type')=='string' and 'enum' not in P[R[0]] and R[0] not in ('codigo','conta','arquivo'):return {R[0]:conteudo[:P[R[0]].get('maxLength',10**6)]}
def aprovadores(x,menos=()):
    """Quem tem Aprovar entrega e não está entre os impedidos."""
    # A conta é feita como cada pessoa; quem age volta antes de qualquer gravação.
    me=x.c.execute("SELECT coalesce(current_setting('lab.person',true),'') p").fetchone()['p'];out=[p for p in access.jobs(x.project) if p not in menos and _aprova(x,p)]
    x.c.execute("SELECT set_config('lab.person',%s,true)",(me,));return out
def _aprova(x,p):
    try:return 'Aprovar entrega' in access.effective(x.c,access.row(x.c,x.project,p),'Restrita','demandas')
    except HTTPException:return False
def aptos(x,run,h,exceto=()):
    """Quem pode responder agora. Aprovar e corrigir nunca é de quem pediu. A função escolhida na tarefa diz quem, entre as pessoas com a permissão da plataforma."""
    juiz=h['faz'] in ('aprovar','corrigir');fora=set(exceto)|({run['requested_by']} if juiz and not access.people.alone(x.c) else set());J=access.jobs(x.project)
    if h.get('aberto'):return aprovadores(x,fora)
    if h.get('funcao'):L=[p for p,f in J.items() if f==h['funcao'] and p not in fora];return [p for p in aprovadores(x,fora) if p in L] if juiz else L
    if juiz:return aprovadores(x,fora)
    dono=run['requested_by'];return [p for p in ([dono] if J.get(dono) is not None else [k for k,f in J.items() if f=='Operações']) if p not in fora]
def feitio(x,e):
    """O que cada agente da equipe é agora: a versão do cadastro e as habilidades em uso. Um teste só vale para o feitio que rodou."""
    import equipes,skills
    P=equipes.pool(x);S=skills.records(x.c);return {a['apelido']:dict(versao=P[a['id']]['version'],habilidades=[s['id'] for h in P[a['id']]['skill_ids'] if (s:=skills.serving(S,h))]) for a in e['agentes'] if a['id'] in P}
def combina(x,e):
    """Tudo o que a partida fixa: equipe, agentes, ferramentas e regras, cada um na versão de agora. Recusa o que não poderia terminar."""
    import equipes,ferramentas,jobs
    q=equipes.monta(x,e);P=equipes.pool(x);ids={a['apelido']:a['id'] for a in e['agentes']};R=ferramentas.registro(x);por={r.casefold():f for f in R.values() for r in (f.rotulo,f.chave,f.nome)};falta=[]
    import skills
    S=skills.records(x.c);require(q.get('tarefas'),409,'Esta equipe ainda não tem tarefas');fora=[P[i]['label'] for i in ids.values() if P[i]['status']!='Ativo' or not P[i]['validated']];require(not fora,409,'Coloque em uso antes de começar: '+', '.join(fora))
    # Equipe de kit fica com os agentes e as habilidades que foram avaliados. O cadastro pode andar na frente sem mudar quem trabalha.
    T=[];F=e.get('fixa') or feitio(x,e)
    for t in q['tarefas']:
        t={**formato.PADRAO_TAREFA,**t};r=P.get(ids.get(t['agente'],''));dele=set(r['tools']) if r else {i for a in ids.values() for i in P[a]['tools']};pick=[]
        for n in t.get('ferramentas') or []:
            f=por.get(n.casefold());pick.append(f.chave if f else n)
            if not f or f.chave not in dele:falta.append(f"{t['nome']}: a ferramenta {n} não foi entregue "+(f"a {r['name']}" if r else 'a nenhum agente da equipe'))
        if 'ferramentas' in t:t['ferramentas']=pick
        # A partida fixa a versão da habilidade: o agente recebe só as da tarefa, e não tudo o que ele tem.
        if t.get('habilidades'):
            tem={S[i]['name'].casefold():i for a in ([t['agente']] if r else ids) for i in F.get(a,{}).get('habilidades',[]) if i in S};falta+=[f"{t['nome']}: a habilidade {n} não está em uso "+(f"com {r['name']}" if r else 'na equipe') for n in t['habilidades'] if n.casefold() not in tem];t['habilidades']=[tem[n.casefold()] for n in t['habilidades'] if n.casefold() in tem]
        elif r and not t.get('debate') and len((t.get('dividir') or {}).get('agentes') or [])<2:t['do_agente']=F.get(t['agente'],{}).get('habilidades',[])
        if t.get('persona'):
            import profiles83
            C=profiles83.state(x.c,x.project)['profile'];k=[i for i,p in C.items() if t['persona'].casefold() in (i.casefold(),p['name'].casefold())]
            if len(k)==1:t['persona']=k[0]
            else:falta.append(f"{t['nome']}: a persona {t['persona']} não existe nesta fábrica")
        if n:=(t.get('ao_concluir') or {}).get('ferramenta'):
            f=por.get(n.casefold())
            if not f or f.chave not in dele:falta.append(f"{t['nome']}: a ferramenta {n}, de ao concluir, não foi entregue ao agente")
            elif argumentos(f,'a.md','x') is None:falta.append(f"{t['nome']}: a ferramenta {n} pede dados que a entrega não traz")
            else:t['ao_concluir']=dict(t['ao_concluir'],ferramenta=f.nome)
        h=t.get('pessoa') or ({} if not any(i.get('confere')=='pessoa' for i in t['saida'].get('itens',[])) else dict(faz='aprovar'))
        if h and not aptos(x,dict(requested_by=x.actor),h):falta.append(f"{t['nome']}: ninguém pode {h['faz']}"+(f" com a função {h['funcao']}" if h.get('funcao') else ' além de quem pede'))
        T.append(t)
    if q.get('processo')=='hierarquico':
        import ambiente
        if q.get('limites',{}).get('gasto_gerente') is None:falta.append('Diga o teto de gasto do gerente')
        if not ambiente.trial() and not P[ids[q['gerente']]]['engine']:falta.append(f"Escolha o modelo do gerente {P[ids[q['gerente']]]['name']} no cadastro dele")
    require(not falta,409,'; '.join(falta[:5]))
    return dict(nome=e['nome'],titulo=q.get('titulo') or e['nome'],objetivo=q.get('objetivo',''),versao=e['version'],hash=e['hash'],processo=q.get('processo','sequencial'),gerente=q.get('gerente',''),memoria=q.get('memoria',True),mensagens=q.get('mensagens',False),limites={**formato.PADRAO_LIMITES,**q.get('limites',{})},responsavel=e.get('responsavel',''),entradas=q.get('entradas',[]),
        feitio=F,agentes=[dict(apelido=a,id=i,versao=F.get(a,{}).get('versao',P[i]['version']),nome=P[i]['name'],papel=P[i].get('role') or P[i]['function']) for a,i in ids.items()],versoes={f.chave:f.versao for f in R.values() if any(f.chave in P[i]['tools'] for i in ids.values())},contexto=jobs.pinned(x.c,x.project,dict(decisions={})),tarefas=T)
def abre(x,e,fixo,E,origem=None,chave=None):
    c=x.c;node=next((n for a in fixo['agentes'] if (n:=roster.places(c).get(a['id']))),'')
    if chave and (old:=c.execute('SELECT * FROM team_runs WHERE chave=%s',(chave,)).fetchone()):require(old['equipe']==e['id'] and old['entradas']==E,409,'Esta chave já foi usada com outros dados');return old,False
    run=c.execute('INSERT INTO team_runs(project,equipe,fixo,entradas,requested_by,setor,origem,chave) VALUES(%s,%s,%s,%s,%s,%s,%s,%s) RETURNING *',(x.project,e['id'],Jsonb(fixo),Jsonb(E),x.actor,str(e.get('setor') or node or ''),Jsonb(origem or dict(de='tela')),chave)).fetchone();ids={a['apelido']:a['id'] for a in fixo['agentes']}
    for n,t in enumerate(ordem(fixo['tarefas'])):c.execute('INSERT INTO team_tasks(run,project,tarefa,ordem,spec,agente) VALUES(%s,%s,%s,%s,%s,%s)',(run['id'],x.project,t['apelido'],n,Jsonb(t),ids.get(t['agente'],'')))
    if fixo['processo']=='hierarquico':s=gerente.spec(fixo);c.execute('INSERT INTO team_tasks(run,project,tarefa,ordem,spec,agente) VALUES(%s,%s,%s,%s,%s,%s)',(run['id'],x.project,gerente.NOME,len(fixo['tarefas']),Jsonb(s),ids[fixo['gerente']]))
    evento(x,run,'começou',x.actor,versao=fixo['versao'],origem=(origem or {}).get('de','tela'));return run,True
TESTE=dict(gasto=1,minutos=30,gasto_gerente=.5)      # tetos de uma execução de teste, se os da equipe não forem menores
def em_uso(e,teste=False):
    """A versão que vale: a ativa para trabalhar, a mais nova para testar."""
    if teste:return e
    require(e['estado']=='Ativa' and e.get('ativo'),409,{'Pausada':'Esta equipe está pausada. Ative de novo para começar','Encerrada':'Esta equipe foi encerrada'}.get(e['estado'],'Teste e ative a equipe antes de começar'));return dict(e,**e['ativo'])
PRIORIDADE={'Alta':3,'Média':2,'Baixa':1}
def vez(x):
    """Prazo, prioridade e se a pessoa aceita a demora do lote com desconto."""
    out={};p=str(x.args.get('prazo') or '').strip()
    if p:
        try:q=datetime.fromisoformat(p)
        except ValueError:require(False,422,'Prazo: use uma data válida')
        q=(q if len(p)>10 else q.replace(hour=23,minute=59)).astimezone() if q.tzinfo is None else q;require(q>agora(),422,'O prazo já passou');out['prazo']=q.isoformat()
    if x.args.get('prioridade'):
        out['prioridade']=x.pick('prioridade',tuple(PRIORIDADE))
    if x.args.get('demora') is True:out['lote']=True
    return out
def inicia(x,e,dados,origem=None,chave=None,teste=False,vez=None):
    """Porta única para começar uma equipe: tela, demanda, lote, API e, adiante, fluxo. Devolve (partida, nova?)."""
    x.check('Executar');require(e['estado']!='Encerrada',409,'Esta equipe foi encerrada');fixo=combina(x,em_uso(e,teste))
    if teste:fixo.update(teste=True,limites={**fixo['limites'],**{k:min(v,fixo['limites'].get(k,v)) for k,v in TESTE.items()}})
    fixo.update(vez or {});return abre(x,e,fixo,entradas(fixo,dados),origem,chave)
def _dela(x):
    e=x.get('equipe',x.text('id',20),area='Equipes de agentes')
    if 'base' in x.args:require(x.num('base',0,99999)==e['version'],409,f"A equipe está na versão {e['version']}. Atualize antes de começar")
    return e
def _dadas(x):return {k[2:]:v for k,v in x.args.items() if k.startswith('e_')}
def comeca(x):
    e=_dela(x);run,_=inicia(x,e,_dadas(x),vez=vez(x));return dict(partida=run['code'],id=run['id'],tarefas=len(run['fixo']['tarefas']))
def testa(x):
    """Execução de teste, com as entradas de exemplo quando nada foi preenchido. Teto baixo e nenhum efeito fora da tarefa."""
    x.check('Gerenciar modelo');e=_dela(x);q=e['spec'].get('entradas',[]);D={k:v for k,v in _dadas(x).items() if v not in (None,'')};modelo=dict(numero=1,sim_nao='sim',data=agora().strftime('%Y-%m-%d'))
    D={n['nome']:n.get('exemplo') or modelo.get(n.get('tipo'),'Exemplo de '+n['nome'].replace('_',' ')) for n in q}|D;run,_=inicia(x,e,D,dict(de='teste'),teste=True)
    if e['estado']=='Rascunho':x.save('equipe',dict(e,estado='Em avaliação'),'testar equipe',area='Equipes de agentes')
    return dict(partida=run['code'],id=run['id'],situacao='Execução de teste. Nada sai da plataforma.',tarefas=len(run['fixo']['tarefas']))
def da_demanda(x):
    """Começa a partir de uma demanda: cada entrada com o nome de um campo dela recebe esse campo; a primeira que sobrar recebe o pedido inteiro."""
    import protecao
    require('Ler' in access.effective(x.c,access.row(x.c,x.project,x.actor),'Interna','demandas'),403,'Você não lê demandas');e=_dela(x);code=x.text('demanda',20).upper();H=backlog.history(x.c);require(code in H,404,'Demanda não encontrada');v=H[code][-1];d=v['content'];D=_dadas(x);D={k:a for k,a in D.items() if a not in (None,'')}
    inteiro='\n'.join(f'{r}: {d[k]}' for k,r in (('problema','Problema'),('objetivo','Objetivo'),('perfis','Quem usa'),('fluxo','Fluxo'),('regras','Regras')) if d.get(k))
    for n in em_uso(e)['spec'].get('entradas',[]):
        if n['nome'] in D:continue
        if d.get(n['nome']):D[n['nome']]=str(d[n['nome']])
        elif n.get('tipo','texto')=='texto' and inteiro:D[n['nome']],inteiro=inteiro,''
    run,novo=inicia(x,e,D,dict(de='demanda',demanda=code,versao=v['version'],externo=protecao.de_fora(H[code][0])),f"demanda|{e['id']}|{code}|{v['version']}|{digest([D])[:12]}");return dict(partida=run['code'],id=run['id'],demanda=code,situacao='Começou' if novo else 'Esta versão da demanda já tinha começado esta equipe')
def lote(x):
    """Uma partida por linha. Tudo é conferido antes: um erro não deixa meio lote começado. Repetir o mesmo texto não duplica."""
    import csv,io
    e=_dela(x);txt=x.text('linhas',60000).strip('\ufeff\n ');head=txt.split('\n',1)[0];rows=list(csv.DictReader(io.StringIO(txt),delimiter=';' if head.count(';')>head.count(',') else ','));q=em_uso(e)['spec'].get('entradas',[]);N=[n['nome'] for n in q]
    require(q,409,'Esta equipe não pede entradas: comece uma partida só');require(1<=len(rows)<=50,422,'Use um cabeçalho com o nome das entradas e de 1 a 50 linhas');require(set(rows[0])<=set(N),422,'O cabeçalho precisa usar estes nomes: '+', '.join(N));fixo=combina(x,em_uso(e));D=[]
    for n,r in enumerate(rows,2):
        try:D.append(entradas(fixo,{k:v for k,v in r.items() if k}))
        except HTTPException as err:require(False,422,f'Linha {n}: {err.detail}')
    marca=digest([e['id'],fixo['versao'],txt])[:16];R=[inicia(x,e,{k:v for k,v in rows[n].items() if k},dict(de='lote',lote=marca,linha=n+1),f'lote|{marca}|{n}') for n in range(len(D))];return dict(partidas=[r['code'] for r,_ in R],comecaram=sum(n for _,n in R),ja_existiam=sum(not n for _,n in R))
def preco(m,con,n=1):
    """Custo comum de uma tarefa, pelo preço do modelo. Modelo deste Mac não cobra."""
    import connections
    return {} if connections.local(con) else {con['moeda']:n*(9000*(m.get('price') or 0)+1500*(m.get('price_out') or 0))/1e6}
def estima(x):
    """O que a pessoa vê antes de começar: custo, prazo e quem vai decidir. Confere as entradas e o que falta para começar."""
    import ambiente,escolha,motor
    e=_dela(x);teste=x.args.get('teste') is True;v=em_uso(e,teste);fixo=combina(x,v)
    if not teste:entradas(fixo,_dadas(x))
    L=fixo['limites'];g=lambda n:f'{n:g}'.replace('.',',');P=roster.roster(x.c,x.org,x.project);ids={a['apelido']:a['id'] for a in fixo['agentes']}
    H=x.c.execute("SELECT * FROM team_runs WHERE equipe=%s AND estado='Concluída' AND NOT coalesce((fixo->>'teste')::boolean,false) ORDER BY id DESC LIMIT 5",(e['id'],)).fetchall();minutos=max(1,round(len(fixo['tarefas'])*.7));base='Estimativa inicial, pelo preço do modelo e pelo tamanho comum de uma tarefa'
    if H:
        tot={};seg=0
        for h in H:
            I=feitos(x,h);fin112.add(tot,soma(gastos(x,I))[0]);seg+=x.c.execute("SELECT coalesce(sum((info->>'ms')::numeric),0)::float8/1000 s FROM agent_turns WHERE job=ANY(%s)",(I,)).fetchone()['s']
        custo=fin112.shown({k:round(a/len(H),6) for k,a in tot.items()});minutos=max(1,round(seg/len(H)/60));base=f'Média das últimas {len(H)} partida(s) concluída(s)'
    if ambiente.trial():custo='zero, porque é simulado'
    elif not H:
        tot={};sem=[]
        for t in fixo['tarefas']+([gerente.spec(fixo)]*(len(fixo['tarefas'])+1) if fixo['processo']=='hierarquico' else []):
            r=P.get(ids.get(t['agente'],'')) or P[next(iter(ids.values()))];got=escolha.eleger(x,motor.trabalho(r['function']),'Interna',r['id']);m=got['modelo']
            if not m:sem.append(f"{t['nome']}: {got['motivo']}");continue
            fin112.add(tot,preco(m,got['conexao']))
        custo=fin112.shown({k:round(a,4) for k,a in tot.items()}) if tot else 'zero, com modelo deste Mac' if not sem else 'sem estimativa'
        if sem:base='Falta modelo. '+'; '.join(sem[:3])
    quem=[]
    for t in fixo['tarefas']:
        h=t.get('pessoa') or (dict(faz='aprovar') if any(i.get('confere')=='pessoa' for i in t['saida'].get('itens',[])) else None)
        if h:quem.append(f"{t['nome']}: {', '.join(access.people.label(x.project,p) for p in aptos(x,dict(requested_by=x.actor),h)[:4])}, em até {h.get('horas',48)} horas")
    return dict(equipe=fixo['titulo'],versao=fixo['versao'],custo=custo,base=base,maximo=f"Para em {g(min(L['gasto'],TESTE['gasto']) if teste else L['gasto'])} na moeda da conexão, {g(min(L['minutos'],TESTE['minutos']) if teste else L['minutos'])} minutos de trabalho ou {L['tokens']} tokens",prazo=f'Cerca de {minutos} minuto(s) de trabalho'+(', mais o tempo das pessoas' if quem else ''),quem_decide=quem or ['Ninguém: a equipe vai até o fim sozinha'],
        aviso='Com gerente, o custo e o caminho variam mais a cada partida.' if fixo['processo']=='hierarquico' else '')
def repete(x):
    """Partida nova com o mesmo combinado. O que veio antes da tarefa escolhida é aproveitado, sem refazer e sem gastar."""
    x.check('Executar');old=_minha(x,x.num('id',1,10**15));k=x.text('tarefa',80);require(old['estado'] not in VIVAS,409,'Espere a partida terminar ou cancele antes de repetir');e=x.get('equipe',old['equipe'],area='Equipes de agentes');require(e['estado']!='Encerrada',409,'Esta equipe foi encerrada');old['fixo'].get('teste') or em_uso(e);V=[t for t in tarefas(x,old['id']) if not t['mae'] and not gerente.dele(t)];alvo=next((t for t in V if t['tarefa']==k),None);require(alvo,404,'Esta tarefa não está na partida')
    falta=[t['spec']['nome'] for t in V if t['ordem']<alvo['ordem'] and t['estado'] not in ('Concluída','Dispensada')];require(not falta,409,'Escolha uma tarefa anterior: '+', '.join(falta[:4])+' não foi concluída')
    import jobs
    # Mesmo combinado, com as regras da fábrica de agora.
    run,_=abre(x,dict(id=old['equipe'],setor=old['setor']),dict({k:v for k,v in old['fixo'].items() if k!='prazo'},contexto=jobs.pinned(x.c,x.project,dict(decisions={}))),old['entradas'],dict(old['origem'],repete=old['code'],desde=k));n=aproveita(x,run,old,V,alvo);return dict(partida=run['code'],id=run['id'],aproveitadas=n)
def aproveita(x,run,old,V,alvo):
    """Copia para a partida nova as entregas anteriores à tarefa escolhida."""
    N={t['tarefa']:t for t in tarefas(x,run['id'],True)};L=[t for t in V if t['ordem']<alvo['ordem']]
    for t in L:muda(x,N[t['tarefa']],t['estado'],entrega=t['entrega'],agente=t['agente'],info=dict(copiada=old['code'],entregas=(t['entrega'] or {}).get('versao',0),**{a:t['info'][a] for a in ('arquivo','falha') if a in t['info']}))
    evento(x,run,'repetiu uma partida',x.actor,alvo['tarefa'],texto=f"A partir de {alvo['spec']['nome']}, com {len(L)} entrega(s) de {old['code']}");return len(L)
def ordem(T):
    """Ordem de fazer: a da lista, com cada tarefa depois das que ela espera."""
    out=[];tem=set();resta=list(T)
    while resta:t=next(t for t in resta if antes(t)<=tem);resta.remove(t);out.append(t);tem.add(t['apelido'])
    return out
def antes(t):return {*t.get('depende',[]),*t.get('contexto',[])}


# ---------- O que vem depois ----------
def prontas(run,T):
    """Tarefa pode começar quando terminou tudo o que ela espera. Sem “ao mesmo tempo”, espera também as que vêm antes na lista."""
    done={t['tarefa'] for t in T if t['estado'] in FIM};chefia=run['fixo']['processo']=='hierarquico'
    # Pedido a um colega vem primeiro: a tarefa que pediu está parada por ele.
    yield from (t for t in T if t['estado']=='Espera' and t['mae'])
    for n,t in enumerate(T):
        if t['estado']!='Espera' or t['mae'] or gerente.dele(t):continue
        if chefia:
            if t['info'].get('distribuida') and antes(t['spec'])<=done:yield t
            continue
        prev=[a for a in T[:n] if not a['mae'] and (not t['spec'].get('ao_mesmo_tempo') or not a['spec'].get('ao_mesmo_tempo'))]
        if antes(t['spec'])<=done and all(a['tarefa'] in done for a in prev):yield t
def resta(x,run,T):
    """(o que sobra para prometer, contas, frase quando acabou). O teto dado a um trabalho em curso já não sobra para outro. Espera por pessoa não gasta prazo."""
    L=run['fixo']['limites'];ids=feitos(x,run);money,tokens=soma(gastos(x,ids));used=max(money.values(),default=0);seconds=x.c.execute("SELECT coalesce(sum((info->>'ms')::numeric),0)::float8/1000 s FROM agent_turns WHERE job=ANY(%s)",(ids,)).fetchone()['s'];g=lambda v:f'{v:g}'.replace('.',',')
    why='' if used<L['gasto'] or not used and not L['gasto'] else f"A equipe chegou ao teto de gasto de {g(L['gasto'])}"
    if tokens>=L['tokens']:why=f"A equipe chegou ao limite de {L['tokens']} tokens"
    if seconds>=L['minutos']*60:why=f"A equipe chegou ao limite de {L['minutos']} minutos de trabalho"
    C=contas(x,run);F=[folga(C,t['job']) for t in T if not colaborar.do_colega(t) and t['job'] in C and C[t['job']]['estado'] not in PARADOS];preso={k:sum(f[k] for f in F) for k in ('gasto','tokens','minutos')}
    return dict(gasto=max(0,L['gasto']-used-preso['gasto']),tokens=max(0,L['tokens']-tokens-preso['tokens']),minutos=max(0,L['minutos']-seconds/60-preso['minutos'])),C,why
PARADOS=('concluído','respondido','falhas','cancelado')
DO_COLEGA=.7      # parte do que resta à tarefa que pode ir para o colega; o resto é para ela terminar
def despacha(x,run,T,t,sobra,C):
    """Põe a tarefa na fila, com o pacote fechado: descrição, itens, limites e só as saídas que ela declarou. Falso quando o agente está cheio."""
    c=x.c;P=getattr(x,'_pool',None) or roster.roster(c,x.org,x.project);x._pool=P;fixo=run['fixo'];s=t['spec'];r=P.get(t['agente']);require(r and r['status']=='Ativo',409,f"O agente de {s['nome']} não está em uso")
    if [roster.owner(j) for j in roster.work(c)].count(r['id'])>=r['capacity']:return False
    if colaborar.do_colega(t):
        # O colega trabalha com o que resta à tarefa que pediu, e não com o que sobra da equipe.
        sobra={k:v*DO_COLEGA for k,v in folga(C,next(a['job'] for a in T if a['tarefa']==t['mae'])).items()}
        if fixo['limites']['gasto'] and not sobra['gasto'] or sobra['tokens']<1 or not sobra['minutos']:falhou(x,run,t,'A tarefa que pediu já gastou o teto dela');return True
    require((sobra['gasto'] or not fixo['limites']['gasto']) and sobra['tokens']>=1 and sobra['minutos'],409,'O teto da equipe está com os trabalhos em curso')
    por={a['tarefa']:a for a in T};chefe=gerente.dele(t);usa=[a['tarefa'] for a in T if a['entrega'] and not a['mae'] and a is not t] if chefe else s.get('contexto') or s.get('depende') or [];I=t['info'];pega=[]
    for k in usa:
        if a:=por.get(k):e=a['entrega'] if a['estado']=='Concluída' else None;pega.append(dict(nome=a['spec']['nome'],tarefa=k,texto=tarefa.legivel(a['spec'],e['conteudo'])+(f"\nDecisão de uma pessoa: {e['decisao']}" if e.get('decisao') else '') if e else '',origens=e['origens'] if e else []))
    texto=cheio=s['descricao'];fora=run['origem'].get('de') in ('api','fluxo','setor') or bool(run['origem'].get('externo') or I.get('externo'));dados=[]
    # Tratar como dado é uma coisa; ter vindo de fora da fábrica é outra. Só a segunda impede ação automática.
    veio=run['origem'].get('de')=='api' or bool(run['origem'].get('externo') or I.get('externo'))
    for k,v in {**run['entradas'],**I.get('troca',{})}.items():
        if '{'+k+'}' not in texto:continue
        cheio=cheio.replace('{'+k+'}',str(v))
        # O que veio de fora vai à parte, como dado: nunca no meio da instrução.
        if fora:dados.append(dict(nome=k,valor=str(v)));texto=texto.replace('{'+k+'}',f'(entrada “{k}”, abaixo)')
        else:texto=cheio
    caixa=colaborar.caixa(x,run,t);volta=t['volta']+1;h=s.get('pessoa') or {};versao=next((a['versao'] for a in fixo['agentes'] if a['id']==r['id']),r['version']);kind=r['function'];team=SPECIALTIES[kind];lead,duty=TEAMS[team];corte=lambda v:v if len(v)<=350 else v[:349]+'…'
    tf=dict(partida=run['id'],codigo=run['code'],apelido=t['tarefa'],equipe=fixo['titulo'],nome=s['nome'],descricao=texto,saida=s['saida'],tentativas=s.get('tentativas',3),entradas=pega,respostas=I.get('respostas',[]),correcao=I.get('correcao'),durante=h if h.get('quando')=='durante' else None,externo=veio,como_dado=fora,dados=dados,de_colega=colaborar.do_colega(t),origens=sorted({*(I.get('externo') or []),*[o for m in caixa for o in m['origens']],*I.get('orientacao_de',[]),*(I.get('correcao') or {}).get('origens',[])}),teste=bool(fixo.get('teste')),delega=bool(r['delegates']),colegas=gerente.colegas(run,T,t),orientacao=I.get('orientacao',''),
        memoria=fixo['memoria'],versoes=fixo['versoes'],conferentes={a['apelido']:a['id'] for a in fixo['agentes']},tetos=dict(gasto=min(sobra['gasto'],s.get('gasto',10**9)),tokens=int(sobra['tokens']),minutos=min(max(.1,sobra['minutos']),s.get('minutos',10**6))),**{k:s[k] for k in ('ferramentas','habilidades','do_agente','persona') if k in s},**({'mensagens':caixa} if caixa else {}),**({'conversa':True} if fixo.get('mensagens') and len(fixo['agentes'])>1 and not chefe else {}),**({'debate':I['debate']} if I.get('debate') else {}),**({'lote':True} if fixo.get('lote') else {}))
    if chefe:
        teto=fixo['limites'].get('gasto_gerente')
        if teto is not None:
            usou=max(soma(gastos(x,[j['id'] for j in c.execute('SELECT id FROM jobs WHERE code=%s AND tarefa=%s',(run['code'],gerente.NOME))]))[0].values(),default=0)
            if usou>=teto and usou:para(x,run,t,f"O gerente chegou ao teto próprio de gasto, de {f'{teto:g}'.replace('.',',')}");return True
            tf['tetos']['gasto']=min(tf['tetos']['gasto'],teto-usou)
        tf.update(painel=gerente.painel(run,T),objetivo=fixo.get('objetivo',''),ferramentas=[],entradas=[dict(p,texto=p['texto'][:12000]) for p in pega])
    entrada=backlog.Ticket(problema=corte(cheio),objetivo=corte(s['nome']+'. '+cheio),perfis='Equipe '+fixo['titulo'][:300],fluxo=corte('Tarefa '+s['nome']),regras=corte('; '.join(i['texto'] for i in tarefa.itens(s)) or 'Conduzir a equipe'),referencias='',prioridade='Média',responsavel=access.people.responsible(x.project,duty,x.actor))
    hash_=digest([cheio,s,pega]);data=Contract(demanda=dict(projeto=x.project,codigo=run['code'],versao=volta,hash=hash_),entrada=entrada,contexto=fixo['contexto'],especialidade=kind,setor=team,lider=lead,responsavel=entrada.responsavel,saida={},incertezas=[],evidencias=[fixo['hash'],hash_],duracao_ms=0,erro=None,tarefa=tf)
    j=c.execute('INSERT INTO jobs(project,code,version,specialty,tarefa,emergency,priority,prazo,requested_by,payload,audit) VALUES(%s,%s,%s,%s,%s,false,%s,%s,%s,%s,%s) RETURNING id',(x.project,run['code'],volta,kind,t['tarefa'],PRIORIDADE.get(fixo.get('prioridade'),2),fixo.get('prazo'),run['requested_by'],Jsonb(data.model_dump()),Jsonb([roster.ticket(dict(r,version=versao))]))).fetchone()['id']
    muda(x,t,'Trabalhando',job=j,volta=volta,info={k:v for k,v in I.items() if k!='espera'});evento(x,run,'tarefa começou',r['name'],t['tarefa'],volta=volta,recebeu=[a['tarefa'] for a in pega if a['texto']],**({'mensagens':[m['n'] for m in caixa]} if caixa else {}));return True


# ---------- Pessoa ----------
def pede(x,run,t,faz,quando,pergunta='',opcoes=(),ref='',mostra=None,exceto=(),do_agente=False):
    """A tarefa espera uma pessoa, em Minhas atividades. Prazo vencido nunca vira aprovação."""
    h=t['spec'].get('pessoa') or {};p=dict(id=evo.new(),faz=faz,quando=quando,pergunta=pergunta,opcoes=list(opcoes),funcao=h.get('funcao','') if quando in ('antes','durante','depois') else '',sem_resposta=h.get('sem_resposta','esperar'),desde=agora().isoformat(),prazo=(agora()+timedelta(hours=h.get('horas',48))).isoformat(),ref=ref,mostra=mostra,exceto=list(exceto),do_agente=do_agente)
    muda(x,t,'Pessoa',pedido=p);evento(x,run,'espera pessoa','Plataforma',t['tarefa'],faz=faz,quando=quando)
def vencida(x,run,t,hora):
    """O prazo da pessoa passou. Avisa ou abre para quem substitui, uma vez; a tarefa continua esperando."""
    p=t['pedido']
    if p.get('venceu') or datetime.fromisoformat(p['prazo'])>hora:return
    como=p['sem_resposta'];p=dict(p,venceu=hora.isoformat(),**(dict(aberto=True) if como=='substituto' else {}));muda(x,t,'Pessoa',pedido=p);evento(x,run,'prazo da pessoa venceu','Plataforma',t['tarefa'],depois=dict(esperar='Continua esperando',avisar='Avisou de novo',substituto='Abriu para quem tem Aprovar entrega')[como])
    if como!='esperar':avisa(x,run,[*aptos(x,run,p,p['exceto']),run['requested_by']],f"“{t['spec']['nome']}” ainda espera uma pessoa. O prazo passou",'venceu'+p['id'],t)
def refaz(x,run,t,motivo,anterior=None,quem='Plataforma',de='',origens=()):
    if t['volta']>=tarefa.VOLTAS:return falhou(x,run,t,f'Recomeçou {tarefa.VOLTAS} vezes sem terminar')
    muda(x,t,'Espera',info=dict(t['info'],correcao=dict(motivo=motivo,de=de,origens=sorted({*origens,*((t['entrega'] or {}).get('origens',[]) if anterior is not None else [])}),anterior=(tarefa.legivel(t['spec'],anterior)[:20000] if anterior is not None else ''))));evento(x,run,'voltou para correção',quem,t['tarefa'],motivo=motivo[:300])
def responde(c,org,project,person,ident,nome,versao,decisao,texto):
    """Resposta de uma pessoa, na versão que ela viu. Quem pediu ou produziu não aprova."""
    import admin
    x=evo.Ctx(c,org,project,person,AREA,{},0,admin.log);access.lock(c,org);run=linha(x,ident,True);T=tarefas(x,ident,True);t=next((t for t in T if t['tarefa']==nome),None);require(t,404,'Tarefa não encontrada');p=t['pedido']
    require(t['versao']==versao and p,409,'Esta tarefa mudou enquanto você lia. Confira antes de responder');require(run['estado'] in VIVAS,409,'Esta partida já terminou');require(person in aptos(x,run,p,p['exceto']),403,'Quem pediu ou produziu não decide aqui' if person in (run['requested_by'],*p['exceto']) else 'Quem responde é outra pessoa')
    faz,quando=p['faz'],p['quando'];s=t['spec'];name=access.people.label(project,person);I=dict(t['info']);diz=lambda v:dict(I,respostas=[*I.get('respostas',[]),dict(pergunta=p['pergunta'],texto=v,quem=person)][-6:])
    if p['opcoes']:require(texto in p['opcoes'],422,'Escolha uma das opções: '+', '.join(p['opcoes']))
    evento(x,run,'pessoa respondeu',person,nome,faz=faz,quando=quando,decisao=decisao,texto=texto[:2000])
    if quando=='falha':
        if texto==FALHA[0]:refaz(x,run,t,I.get('falha','A tentativa anterior falhou'),quem=person)
        elif texto==FALHA[1]:dispensa(x,run,t,'Dispensada por '+name)
        else:para(x,run,t,I.get('falha','Falhou'),person)
        return texto+'.'
    if quando=='antes':
        if decisao=='devolver':falhou(x,run,t,f'{name} não autorizou começar: {texto}');return 'A tarefa não vai começar.'
        muda(x,t,'Espera',info=dict(diz(texto) if faz!='aprovar' or texto else I,antes=True));return 'A tarefa entrou na fila.'
    if quando=='durante':
        import motor
        # A resposta a uma pergunta do agente não vale pela pessoa combinada para o meio.
        v=texto if decisao!='devolver' else 'Precisa mudar: '+texto
        require(motor.libera(c,project,t['job'],p['ref'],person,resposta=v or 'Aprovado. Pode concluir.',faz='pergunta' if p.get('do_agente') else faz),409,'O trabalho mudou enquanto você lia. Confira antes de responder');muda(x,t,'Trabalhando');return 'O agente recebeu a resposta e continua.'
    if quando=='proteção':
        j=c.execute("SELECT audit FROM jobs WHERE id=%s AND state='aguardando'",(t['job'],)).fetchone();require(j and 'conferir' in j['audit'][-1],409,'A entrega mudou. Confira antes de responder')
        if decisao=='devolver':solta_um(x,t['job'],texto,person);refaz(x,run,t,texto,quem=person);return 'Voltou para o agente corrigir.'
        c.execute("UPDATE jobs SET state='concluído',result=%s,audit=audit||%s WHERE id=%s",(Jsonb(j['audit'][-1]['resultado']),Jsonb([{'ator':person,'ação':'liberar','motivo':texto,'utc':evo.now()}]),t['job']));muda(x,t,'Trabalhando');return 'Entrega liberada.'
    e=dict(t['entrega'])
    if decisao=='devolver':refaz(x,run,t,texto,e['conteudo'],person);return 'Voltou para o agente corrigir.'
    if faz=='corrigir':
        v=texto
        if s['saida'].get('tipo') in ('json','tabela'):
            try:v=json.loads(texto)
            except ValueError:require(False,422,'Escreva a entrega em JSON, como ela aparece')
        ruim,R=tarefa.confere(s,v);falta=ruim or '; '.join(tarefa.faltou(R));require(not falta,422,'A correção ainda não cumpre: '+falta)
        for i in R:
            if i['ok'] is None and i['como']=='agente':i.update(ok=True,por=name)
        e=nova(x,run,t,v,R,dict(e,pessoa=person));muda(x,t,'Trabalhando',entrega=e,info=dict(t['info'],entregas=e['versao']))
        if any(i['ok'] is None for i in R):pede(x,run,t,'aprovar','depois',exceto=[person]);return 'Correção gravada. Outra pessoa confere os itens que faltam.'
    elif faz in ('responder','escolher'):
        e['decisao']=texto;muda(x,t,'Trabalhando',entrega=e)
        if any(i['ok'] is None for i in e['itens']):pede(x,run,t,'aprovar','depois',exceto=p['exceto']);return 'Resposta gravada. Falta alguém conferir a entrega.'
    else:e['itens']=[dict(i,ok=True,por=name,motivo='') if i['ok'] is None else i for i in e['itens']];e['aprovou']=person;muda(x,t,'Trabalhando',entrega=e)
    conclui(x,run,t);return 'Entrega aceita. As tarefas que dependem dela podem começar.'
def solta_um(x,j,motivo,quem):x.c.execute("UPDATE jobs SET state='cancelado',slot=NULL,token=NULL,lease=NULL,audit=audit||%s WHERE id=%s AND state NOT IN ('concluído','respondido','cancelado')",(Jsonb([{'ator':quem,'ação':'cancelar','motivo':motivo[:300],'utc':evo.now()}]),j))


# ---------- Entrega ----------
def nova(x,run,t,v,I,base):
    """Uma versão da entrega, com impressão do conteúdo. As anteriores ficam na trilha."""
    e=dict(base,versao=(t['info'].get('entregas') or 0)+1,hash=tarefa.impressao(v),tipo=t['spec']['saida'].get('tipo','texto'),conteudo=v,itens=I,em=evo.now());evento(x,run,'entrega',base.get('pessoa') or base['agente'].get('nome','Agente'),t['tarefa'],entrega=e);return e
def recebe(x,run,t,j):
    """O agente terminou. O que regra, esquema e conferente aprovaram segue; o que é de pessoa espera."""
    import protecao
    o=j['result']['saida'];m=o['metricas'];rot={v:k for k,v in protecao.ORIGENS.items()};s=t['spec'];h=s.get('pessoa') or {};a=o.get('agente') or {}
    e=nova(x,run,t,o['entrega'],o['itens'],dict(agente={k:a.get(k) for k in ('id','nome','versao')},modelo=m['modelo'],conexao=m['conexao'],custo=m['custo'],fontes=[dict(fonte=f['fonte'],versao=f['versao']) for f in o.get('fontes',[])]+[dict(fonte='Memória: '+m_['assunto'],versao=None) for m_ in o.get('memorias',[]) if m_['citada']],origens=[rot[k] for k in m.get('origens',[]) if k in rot],classe=m.get('classe','Interna'),simulado=bool(m.get('simulado')),trabalho=j['id'],voltas=m.get('voltas')))
    muda(x,t,'Trabalhando',entrega=e,info={k:v for k,v in dict(t['info'],entregas=e['versao']).items() if k!='correcao'})
    segue(x,run,t)
def segue(x,run,t):
    """Depois da entrega: a pessoa combinada, a conferência que falta ou o fim da tarefa."""
    h=t['spec'].get('pessoa') or {};e=t['entrega']
    if h.get('quando')=='depois':pede(x,run,t,h['faz'],'depois',h.get('pergunta',''),h.get('opcoes',[]))
    elif any(i['ok'] is None for i in e['itens']):pede(x,run,t,'aprovar','depois')
    else:conclui(x,run,t)
def conclui(x,run,t):
    s,e=t['spec'],t['entrega'];d=s.get('ao_concluir') or {};I=dict(t['info'])
    if s['saida'].get('arquivo'):I['arquivo']=arquiva(x,run,t)
    if run['fixo'].get('teste'):d={k:v for k,v in d.items() if k=='aviso'}
    if d.get('ferramenta'):I['depois']=dict(estado='pendente',ref=digest([run['id'],t['tarefa'],e['hash'],'ao concluir'])[:40])
    if d.get('memoria'):I['memoria']='pendente'
    muda(x,t,'Concluída',info=I);evento(x,run,'tarefa concluída',e['agente'].get('nome') or 'Agente',t['tarefa'],versao=e['versao'],hash=e['hash'])
    if d.get('aviso'):avisa(x,run,[run['requested_by']],f"“{s['nome']}” foi entregue",'fim'+t['tarefa']+e['hash'],t)
def arquiva(x,run,t):
    import arquivos,formatos
    s,e=t['spec'],t['entrega'];nome=formatos.nome_seguro(('simulado-' if e['simulado'] else '')+s['saida']['arquivo']);raw=e['conteudo'].encode();fmt=formatos.confere(nome,raw);i,_=arquivos.registra(x.c,x.org,nome=nome,formato=fmt,tamanho=len(raw),hash=arquivos.guarda(x.c,x.org,raw),origem=dict(de='agente',area=run['code']+'/'+t['tarefa'],caminho=nome,simulado=e['simulado']),
        chave=f"equipe|{run['id']}|{t['tarefa']}|{e['versao']}",agente=t['agente'] or None,execucao=e.get('trabalho'),node=arquivos.lugar(x.c,x.org,None,t['agente'] or None,None),grupo=arquivos.ident(x.org,'tarefa',run['code'],t['tarefa']));return str(i)
def lembra(x,run,t):
    """Só entra o que cumpriu todos os itens, e como proposta de quem pediu: outra pessoa decide se vira memória."""
    muda(x,t,t['estado'],info={k:v for k,v in t['info'].items() if k!='memoria'});e,s=t['entrega'],t['spec'];rev=aprovadores(x,(run['requested_by'],))
    try:
        require(rev,409,'Ninguém pode revisar a memória');require(e['classe'] in ('Pública','Interna'),409,'O conteúdo é reservado demais para virar memória')
        import escopos
        # A lição fica no setor de quem trabalhou. Valer para mais gente é outra decisão.
        setor=evo.access.aberta(x.c,lambda:escopos.sector(escopos.tree(x.c),run['setor']))
        with x.c.connection.transaction():m=evo.delegate(x,mem107.AREA,'propose',dict(kind='decisão',scope='Projeto',**(dict(setor=setor) if setor else {}),**{'class':e['classe']},text=tarefa.legivel(s,e['conteudo'])[:2000],subject=(s['nome']+' · '+run['fixo']['titulo'])[:120],origin=f"{run['code']}, tarefa {s['nome']}",reviewer=rev[0],fonte=mem107.FONTES[2],chave=f"{run['code']}.{t['tarefa']}"[:60]))
        evento(x,run,'memória proposta','Plataforma',t['tarefa'],memoria=m.get('id'),revisa=rev[0])
    except HTTPException as err:evento(x,run,'memória não gravada','Plataforma',t['tarefa'],motivo=str(err.detail)[:300])
def depois(x,run,t):
    """A ferramenta combinada para o fim passa pelas mesmas sete camadas e pela mesma aprovação de qualquer chamada."""
    import escopos,ferramentas,protecao
    d=t['info']['depois'];e=t['entrega'];j=x.c.execute('SELECT * FROM jobs WHERE id=%s',(e['trabalho'],)).fetchone();nome=t['spec']['ao_concluir']['ferramenta'];f=ferramentas.registro(x,t['agente']).get(nome);x_=x.of(ferramentas.AREA)
    def fim(y,estado,texto):
        k=next(a for a in tarefas(y,run['id'],True) if a['tarefa']==t['tarefa'])
        if k['info']['depois']['estado'] not in ('feita','recusada'):muda(y,k,k['estado'],pedido=k['pedido'],info=dict(k['info'],depois=dict(k['info']['depois'],estado=estado,texto=texto[:300])));evento(y,run,'ferramenta ao concluir','Plataforma',t['tarefa'],ferramenta=f.rotulo if f else nome,resultado=estado,texto=texto[:300])
    if d['estado']=='rodando' and agora()-datetime.fromisoformat(d['desde'])<timedelta(minutes=2):return
    try:
        args=argumentos(f,('simulado-' if e['simulado'] else '')+(t['spec']['saida'].get('arquivo') or t['tarefa']+'.md'),tarefa.legivel(t['spec'],e['conteudo'])) if f else {};r=ferramentas.usa(x_,j,t['agente'],e['classe'],nome,args,[f.oferta()] if f else [],tuple(e['origens']),{},d['ref'],escopos.execucao(x.c,x.org,x.project,t['agente'],None)[0])
    except ferramentas.Negada as n:return fim(x,'recusada',str(n))
    except HTTPException as n:return fim(x,'recusada',str(n.detail))
    if r.get('espera'):
        if d['estado']!='espera':muda(x,t,t['estado'],info=dict(t['info'],depois=dict(d,estado='espera')));evento(x,run,'ferramenta espera aprovação','Plataforma',t['tarefa'],ferramenta=f.rotulo)
        return
    if 'rodar' not in r:return fim(x,'feita',r.get('texto',''))
    muda(x,t,t['estado'],info=dict(t['info'],depois=dict(d,estado='rodando',desde=agora().isoformat())));project,quem=x.project,x.actor
    def roda():
        try:texto=r['rodar']();certo='feita'
        except ferramentas.Negada as n:texto,certo=str(n),'recusada'
        def grava(y):
            if certo=='feita':r['fim'](y.of(ferramentas.AREA),texto)
            fim(y,certo,texto)
        evo.within(project,quem,AREA,grava)
    x.after.append(roda)


# ---------- Falha ----------
def falhou(x,run,t,motivo,parcial=None):
    regra=t['spec'].get('se_falhar','parar');evento(x,run,'tarefa falhou',t['spec']['nome'],t['tarefa'],motivo=motivo[:600],regra=regra,**(dict(parcial=str((parcial or {}).get('texto',''))[:2000]) if parcial else {}));t['info']=dict(t['info'],falha=motivo[:600])
    if regra=='continuar':dispensa(x,run,t,motivo)
    elif regra=='pessoa':muda(x,t,'Falhou',info=t['info']);pede(x,run,t,'escolher','falha',f"“{t['spec']['nome']}” não foi entregue. {motivo[:400]} O que fazer?",FALHA)
    else:para(x,run,t,motivo)
def dispensa(x,run,t,motivo):
    muda(x,t,'Dispensada',info=dict(t['info'],falha=motivo[:600]));evento(x,run,'seguiu sem a tarefa','Plataforma',t['tarefa'],motivo=motivo[:300])
    if not t['mae']:avisa(x,run,[run['requested_by']],f"a equipe seguiu sem “{t['spec']['nome']}”",'sem'+t['tarefa'],t)
def para(x,run,t,motivo,quem='Plataforma'):
    if t:muda(x,t,'Falhou',info=dict(t['info'],falha=motivo[:600]))
    solta(x,run,'A equipe parou',quem)
    for o in tarefas(x,run['id'],True):
        if o['estado'] in ('Trabalhando','Pessoa'):muda(x,o,'Cancelada',info=dict(o['info'],falha='Interrompida porque a equipe parou'))
    encerra(x,run,'Parada',(f"{t['spec']['nome']}: " if t else '')+motivo,quem);avisa(x,run,[p for p in (run['requested_by'],run['fixo'].get('responsavel')) if p and p in access.jobs(x.project)],'a equipe parou. Abra para ver o motivo','parou',t)


# ---------- Relógio ----------
def passo(x,ident,hora=None):
    """Um passo da partida: recebe o que terminou, trata espera e falha e põe na fila o que ficou pronto."""
    import motor
    run=linha(x,ident,True)
    if run['estado']!='Executando':return run
    T=tarefas(x,ident,True);J=trabalhos(x,T);hora=hora or agora()
    for t in T:
        if t['estado']=='Pessoa':vencida(x,run,t,hora);continue
        if t['estado']=='Trabalhando' and colaborar.em_grupo(t):
            colaborar.anda(x,run,t,T)
            if run['estado']!='Executando':return run
            continue
        if t['estado']!='Trabalhando' or not (j:=J.get(t['job'])):continue
        last=j['audit'][-1] if j['audit'] and isinstance(j['audit'][-1],dict) else {}
        if j['state']=='concluído':(gerente if gerente.dele(t) else _aqui).recebe(x,run,t,j)
        elif j['state']=='falhas':err=next((a for a in reversed(j['audit']) if isinstance(a,dict) and a.get('erro')),{});falhou(x,run,t,str(err.get('erro') or 'O trabalho falhou'),(err.get('saida') or {}).get('parcial'))
        elif j['state']=='pausado' and not last.get('partida'):solta_um(x,j['id'],'Regra da fábrica ou acesso mudou','Plataforma');falhou(x,run,t,'Uma regra crítica da fábrica ou o acesso de quem pediu mudou durante a partida. Confira e repita a partir desta tarefa')
        elif j['state']=='cancelado':falhou(x,run,t,str(last.get('erro') or last.get('motivo') or 'O trabalho foi cancelado'))
        elif j['state']=='aguardando' and (last.get('pausa') or {}).get('tipo')=='equipe':
            if any(f['mae']==t['tarefa'] and f['info'].get('ref')==last['pausa']['ref'] and f['estado'] in (*FIM,'Falhou') for f in T):motor.libera(x.c,x.project,j['id'],last['pausa']['ref'],'Plataforma')
        elif j['state']=='aguardando' and (p:=last.get('pausa') or {}).get('tipo')=='tarefa':h=t['spec'].get('pessoa') or {};ask=p['faz']=='pergunta';pede(x,run,t,'responder' if ask else p['faz'],'durante',p['texto'],[] if ask else h.get('opcoes',[]),p['ref'],p.get('mostra'),do_agente=ask)
        elif j['state']=='aguardando' and 'conferir' in last:pede(x,run,t,'aprovar','proteção','; '.join(last['conferir'])[:500],mostra=last['resultado']['saida'].get('entrega'))
        if run['estado']!='Executando':return run
    T=tarefas(x,ident,True)      # uma decisão do gerente ou uma entrega muda outras tarefas
    for t in T:
        if t['info'].get('memoria')=='pendente':lembra(x,run,t)
        if (t['info'].get('depois') or {}).get('estado') in ('pendente','espera','rodando'):depois(x,run,t)
    if all(t['estado'] in FIM for t in T):
        if any((t['info'].get('depois') or {}).get('estado') in ('pendente','espera','rodando') for t in tarefas(x,ident)):return run
        encerra(x,run,'Concluída');avisa(x,run,[run['requested_by']],'a equipe terminou','pronta');return run
    fila=list(prontas(run,T));sobra=C=None
    if run['fixo']['processo']=='hierarquico' and (G:=next(t for t in T if gerente.dele(t)))['estado']=='Espera' and gerente.deve(run,T):
        if G['info'].get('decisoes',0)>=run['fixo']['limites']['decisoes_gerente']:para(x,run,G,f"O gerente chegou ao limite de {run['fixo']['limites']['decisoes_gerente']} decisões");return run
        fila.append(G)
    ativas=lambda:sum(a['estado']=='Trabalhando' and not any(f['mae']==a['tarefa'] and f['estado'] not in (*FIM,'Falhou') for f in T) for a in T)
    # Quem começa junto divide o que sobra: a soma nunca passa do teto da equipe.
    juntas=sum(not colaborar.do_colega(t) and not colaborar.em_grupo(t) and not ((t['spec'].get('pessoa') or {}).get('quando')=='antes' and not t['info'].get('antes')) for t in fila);partes=max(1,min(juntas,run['fixo']['limites']['ao_mesmo_tempo']-ativas()))
    for t in fila:
        if ativas()>=run['fixo']['limites']['ao_mesmo_tempo']:break
        h=t['spec'].get('pessoa') or {}
        if h.get('quando')=='antes' and not t['info'].get('antes'):pede(x,run,t,h['faz'],'antes',h.get('pergunta',''),h.get('opcoes',[]));continue
        if colaborar.em_grupo(t):colaborar.abre(x,run,t);continue
        if sobra is None:
            sobra,C,why=resta(x,run,T)
            if why:para(x,run,None,why);return run
        try:
            parte={k:v/partes for k,v in sobra.items()}
            with x.c.connection.transaction():ok=despacha(x,run,T,t,parte,C);espera='' if ok else 'O agente está com outros trabalhos'
            if ok and not colaborar.do_colega(t):sobra={k:v-parte[k] for k,v in sobra.items()}
        except HTTPException as e:espera=str(e.detail)[:300]
        if not colaborar.do_colega(t):partes=max(1,partes-1)
        if run['estado']!='Executando':return run
        if espera and t['info'].get('espera')!=espera:muda(x,t,'Espera',info=dict(t['info'],espera=espera))
    return run
VISTAS={}      # partida → (sinal, quando) da última volta deste executor
FOLGA=20       # segundos: mesmo sem novidade, a partida é olhada de novo
def novidades(c):
    """Partidas que têm o que fazer: trabalho que terminou ou parou, prazo vencido, pendência ao concluir ou mudança desde a última volta."""
    R=c.execute("""SELECT r.id,r.project,r.requested_by,r.versao+t.v sinal,t.faz FROM team_runs r JOIN LATERAL (SELECT sum(a.versao) v,bool_or(CASE a.estado
          WHEN 'Trabalhando' THEN j.state IN ('concluído','falhas','cancelado','pausado') OR j.state='aguardando' AND (j.audit->-1 ? 'pausa' AND j.audit->-1->'pausa'->>'tipo'<>'equipe' OR j.audit->-1 ? 'conferir')
          WHEN 'Pessoa' THEN NOT a.pedido ? 'venceu' AND (a.pedido->>'prazo')::timestamptz<=clock_timestamp()
          ELSE a.info->>'memoria'='pendente' OR a.info->'depois'->>'estado' IN ('pendente','espera','rodando') END) faz
        FROM team_tasks a LEFT JOIN jobs j ON j.id=a.job WHERE a.run=r.id) t ON true WHERE r.estado='Executando' ORDER BY r.changed LIMIT 200""").fetchall();now=time.monotonic()
    for k in set(VISTAS)-{r['id'] for r in R}:del VISTAS[k]
    return [r for r in R if r['faz'] or (v:=VISTAS.get(r['id'])) is None or v[0]!=r['sinal'] or now-v[1]>=FOLGA]
def tick(hora=None):
    """Volta do executor: um passo por partida com novidade, cada uma na sua transação."""
    import motor
    for r in motor._mundo(novidades):
        VISTAS[r['id']]=(r['sinal'],time.monotonic())
        try:evo.within(r['project'],r['requested_by'],AREA,lambda x:passo(x,r['id'],hora))
        except HTTPException as e:
            why=f'Quem pediu não pode mais executar: {e.detail}'
            def go(c):
                if n:=c.execute("UPDATE team_runs SET estado='Pausada',motivo=%s WHERE id=%s AND estado='Executando'",(why[:300],r['id'])).rowcount:c.execute("INSERT INTO team_events(run,n,project,tipo,quem,info) SELECT %s,coalesce(max(n)+1,0),%s,'pausada','Plataforma',%s FROM team_events WHERE run=%s",(r['id'],r['project'],Jsonb(dict(motivo=why[:300])),r['id']))
            motor._mundo(go)
        except (Error,KeyError,ValueError,AssertionError,TypeError) as e:print('Partida de equipe:',type(e).__name__,str(e)[:200] if not isinstance(e,Error) else '',flush=True)


# ---------- Comandos ----------
def _minha(x,ident):
    run=linha(x,ident,True);require(x.actor in (run['requested_by'],run['fixo'].get('responsavel')) or x.job=='Operações' or access.row(x.c,x.project,x.actor)['admin'],403,'Quem conduz a partida é quem pediu, a pessoa responsável ou Operações');return run
def controla(x):
    """Pausar, retomar ou cancelar. Pausar guarda cada volta já feita: ao retomar, nada recomeça do zero."""
    x.check('Executar');run=_minha(x,x.num('id',1,10**15));acao=x.pick('acao',('pausar','retomar','cancelar'))
    if 'versao' in x.args:require(x.num('versao',1,10**9)==run['versao'],409,'A partida mudou. Atualize antes de decidir')
    if acao=='pausar':
        require(run['estado']=='Executando',409,'Só dá para pausar o que está andando')
        access.aberta(x.c,lambda:x.c.execute("UPDATE jobs SET state='pausado',slot=NULL,token=NULL,lease=NULL,attempts=CASE WHEN state='executando' THEN greatest(attempts-1,0) ELSE attempts END,audit=audit||%s WHERE code=%s AND tarefa<>'' AND state IN ('fila','executando')",(Jsonb([{'ator':x.actor,'ação':'pausar','partida':True,'utc':evo.now()}]),run['code'])));encerra(x,run,'Pausada',quem=x.actor)
    elif acao=='retomar':
        require(run['estado']=='Pausada',409,'Esta partida não está pausada')
        access.aberta(x.c,lambda:x.c.execute("UPDATE jobs SET state='fila',available=clock_timestamp(),audit=audit||%s WHERE code=%s AND state='pausado' AND (audit->-1->>'partida')='true'",(Jsonb([{'ator':x.actor,'ação':'retomar','utc':evo.now()}]),run['code'])));encerra(x,run,'Executando',quem=x.actor)
    else:
        require(run['estado'] in (*VIVAS,'Parada'),409,'Esta partida já terminou');access.aberta(x.c,lambda:solta(x,run,'A equipe foi cancelada',x.actor))
        for t in tarefas(x,run['id'],True):
            if t['estado'] not in FIM:muda(x,t,'Cancelada')
        encerra(x,run,'Cancelada',quem=x.actor)
    return dict(partida=run['code'],situacao=run['estado'])


# ---------- Minhas atividades ----------
def linhas(o,abertas=False):
    """As tarefas de equipe que a pessoa alcança, no formato das atividades."""
    c=o.c;out=[];R={r['id']:r for r in c.execute("SELECT id,code,estado,requested_by,setor,fixo->>'titulo' titulo,fixo->'versao' v FROM team_runs"+(" WHERE estado IN ('Executando','Pausada')" if abertas else ' ORDER BY id DESC LIMIT 500'))}
    for t in c.execute('SELECT run,tarefa,estado,agente,pedido,versao,changed,spec->>\'nome\' nome FROM team_tasks WHERE run=ANY(%s) ORDER BY run,ordem',(list(R),)):
        r=R[t['run']];p=t['pedido'];s=SITUACAO.get(t['estado']) or ('Aguardando aprovação' if p['faz'] in ('aprovar','corrigir') else 'Com dúvida')
        if t['estado']=='Espera' and r['estado']=='Pausada':s='Pausada'
        out.append(dict(id=f"equipe-{t['run']}.{t['tarefa']}",tipo='Tarefa de equipe',codigo=r['code'],titulo=f"{t['nome']} · {r['titulo']}",setor=r['setor'],agente=t['agente'],solicitante=r['requested_by'],responsavel=r['requested_by'],situacao=s,etapa=t['estado'],prioridade='Média',prazo=p['prazo'] if p else None,movimento=t['changed'].isoformat(),
            versao=str(t['versao']),origem=dict(tela='Equipes de agentes',registro=''),autores=[r['requested_by']],risco='Médio',partida=t['run'],nome_tarefa=t['tarefa'],pedido=p,viva=r['estado'] in VIVAS))
    return out
def _x(o):
    import admin
    return evo.Ctx(o.c,o.org,o.project,o.person,AREA,{},0,admin.log)
def pode(o,a):
    """Decisões desta pessoa nesta tarefa."""
    p=a['pedido']
    if not p or not a['viva'] or o.person not in access.aberta(o.c,lambda:aptos(_x(o),dict(requested_by=a['solicitante']),p,p['exceto'])):return {}
    out={'aprovar':['aprovar','devolver'],'corrigir':['reenviar','devolver'],'escolher':['responder'],'responder':['responder']}[p['faz']];return {k:dict(op=k) for k in out}
def explica(a,k):
    p=a['pedido'];need=lambda rot,ajuda='',**m:dict(texto='obrigatorio',rotulo=rot,ajuda=ajuda,**m)
    if k=='responder':return dict(need(p['pergunta'] or 'Sua resposta',**(dict(opcoes=p['opcoes']) if p['opcoes'] else {})),efeito='A resposta entra no trabalho e a equipe continua.')
    if k=='reenviar':return dict(need('Entrega corrigida','Os itens de regra são conferidos de novo.'),longo=True,efeito='Sua correção vira uma nova versão da entrega.')
    if k=='devolver':return dict(need('O que corrigir'),efeito='A tarefa não começa.' if p['quando']=='antes' else 'O agente recebe o motivo e refaz a entrega.')
    return dict(texto='opcional',rotulo='Comentário',ajuda='Fica no histórico.',efeito={'antes':'A tarefa começa.','durante':'O agente conclui a entrega.'}.get(p['quando'],'Aceita esta versão da entrega. As tarefas que dependem dela podem começar.'))
def detalhe(o,a):
    """O que a pessoa precisa ler antes de decidir."""
    c=o.c;x=_x(o);t=c.execute('SELECT * FROM team_tasks WHERE run=%s AND tarefa=%s',(a['partida'],a['nome_tarefa'])).fetchone();run=linha(x,a['partida']);s=t['spec'];p=t['pedido'] or {};e=t['entrega'];n=lambda q:o.name(q) if q in o.rows else q
    texto=s['descricao']
    for k,v in run['entradas'].items():texto=texto.replace('{'+k+'}',str(v))
    mostra=p.get('mostra') if p.get('mostra') is not None else e['conteudo'] if e else None;I=(e or {}).get('itens') or tarefa.itens(s);R=[]
    if mostra is not None:R.append(dict(titulo='Rascunho' if p.get('quando')=='durante' else f"Entrega · versão {e['versao']}" if e else 'Entrega segurada',conteudo=mostra if isinstance(mostra,(dict,list)) else {'Texto':mostra},execucao=t['job']))
    if t['info'].get('falha'):R.append(dict(titulo='O que faltou',conteudo=t['info']['falha'],execucao=t['job']))
    return dict(pedido=[('Equipe',run['fixo']['titulo']),('Tarefa',s['nome']),('O que fazer',texto),*([('O que decidir',p['pergunta'])] if p.get('faz') in ('aprovar','corrigir') and p.get('pergunta') else [])],criterios=[i['texto']+(': cumprido' if i.get('ok') else ': falta conferir' if e else '') for i in I],resultados=R,pergunta=p.get('pergunta','') if p.get('faz') in ('responder','escolher') else '',motivo='',fontes=[dict(titulo=str(f['fonte']).removeprefix('md:'),versao=f['versao'],trecho='',obrigatoria=False) for f in (e or {}).get('fontes',[])],
        quem=[dict(nome=e['agente'].get('nome') or 'Agente',codigo='',versao=e['agente'].get('versao'),papel=f"{e['modelo']}{', simulado' if e['simulado'] else ''} · {e['custo']}")] if e else [],texto=(json.dumps(e['conteudo'],ensure_ascii=False,indent=1) if isinstance(e['conteudo'],(dict,list)) else e['conteudo']) if e and p.get('faz')=='corrigir' else '',
        linha=[dict(quando=v['created'].isoformat(),quem=n(v['quem']),texto=v['tipo'][:1].upper()+v['tipo'][1:],detalhe=v['info'].get('motivo') or v['info'].get('texto') or '') for v in eventos(x,a['partida']) if v['tarefa'] in ('',a['nome_tarefa'])],feito=[f"A entrega versão {e['versao']} já existe e fica na trilha."] if e else [])
def falta(o,a):
    if not a['pedido']:return {'Trabalhando':'O agente está trabalhando nesta tarefa.','Espera':'Esta tarefa espera a vez dela.'}.get(a['etapa'],'')
    who=access.aberta(o.c,lambda:aptos(_x(o),dict(requested_by=a['solicitante']),a['pedido'],a['pedido']['exceto']));return ('Você pediu este trabalho. ' if o.person==a['solicitante'] and a['pedido']['faz'] in ('aprovar','corrigir') else '')+('Quem responde: '+', '.join(o.name(p) for p in who[:4])+'.' if who else 'Ninguém pode responder agora. Peça a quem administra a fábrica para liberar Aprovar entrega.')


# ---------- Tela ----------
SAY={'Espera':'Espera a vez','Pessoa':'Espera uma pessoa'}
def quadro(x,run):
    T=tarefas(x,run['id']);J=trabalhos(x,T);G=gastos(x,feitos(x,run));por={};P={a['id']:a['nome'] for a in run['fixo']['agentes']};W={}
    import jobs
    for j in x.c.execute("SELECT id,tarefa,state,audit FROM jobs WHERE code=%s AND tarefa<>'' ORDER BY id",(run['code'],)):fin112.add(por.setdefault(j['tarefa'],{}),G[j['id']]['money']);W[j['tarefa']]=j
    rows=[];N={t['tarefa']:t['spec']['nome'] for t in T};ES={t['tarefa']:t['estado'] for t in T}
    for t in T:
        e=t['entrega'];ok=[i for i in (e or {}).get('itens',[]) if i['ok']];why=t['info'].get('espera') or '';j=W.get(t['tarefa'])
        if t['estado']=='Espera' and not why and not gerente.dele(t):why='espera '+', '.join(N[k] for k in antes(t['spec']) if k in N and ES[k] not in FIM) if any(ES.get(k) not in FIM for k in antes(t['spec'])) else 'espera o gerente' if run['fixo']['processo']=='hierarquico' and not t['info'].get('distribuida') and not t['mae'] else ''
        if gerente.dele(t):why=f"{t['info'].get('decisoes',0)} decisão(ões)"
        if t['estado']=='Trabalhando' and j:why=jobs.reason(j) or {'fila':'na fila','pausado':'pausado'}.get(j['state'],'')
        if t['estado']=='Pessoa':why='até '+datetime.fromisoformat(t['pedido']['prazo']).strftime('%d/%m')
        if t['estado'] in ('Falhou','Dispensada','Cancelada'):why=t['info'].get('falha','')
        rows.append([('↳ ' if t['mae'] else '')+t['spec']['nome'],P.get(t['agente']) or 'O gerente escolhe',SAY.get(t['estado'],t['estado'])+(f': {why}' if why else ''),f"{len(ok)} de {len(e['itens'])}" if e else '—',(('Simulado · ' if e['simulado'] else '')+f"versão {e['versao']}") if e else '—',fin112.shown(por.get(t['tarefa'],{}))])
    return T,rows,G
def cartao(x,run):
    """Uma partida: situação, tarefas, custo e entrega."""
    F=evo.field;T,rows,G=quadro(x,run);money,tokens=soma(G);dono=x.actor in (run['requested_by'],run['fixo'].get('responsavel')) or x.job=='Operações';b=dict(id=run['id'],versao=run['versao']);A=[]
    if dono and x.can('Executar'):
        if run['estado']=='Executando':A.append(evo.action('controla','Pausar',acao='pausar',**b))
        if run['estado']=='Pausada':A.append(evo.action('controla','Retomar',acao='retomar',**b))
        if run['estado'] in (*VIVAS,'Parada'):A.append(evo.action('controla','Cancelar',confirm='A equipe para e nada mais é entregue por esta partida.',acao='cancelar',**b))
    if any(t['entrega'] for t in T):A.append(evo.action('entrega','Ver entregas',id=run['id']))
    A.append(evo.action('historia','Ver histórico',id=run['id']))
    if any(t['entrega'] for t in T) and len(run['fixo']['agentes'])>1:A.append(evo.action('contribuicao','Ver o que cada agente acrescentou',id=run['id']))
    de=run['origem'];veio={'demanda':f"Veio da demanda {de.get('demanda')}",'lote':f"Linha {de.get('linha')} de um lote",'api':f"Veio da API, pelo cliente {de.get('cliente')}",'fluxo':'Veio de um fluxo','setor':f"Veio do trabalho {de.get('trabalho')} do setor",'teste':'Execução de teste: teto baixo e nada sai da plataforma'}.get(de.get('de'),'')
    if de.get('repete'):veio=f"Repete {de['repete']} a partir de {next((t['spec']['nome'] for t in T if t['tarefa']==de.get('desde')),'')}"
    V=[dict(id=t['tarefa'],name=t['spec']['nome']) for t in T if not t['mae'] and not gerente.dele(t)] if dono and x.can('Executar') and run['estado'] not in VIVAS and not run['equipe'].startswith('fluxo:') else []
    return evo.card(f"{run['code']} · {run['fixo']['titulo']}",run['motivo'],veio,f"Equipe na versão {run['fixo']['versao']}, por {access.people.label(x.project,run['requested_by'])}",'Entradas: '+'; '.join(f'{k}: {str(v)[:80]}' for k,v in run['entradas'].items()) if run['entradas'] else '',f"Custo até agora: {fin112.shown(money)}. {tokens} tokens",badge=run['estado'],key=run['code'],actions=A,forms=[evo.form('repetir','Repetir a partir de uma tarefa',F('tarefa','Tarefa','text',V,help='O que veio antes é aproveitado, sem refazer.'),extra=dict(id=run['id']))] if V else [],table=evo.table(['Tarefa','Quem faz','Situação','Itens','Entrega','Custo'],rows,'Tarefas de '+run['code']))
def recentes(x,n=20):return x.c.execute('SELECT * FROM team_runs ORDER BY id DESC LIMIT %s',(n,)).fetchall()
def entrega(x):
    """As entregas aceitas de uma partida, com versão, impressão, itens, fontes, agente, modelo e custo."""
    run=linha(x,x.num('id',1,10**15));return dict(partida=run['code'],entregas=[dict(tarefa=t['spec']['nome'],situacao=SAY.get(t['estado'],t['estado']),conteudo=e['conteudo'],versao=e['versao'],hash=e['hash'],itens=[f"{i['texto']}: "+(f"cumprido, {i['por'] or 'conferido'}" if i['ok'] else 'espera uma pessoa' if i['ok'] is None else 'não cumprido. '+i['motivo']) for i in e['itens']],fontes=[f"{f['fonte']}, versão {f['versao']}" for f in e['fontes']] or 'Nenhuma',agente=f"{e['agente'].get('nome')}, versão {e['agente'].get('versao')}",modelo=e['modelo'],custo=e['custo'],simulado=e['simulado'],**(dict(decisao=e['decisao']) if e.get('decisao') else {})) for t in tarefas(x,run['id']) if (e:=t['entrega'])])
def historia(x):
    run=linha(x,x.num('id',1,10**15));T={t['tarefa']:t['spec']['nome'] for t in tarefas(x,run['id'])};n=lambda q:access.people.label(x.project,q)
    return dict(partida=run['code'],linha=[dict(quando=e['created'].isoformat(),quem=n(e['quem']),tarefa=T.get(e['tarefa'],e['tarefa']),fato=e['tipo'],detalhe=e['info'].get('motivo') or e['info'].get('texto') or e['info'].get('decisao') or (f"versão {e['info']['entrega']['versao']}" if 'entrega' in e['info'] else '')) for e in eventos(x,run['id'])])
