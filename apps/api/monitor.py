"""Monitor de agentes: o que cada um fez, com que resultado e onde falhou. Só leitura. Tudo sai dos fatos gravados, e cada número diz a sua conta.
As ações ficam nas telas de origem; daqui sai o endereço delas."""
import csv,io,json
from datetime import datetime,timedelta,timezone
from fastapi import Request
from psycopg.types.json import Jsonb
import access,atividades,falhas,fatos,fin112,listas,obs103,people,profiles83,roster
from catalog import authorize,connect,dict_row,digest,identity,require,router

AREA='Monitor de agentes'
PERIODOS={'1':'Últimas 24 horas','7':'Últimos 7 dias','30':'Últimos 30 dias','90':'Últimos 90 dias'}
# nome: (mínimo, máximo, padrão, pergunta)
LIMITES=dict(falhas=(2,20,3,'Falhas seguidas, em atividades diferentes'),repeticoes=(2,20,3,'Vezes que a mesma entrada pode dar o mesmo resultado'),horas=(1,168,24,'Em quantas horas contar a repetição'),
    minutos=(1,1440,30,'Minutos de trabalho em uma tentativa'),fila=(1,10080,60,'Minutos de espera antes de começar'),queda=(5,100,20,'Pontos de queda na aprovação'),amostra=(3,100,5,'Casos para um número deixar de ser amostra pequena'),intervalo=(1,168,6,'Horas até repetir o mesmo aviso'))
SITUACOES=(*fatos.FASES,'Pausado','Encerrando','Inativo')
FIM=('entregue','esgotada','cancelada','transferida','encerrada','respondida')
COMECO=('iniciada','retomada')
PARA=('entregue','pergunta','falhou','esgotada','pausada','bloqueada','cancelada','transferida','laço','respondida')
CAUSAS=(('Prazo de posse expirado','O executor parou ou reiniciou no meio do trabalho.'),('Permissão retirada','Quem pediu perdeu o acesso antes da entrega.'),('Avaliar acesso','Uma regra aprovada mudou, ou quem pediu perdeu o acesso.'),('Interrompida depois','O trabalho parou depois de gravar o resultado e volta do ponto gravado.'),
    ('fora do kit','O agente tentou usar uma ferramenta que o kit dele não tem.'),('simulada','Falha pedida por um ensaio.'),('Pacote alterado','O resultado não corresponde ao pedido que saiu da fila.'),('parada de emergência','Há uma parada de emergência em vigor.'),('Fonte','A fonte obrigatória não estava disponível.'),('Limite','O limite de passos, prazo ou uso foi atingido.'))
causa=lambda t:next((why for part,why in (*((f['causa'],f"{f['causa']} {f['saida']}") for f in falhas.CATALOGO.values()),*CAUSAS) if part.casefold() in t.casefold()),'Sem causa provável. Veja os registros técnicos.')


def limites(c):
    r=c.execute("SELECT info->'limites' l FROM admin_log WHERE area=%s AND action='limites' ORDER BY seq DESC LIMIT 1",(AREA,)).fetchone();return {k:(r and r['l'] or {}).get(k,v[2]) for k,v in LIMITES.items()}
def define(o,args):
    require(o.admin or o.role=='Operações',403,'Só Operações e quem administra mudam estes limites');require(set(args)==set(LIMITES),422,'Preencha todos os limites');bad={k:f'Use de {v[0]} a {v[1]}' for k,v in LIMITES.items() if type(args[k]) is not int or not v[0]<=args[k]<=v[1]}
    if bad:listas.wrong(**bad)
    import admin;admin.log(o.c,o.org,o.person,AREA,'limites',dict(limites=args));return dict(limites=args)


# ---------- Números ----------
# Junta primeiro por atividade: contar atividades diferentes direto ordenava o histórico inteiro em disco.
RESUMO="""SELECT agente,sum(r)::int recebidas,sum(e)::int concluidas,sum(t)::int tentativas,sum(f)::int falhas,sum(d)::int devolucoes,sum(p)::int duvidas,sum(c)::int canceladas,sum(z)::int esgotadas,sum(n)::int fatos,min(u) primeiro FROM
    (SELECT agente,atividade,bool_or(fato='atribuída')::int r,bool_or(fato='entregue')::int e,count(*) FILTER(WHERE fato='iniciada') t,count(*) FILTER(WHERE fato IN ('falhou','esgotada')) f,count(*) FILTER(WHERE fato='devolvida') d,
        count(*) FILTER(WHERE fato='pergunta') p,bool_or(fato='cancelada')::int c,bool_or(fato='esgotada')::int z,count(*) n,min(utc) u FROM agent_facts WHERE tipo<>'Conversa' AND {} GROUP BY agente,atividade) x GROUP BY agente"""
# Uma linha por entrega decidida. Devolvida uma vez conta como devolvida, mesmo que alguém tenha aceitado antes.
DECIDIDAS="""SELECT agente,atividade,max(versao) versao,bool_or(fato IN ('devolvida','reprovada')) voltou,max(n) n,max(utc) utc FROM agent_facts WHERE fato IN ('aceita','devolvida','reprovada') AND {} GROUP BY agente,atividade"""
def onde(agente,de,ate,versao=None):
    w,v=['utc>=%s','utc<%s'],[de,ate]
    if agente:w.append('agente=%s');v.append(agente)
    if versao:w.append('versao=%s');v.append(versao)
    return ' AND '.join(w),v
def periodo(k):
    require(k in PERIODOS,422,'Período inválido');now=datetime.now(timezone.utc);return now-timedelta(days=int(k)),now
def cartao(chave,rotulo,valor,n,tipo,formula,lim,nota=''):
    """Sem caso não há número: "sem dado", nunca zero."""
    return dict(chave=chave,rotulo=rotulo,valor=valor if n else None,amostra=n,tipo=tipo,formula=formula,pequena=0<n<lim['amostra'],nota=nota)
def ativo(c,agente,de,ate,versao=None):
    """Tempo com trabalho nas mãos. Duas atividades ao mesmo tempo contam uma vez só."""
    r=c.execute(f"""WITH f AS (SELECT utc,fato,lead(utc) OVER(PARTITION BY atividade ORDER BY n) prox FROM agent_facts WHERE agente=%s AND utc>=%s-interval '1 day' AND utc<%s AND {'versao=%s AND' if versao else ''} (fato=ANY(%s) OR fato=ANY(%s)) AND NOT (fato='retomada' AND fase<>'Trabalhando')),
        g AS (SELECT range_agg(tstzrange(greatest(utc,%s),greatest(least(coalesce(prox,%s),%s),greatest(utc,%s)))) m FROM f WHERE fato=ANY(%s))
        SELECT coalesce(sum(extract(epoch FROM upper(r)-lower(r))),0)::float8 s FROM g,unnest(g.m) r""",(agente,de,ate,*([versao] if versao else []),list(COMECO),list(PARA),de,ate,ate,de,list(COMECO))).fetchone();return r['s']
def custo(o,agente,rotulo,de,ate):
    """Só o que a conta de custos registrou para este agente. O motor local das execuções não registra preço."""
    if not o.custo:return None,0,'Seu perfil não vê custos.'
    import evo
    x=evo.Ctx(o.c,o.org,o.project,o.person,fin112.AREA,{},0,None);names=[agente,rotulo];read=lambda area,kind,path:{(i:=r['info'])['id']:i for r in o.c.execute(f"SELECT DISTINCT ON (info->>'id') info FROM admin_log WHERE area=%s AND info@>%s AND info->%s->>%s=ANY(%s) ORDER BY info->>'id',seq DESC",(area,Jsonb(dict(kind=kind,evo=1,project=o.project,env=evo.ENV)),*path,names))}
    x._cache[obs103.AREA,'requisicao']=read(obs103.AREA,'requisicao',('refs','agente'));x._cache[fin112.AREA,'reserva']=read(fin112.AREA,'reserva',('scope','Agente'));R=[r for r in fin112.ledger(x) if de.timestamp()<=r['ts']<ate.timestamp()];money={}
    for r in R:fin112.add(money,r['money'])
    free=sum(bool(r['unknown']) for r in R);return (fin112.fmt(money) if money else None),len(R),f'{free} chamada(s) sem preço cadastrado.' if free else ''
def numeros(o,agente,de,ate,lim,versao=None,rotulo='',desde=None):
    c=o.c;w,v=onde(agente,de,ate,versao);r=c.execute(RESUMO.format(w),v).fetchone() or dict(recebidas=0,concluidas=0,tentativas=0,falhas=0,devolucoes=0,duvidas=0,canceladas=0,esgotadas=0,fatos=0,primeiro=None)
    q=c.execute(f"SELECT count(*)::int n,count(*) FILTER(WHERE voltou)::int voltou FROM ({DECIDIDAS.format(w)}) d",v).fetchone()
    t=c.execute(f"""SELECT count(*)::int n,avg(s)::float8 media FROM (SELECT extract(epoch FROM max(utc) FILTER(WHERE fato='entregue')-min(utc) FILTER(WHERE fato='iniciada')) s FROM agent_facts WHERE {w} GROUP BY atividade) x WHERE s IS NOT NULL""",v).fetchone()
    on=ativo(c,agente,de,ate,versao);first=c.execute('SELECT min(utc) u FROM agent_facts WHERE agente=%s'+(' AND versao=%s' if versao else ''),(agente,*([versao] if versao else []))).fetchone()['u'];span=max(0,(ate-max(de,first)).total_seconds()) if first else 0
    ended=r['concluidas']+r['canceladas']+r['esgotadas'];K=lambda *a,**k:cartao(*a,lim,**k)
    out=[K('recebidas','Atividades recebidas',r['recebidas'],r['fatos'] and max(r['recebidas'],1),'numero','Atividades diferentes atribuídas ao agente no período. Uma nova tentativa não conta de novo.'),
        K('concluidas','Concluídas',r['concluidas'],r['fatos'] and max(r['recebidas'],r['concluidas'],1),'numero','Atividades diferentes com resultado entregue no período.'),
        K('conclusao','Taxa de conclusão',r['concluidas']/ended if ended else None,ended,'parte','Concluídas ÷ (concluídas + canceladas + com tentativas esgotadas).'),
        K('falhas','Tentativas com falha',r['falhas'],r['tentativas'],'numero','Tentativas que terminaram em erro, entre todas as tentativas do período.'),
        K('primeira','Aprovadas na primeira entrega',(q['n']-q['voltou'])/q['n'] if q['n'] else None,q['n'],'parte','Entregas aceitas sem nenhuma devolução ÷ entregas que uma pessoa decidiu.'),
        K('devolucoes','Devoluções',r['devolucoes'],q['n'],'numero','Vezes que uma pessoa ou o verificador devolveu uma entrega.'),
        K('medio','Tempo médio por atividade',t['media'],t['n'],'duracao','Do começo da primeira tentativa até a entrega. Média das concluídas.'),
        K('ativo','Tempo trabalhando',on,r['tentativas'],'duracao','Soma do tempo com uma tentativa em curso. Atividades ao mesmo tempo contam uma vez.')]
    if not versao:out.append(K('ocioso','Tempo sem trabalhar',max(0,span-on),r['fatos'] and max(r['tentativas'],1),'duracao','Tempo do período, desde o primeiro fato do agente, menos o tempo trabalhando.'))
    if not versao:
        money,n,note=custo(o,agente,rotulo,de,ate);out.append(cartao('custo','Custo',money,n if money else 0,'texto','Soma das chamadas de IA registradas com o nome deste agente. O motor local das execuções não registra preço.',lim,note))
    return out


# ---------- Laços e alertas ----------
def lacos(c,lim,agente=None,de=None):
    """Regras explicadas: cada alerta traz os fatos e o limite. Mesmo resultado para pedidos diferentes é trabalho normal."""
    since=de or datetime.now(timezone.utc)-timedelta(hours=lim['horas']);who='AND agente=%s' if agente else '';arg=[agente] if agente else [];out=[]
    # Janela que anda: as N entregas iguais precisam caber nas horas do limite.
    for r in c.execute(f"""SELECT agente,demanda,max(vezes)::int vezes,max(utc) utc,min(utc) desde,array_agg(DISTINCT atividade) atividades FROM (SELECT *,count(*) OVER(PARTITION BY agente,coalesce(demanda,atividade),info->>'entrada',info->>'resultado') vezes,
            utc-lag(utc,%s) OVER(PARTITION BY agente,coalesce(demanda,atividade),info->>'entrada',info->>'resultado' ORDER BY n) janela FROM agent_facts WHERE fato='entregue' AND info ? 'resultado' AND utc>=%s-make_interval(hours=>%s) {who}) x
            GROUP BY agente,demanda,info->>'entrada',info->>'resultado' HAVING bool_or(janela<=make_interval(hours=>%s) AND utc>=%s)""",(lim['repeticoes']-1,since,lim['horas'],*arg,lim['horas'],since)):
        out.append(dict(agente=r['agente'],regra='Mesma entrada, mesmo resultado',titulo='O trabalho se repete sem mudar',fatos=[f"{r['vezes']} entregas iguais"+(f" em {r['demanda']}" if r['demanda'] else ''),f"Entrada e resultado com a mesma impressão"],limite=f"{lim['repeticoes']} vezes em {lim['horas']} hora(s)",desde=r['desde'],quando=r['utc'],atividade=r['atividades'][-1],marca=f"igual|{r['demanda'] or r['atividades'][-1]}"))
    for r in c.execute(f"SELECT agente,atividade,demanda,texto,utc,info,n FROM agent_facts WHERE fato='laço' AND utc>=%s {who} ORDER BY n DESC LIMIT 200",(since,*arg)):
        round_=r['info'].get('regra')=='devoluções';out.append(dict(agente=r['agente'],regra='Devoluções seguidas' if round_ else 'Delegação circular',titulo='O trabalho voltou vezes demais' if round_ else 'A tarefa voltaria para quem já passou por ela',fatos=[r['texto']],limite=f"{r['info']['limite']} devoluções seguidas" if round_ else 'Nenhuma volta permitida',desde=r['utc'],quando=r['utc'],atividade=r['atividade'],marca=f"laco|{r['n']}"))
    return out
def alertas(c,lim,agente=None,estado=None):
    """O que merece atenção agora."""
    now=datetime.now(timezone.utc);out=[dict(x,tipo='Repetição') for x in lacos(c,lim,agente)];who='AND f.agente=%s' if agente else '';arg=[agente] if agente else []
    for r in c.execute(f"""SELECT f.agente,count(*)::int n,count(DISTINCT f.atividade)::int a,min(f.utc) desde,max(f.utc) quando,(array_agg(f.atividade ORDER BY f.n DESC))[1] atividade,(array_agg(f.texto ORDER BY f.n DESC))[1] texto FROM agent_facts f
            LEFT JOIN (SELECT agente,max(n) k FROM agent_facts WHERE fato='entregue' GROUP BY agente) e ON e.agente=f.agente WHERE f.fato IN ('falhou','esgotada') AND f.n>coalesce(e.k,0) AND f.utc>now()-interval '7 days' {who} GROUP BY f.agente""",arg):
        if r['n']>=lim['falhas'] and r['a']>1:out.append(dict(agente=r['agente'],tipo='Falhas seguidas',regra='Falhas sem nenhuma entrega no meio',titulo=f"{r['n']} falhas seguidas",fatos=[f"{r['n']} tentativas com erro em {r['a']} atividades",'Última: '+r['texto']],limite=f"{lim['falhas']} falhas",desde=r['desde'],quando=r['quando'],atividade=r['atividade'],marca='falhas'))
    for a,rows in (estado if estado is not None else fatos.abertas(c)).items():
        if agente and a!=agente:continue
        for r in rows:
            age=(now-r['utc']).total_seconds()/60
            if r['fato']=='esgotada':out.append(dict(agente=a,tipo='Repetição',regra='Tentativas esgotadas',titulo='O agente tentou até o limite e parou',fatos=[f"{r['tentativa'] or 1} tentativa(s) em {r['demanda'] or 'uma tarefa'}",r['texto']],limite='3 tentativas',desde=r['utc'],quando=r['utc'],atividade=r['atividade'],marca='esgotada|'+r['atividade']))
            elif r['fase']=='Recebendo' and age>=lim['fila']:out.append(dict(agente=a,tipo='Fila parada',regra='Espera para começar',titulo='Trabalho parado na fila do agente',fatos=[f"{r['demanda'] or r['tipo']} espera há {int(age)} minuto(s)"],limite=f"{lim['fila']} minuto(s)",desde=r['utc'],quando=r['utc'],atividade=r['atividade'],marca='fila|'+r['atividade']))
        busy=[r['atividade'] for r in rows if r['fase'] in fatos.ATIVAS]
        for r in c.execute("SELECT atividade,demanda,max(utc) utc,max(tentativa) t FROM agent_facts WHERE atividade=ANY(%s) AND agente=%s AND fato='iniciada' GROUP BY 1,2 HAVING max(utc)<now()-make_interval(mins=>%s)",(busy,a,lim['minutos'])) if busy else []:
            out.append(dict(agente=a,tipo='Repetição',regra='Tempo além do limite',titulo='A tentativa passou do tempo',fatos=[f"{r['demanda'] or 'Tarefa'} em curso há {int((now-r['utc']).total_seconds()/60)} minuto(s), na tentativa {r['t'] or 1}"],limite=f"{lim['minutos']} minuto(s) por tentativa",desde=r['utc'],quando=r['utc'],atividade=r['atividade'],marca='tempo|'+r['atividade']))
    k=lim['amostra']
    for r in c.execute(f"""SELECT agente,avg((NOT voltou)::int) FILTER(WHERE p<=%s)::float8 agora,avg((NOT voltou)::int) FILTER(WHERE p>%s)::float8 antes,max(utc) quando,min(utc) FILTER(WHERE p<=%s) desde,(array_agg(atividade ORDER BY p))[1] atividade FROM
            (SELECT *,row_number() OVER(PARTITION BY agente ORDER BY n DESC) p FROM ({DECIDIDAS.format("utc>now()-interval '90 days'"+(' AND agente=%s' if agente else ''))}) d) x WHERE p<=%s GROUP BY agente HAVING count(*)=%s""",(k,k,k,*arg,2*k,2*k)):
        fall=round((r['antes']-r['agora'])*100)
        if fall>=lim['queda']:out.append(dict(agente=r['agente'],tipo='Queda de qualidade',regra='Aprovação na primeira entrega em queda',titulo='O agente está sendo mais devolvido',fatos=[f"Últimas {k} entregas decididas: {r['agora']:.0%} aprovadas de primeira",f"As {k} anteriores: {r['antes']:.0%}"],limite=f"queda de {lim['queda']} pontos",desde=r['desde'],quando=r['quando'],atividade=r['atividade'],marca='queda'))
    return sorted(out,key=lambda x:x['quando'],reverse=True)


# ---------- Quem ----------
def olhar(c,project,person):
    o=atividades.Olhar(c,project,person);atividades._zona.set(people.factory(project).zone);r=access.row(c,project,person);o.custo='Ver custo' in access.effective(c,r,resource='demandas');o.gere='Editar' in access.effective(c,r,resource='agentes');return o
def quadro(o):
    """Agentes que a pessoa alcança, com lugar e responsável."""
    pool={k:r for k,r in roster.roster(o.c,o.org,o.project).items() if r['status'] not in ('Rascunho','Em avaliação')};where=roster.placed(o.c,pool);nodes=o.every(lambda:roster.sectors(o.c));return pool,where,nodes
def acha(o,args):
    k=args.get('id');require(isinstance(k,str) and len(k)<=80,422,'Escolha um agente');pool,where,nodes=quadro(o);require(k in pool,404,'Agente não encontrado');return pool[k],where.get(k,''),nodes,pool
ORDENS=dict(nome='nome',situacao=lambda x:SITUACOES.index(x['situacao']),desde='desde',concluidas='concluidas',falhas='falhas',qualidade='qualidade',alertas='alertas')
def lista(o,args):
    p=listas.Pedido(args,ORDENS,dict(periodo=tuple(PERIODOS),situacao=None,setor=None,responsavel=None,alerta=('sim',)),'nome');de,ate=periodo(p.filters.pop('periodo','7'));c=o.c;pool,where,nodes=quadro(o);lim=limites(c)
    w,v=onde(None,de,ate);N={r['agente']:r for r in c.execute(RESUMO.format(w),v)};Q={r['agente']:r for r in c.execute(f"SELECT agente,count(*)::int n,count(*) FILTER(WHERE voltou)::int voltou FROM ({DECIDIDAS.format(w)}) d GROUP BY agente",v)}
    S,B=fatos.abertas(c),fatos.breves(c);A={}
    for a in alertas(c,lim,estado=S):A.setdefault(a['agente'],[]).append(a)
    rows=[]
    for k,r in pool.items():
        n,q=N.get(k),Q.get(k);sit,top=fatos.situacao(r['status'],S.get(k),B.get(k));place=where.get(k,'')
        rows.append(dict(id=k,nome=r['label'],codigo=r['code'],funcao=r['function'],setor=place,setor_nome=(nodes.get(place) or {}).get('name',''),responsavel=r['human'],responsavel_nome=o.name(r['human']),situacao=sit,desde=top and top['utc'],atividade=top and (top['demanda'] or top['tipo']),atividade_id=top and top['atividade'],fase=top and top['texto'],abertas=len(S.get(k,[])),
            concluidas=n['concluidas'] if n else None,tentativas=n['tentativas'] if n else 0,falhas=n['falhas'] if n and n['tentativas'] else None,qualidade=(q['n']-q['voltou'])/q['n'] if q else None,decididas=q['n'] if q else 0,pequena=bool(q and q['n']<lim['amostra']),alertas=len(A.get(k,[])),alerta=A[k][0]['titulo'] if k in A else ''))
    same=lambda k:lambda x,v:x[k]==v;out=listas.recorte(p,rows,'id',ORDENS,('nome','codigo','funcao','setor_nome'),dict({k:same(k) for k in ('situacao','setor','responsavel')},alerta=lambda x,v:x['alertas']>0))
    pick=lambda k,n:sorted((dict(id=i,nome=m) for i,m in {x[k]:x[n] for x in rows if x[k]}.items()),key=lambda x:listas.folded(x['nome']))
    return dict(out,opcoes=dict(periodo=[dict(id=k,nome=v) for k,v in PERIODOS.items()],situacao=[s for s in dict.fromkeys(SITUACOES) if any(x['situacao']==s for x in rows)],setor=pick('setor','setor_nome'),responsavel=pick('responsavel','responsavel_nome'),alerta=[dict(id='sim',nome='Com alerta')]),agora=ate,retencao=fatos.RETENCAO,ajusta=o.admin or o.role=='Operações')


# ---------- Um agente ----------
def acoes(o,r):
    """O que a pessoa pode fazer, com o efeito. A gravação é da tela de origem, com as regras dela."""
    on=o.gere and r['status'] in ('Ativo','Pausado','Encerrando');why='' if o.gere else 'Seu perfil só consulta os agentes.';out=[]
    if r['status']=='Ativo':out.append(dict(id='pausar',nome='Pausar',efeito='Ele para agora e pode voltar depois. O que está na fila espera.',onde='agente',pode=on,motivo=why))
    if r['status']=='Pausado':out.append(dict(id='retomar',nome='Retomar',efeito='Ele volta a receber trabalho, depois do exercício.',onde='agente',pode=on,motivo=why))
    out+=[dict(id='transferir',nome='Passar trabalhos',efeito='As atividades abertas vão para outro agente da mesma função.',onde='agente',pode=on,motivo=why),dict(id='corrigir',nome='Propor correção do cadastro',efeito='Abre o cadastro. A mudança vira uma versão nova, com exercício antes de valer.',onde='agente',pode=on,motivo=why)]
    return out
def linha(o,r,titles):return dict(id=r['atividade'],tipo=r['tipo'],demanda=r['demanda'],titulo=titles.get(r['demanda']) or '',desde=r['utc'],fase=r['fase'],fato=r['texto'],tentativa=r['tentativa'])
def titulos(c,codes):
    codes=[x for x in set(codes) if x];return {r['code']:r['t'] for r in c.execute("SELECT DISTINCT ON (code) code,left(event->'content'->>'problema',160) t FROM demand_events WHERE code=ANY(%s) ORDER BY code,version DESC",(codes,))} if codes else {}
def ver(o,args):
    campos(args,('id',),('periodo',));r,node,nodes,pool=acha(o,args);k=r['id'];de,ate=periodo(args.get('periodo') or '7');lim=limites(o.c);S={k:v for k,v in fatos.abertas(o.c).items() if k==r['id']};B=fatos.breves(o.c);sit,top=fatos.situacao(r['status'],S.get(k),B.get(k));boss=pool.get(r['superior']) or (r['superior'] and o.every(lambda:roster.roster(o.c,o.org,o.project)).get(r['superior'])) or {}
    T=titulos(o.c,[x['demanda'] for x in S.get(k,[])]);start=top and o.c.execute("SELECT max(utc) u FROM agent_facts WHERE atividade=%s AND agente=%s AND fato='iniciada'",(top['atividade'],k)).fetchone()['u']
    versions=[x['versao'] for x in o.c.execute('SELECT DISTINCT versao FROM agent_facts WHERE agente=%s AND versao IS NOT NULL ORDER BY versao DESC LIMIT 20',(k,))]
    return dict(id=k,nome=r['label'],codigo=r['code'],funcao=r['function'],nivel=r['level'],versao=r['version'],cadastro=r['status'],situacao=sit,fato=top and top['texto'],desde=top and top['utc'],comecou=start if top and top['fase'] in fatos.ATIVAS else None,setor=(nodes.get(node) or {}).get('name',''),responsavel=o.name(r['human']),chefe=boss.get('label',''),
        abertas=[linha(o,x,T) for x in sorted(S.get(k,[]),key=lambda x:-x['n'])[:20]],total_abertas=len(S.get(k,[])),numeros=numeros(o,k,de,ate,lim,rotulo=r['label']),de=de,ate=ate,periodo=args.get('periodo') or '7',alertas=[publica(a) for a in alertas(o.c,lim,k,S)],acoes=acoes(o,r),
        versoes=versions,colegas=[dict(id=x['id'],nome=x['label']) for x in pool.values() if x['id']!=k and x['function']==r['function']][:100],exporta=o.exporta,retencao=fatos.RETENCAO,periodos=[dict(id=a,nome=b) for a,b in PERIODOS.items()],amostra=lim['amostra'])
publica=lambda a:{k:v for k,v in a.items() if k not in ('marca',)}
def campos(args,need,maybe=()):require(set(need)<=set(args)<=set(need)|set(maybe),422,'Verifique os campos')


ATIVIDADE="""SELECT atividade id,min(tipo) tipo,max(demanda) demanda,max(execucao) execucao,max(versao) versao,min(utc) FILTER(WHERE fato='atribuída') recebida,min(utc) FILTER(WHERE fato='iniciada') comecou,max(utc) FILTER(WHERE fato='entregue') entregue,max(utc) ultima,
    count(*) FILTER(WHERE fato='iniciada')::int tentativas,count(*) FILTER(WHERE fato IN ('falhou','esgotada'))::int falhas,count(*) FILTER(WHERE fato='devolvida')::int devolucoes,extract(epoch FROM max(utc) FILTER(WHERE fato='entregue')-min(utc) FILTER(WHERE fato='iniciada'))::float8 duracao,
    CASE WHEN bool_or(fato='reprovada') THEN 'Reprovada' WHEN bool_or(fato='devolvida') THEN 'Devolvida' WHEN bool_or(fato='aceita') THEN 'Aceita' ELSE '' END decisao,(array_agg(de ORDER BY n DESC) FILTER(WHERE fato IN ('aceita','devolvida','reprovada')))[1] quem,
    (array_agg(fase ORDER BY n DESC) FILTER(WHERE fase IS NOT NULL AND marca<>'fim'))[1] fase,(array_agg(fato ORDER BY n DESC) FILTER(WHERE fase IS NOT NULL AND marca<>'fim'))[1] fato,min(coalesce(demanda,''))||' '||min(tipo) texto FROM agent_facts WHERE agente=%s AND tipo<>'Conversa' AND utc>=%s AND utc<%s GROUP BY atividade"""
RESULTADO={'transferida':'Passada adiante','cancelada':'Cancelada','respondida':'Dúvida respondida','encerrada':'Encerrada sem decisão','reprovada':'Reprovada','devolvida':'Devolvida','aceita':'Aceita','esgotada':'Tentativas esgotadas'}
RESULTADOS=dict(aberta="fase<>ALL(ARRAY['Passando','Concluindo','Conversando','Ocioso'])",entregue='entregue IS NOT NULL',falha='falhas>0',devolvida='devolucoes>0',duvida="fase='Com dúvida'")
def executadas(o,args):
    k=args.pop('id',None);per=args.pop('periodo','7');r,*_=acha(o,dict(id=k));de,ate=periodo(per);p=listas.Pedido(args,dict(ultima='ultima',duracao='duracao',tentativas='tentativas'),dict(resultado=tuple(RESULTADOS)),'-ultima')
    d=listas.consulta(o.c,p,ATIVIDADE,(k,de,ate),'id',dict(ultima='ultima',duracao='duracao',tentativas='tentativas'),('texto',),[(RESULTADOS[v],()) for v in p.filters.values()]);T=titulos(o.c,[x['demanda'] for x in d['itens']])
    ids=[x['execucao'] for x in d['itens'] if x['execucao']];F={r['execucao']:r['n'] for r in o.c.execute("SELECT execucao,count(*)::int n FROM files WHERE execucao=ANY(%s) GROUP BY execucao",(ids,))} if ids else {}
    for x in d['itens']:x.update(titulo=T.get(x['demanda'],''),arquivos=F.get(x['execucao'],0),quem=o.name(x['quem']) if x['quem'] in o.rows else 'verificador automático' if x['quem']=='verificador' else '',situacao=RESULTADO.get(x['fato']) or x['fase']);x.pop('texto')
    return dict(d,opcoes=dict(resultado=[dict(id='aberta',nome='Em aberto'),dict(id='entregue',nome='Com entrega'),dict(id='falha',nome='Com falha'),dict(id='devolvida',nome='Devolvidas'),dict(id='duvida',nome='Com dúvida')]))


def dizer(o,pool,x):
    """Um fato em palavras, com nome no lugar da chave."""
    def nome(v):
        if not v:return ''
        return pool[v]['label'] if v in pool else o.name(v) if v in o.rows else {'orquestrador':'Orquestrador','verificador':'Verificador automático'}.get(v,'')
    ms=x['info'].get('ms');return dict(n=x['n'],quando=x['utc'],fato=x['fato'],fase=x['fase'],marca=x['marca'],nivel=x['nivel'],texto=x['texto'],de=nome(x['de']),para=nome(x['para']),agente=nome(x['agente']),tentativa=x['tentativa'],demanda=x['demanda'],execucao=x['execucao'],atividade=x['atividade'],ms=round(ms) if isinstance(ms,(int,float)) else None)
def passos(o,args):
    campos(args,('id','atividade'));r,_,_,pool=acha(o,args);key=args['atividade'];require(isinstance(key,str) and len(key)<=160,422,'Escolha uma atividade')
    rows=o.c.execute('SELECT * FROM agent_facts WHERE atividade=%s ORDER BY n LIMIT 501',(key,)).fetchall();require(any(x['agente']==r['id'] for x in rows),404,'Atividade não encontrada');code=next((x['demanda'] for x in rows if x['demanda']),None);run=next((x['execucao'] for x in rows if x['execucao']),None)
    files=[dict(id=str(f['id']),nome=f['nome']) for f in o.c.execute("SELECT id,nome FROM files WHERE (execucao=%s OR pedido::text=%s) AND (%s OR sensibilidade='Interna') ORDER BY criado LIMIT 20",(run,key.removeprefix('arquivo-') if key.startswith('arquivo-') else '',o.restrita))]
    return dict(atividade=key,tipo=rows[0]['tipo'],demanda=code,titulo=titulos(o.c,[code]).get(code,''),passos=[dizer(o,pool,x) for x in rows[:500]],cortada=len(rows)>500,arquivos=files,abrir=key if not key.startswith('conversa-') else '')
def erros(o,args):
    campos(args,('id',),('periodo','pagina'));r,_,_,pool=acha(o,args);de,ate=periodo(args.get('periodo') or '7');page=args.get('pagina',1);require(type(page) is int and 1<=page<=100000,422,'Página inválida');k=r['id'];lim=limites(o.c)
    rows=o.c.execute("""SELECT f.*,count(*) OVER()::int total,(SELECT row_to_json(p) FROM (SELECT fato,texto,utc,tentativa FROM agent_facts q WHERE q.org=f.org AND q.atividade=f.atividade AND q.n>f.n AND q.fato=ANY(%s) ORDER BY q.n LIMIT 1) p) depois
        FROM agent_facts f WHERE f.agente=%s AND f.utc>=%s AND f.utc<%s AND f.nivel='Erro' ORDER BY f.n DESC LIMIT 25 OFFSET %s""",(['iniciada','retomada','cancelada','transferida','esgotada'],k,de,ate,(page-1)*25)).fetchall();total=rows[0]['total'] if rows else 0
    DEPOIS={'iniciada':'Nova tentativa','retomada':'Uma pessoa mandou de volta para a fila','cancelada':'Foi cancelada','transferida':'Passou para outro agente','esgotada':'Parou: tentativas esgotadas'}
    return dict(itens=[dict(dizer(o,pool,x),causa=causa(x['texto']),depois=(DEPOIS[x['depois']['fato']]+(f" {x['depois']['tentativa']}" if x['depois']['fato']=='iniciada' and x['depois']['tentativa'] else '')) if x['depois'] else 'Nada foi feito ainda') for x in rows],total=total,pagina=page,paginas=max(1,-(-total//25)),lacos=[publica(a) for a in lacos(o.c,lim,k,de)+[a for a in alertas(o.c,lim,k) if a['regra'] in ('Tentativas esgotadas','Tempo além do limite')]],regras=regras(lim))
def regras(lim):return [f"Mesma entrada e mesmo resultado {lim['repeticoes']} vezes em {lim['horas']} hora(s).",'Tarefa delegada de volta para quem já passou por ela.','Tentativas esgotadas: 3 por atividade.',f"Tentativa com mais de {lim['minutos']} minuto(s)."]
def qualidade(o,args):
    campos(args,('id',),('periodo',));r,_,_,pool=acha(o,args);de,ate=periodo(args.get('periodo') or '30');k=r['id'];lim=limites(o.c);w,v=onde(k,de,ate)
    byv=o.c.execute(f"SELECT coalesce(versao,1) versao,count(*)::int decididas,count(*) FILTER(WHERE voltou)::int voltaram FROM ({DECIDIDAS.format(w)}) d GROUP BY 1 ORDER BY 1 DESC LIMIT 50",v).fetchall();more={x['versao']:x for x in o.c.execute(f"SELECT coalesce(versao,1) versao,count(DISTINCT atividade) FILTER(WHERE fato='entregue')::int concluidas,count(*) FILTER(WHERE fato='iniciada')::int tentativas,count(*) FILTER(WHERE fato IN ('falhou','esgotada'))::int falhas,min(utc) desde FROM agent_facts WHERE {w} GROUP BY 1",v)}
    back=o.c.execute(f"SELECT * FROM agent_facts WHERE {w} AND fato IN ('devolvida','reprovada') ORDER BY n DESC LIMIT 25",v).fetchall()
    # O motivo está na decisão de origem. Só aparece para quem alcança a demanda.
    codes=[x['demanda'] for x in back if x['info'].get('demanda')];why={(x['code'],x['version']):x['r'] for x in o.c.execute("SELECT code,version,left(event->>'reason',300) r FROM demand_events WHERE code=ANY(%s) AND event->>'action' IN ('Devolver','Rejeitar')",(codes,))} if codes else {};import evo
    cards=[e for e in profiles83.state(o.c,o.project)['evaluation'].values() if e['agent']==k and de.timestamp()<=e['at']<ate.timestamp()]
    return dict(versoes=[dict(versao=n,atual=n==r['version'],desde=x['desde'],concluidas=x['concluidas'],tentativas=x['tentativas'],falhas=x['falhas'],decididas=(q:=next((y for y in byv if y['versao']==n),dict(decididas=0,voltaram=0)))['decididas'],primeira=(q['decididas']-q['voltaram'])/q['decididas'] if q['decididas'] else None,pequena=0<q['decididas']<lim['amostra']) for n,x in sorted(more.items(),reverse=True)],
        devolucoes=[dict(dizer(o,pool,x),motivo=evo.mask(why.get((x['demanda'],x['info'].get('demanda')),''))) for x in back],avaliacoes=[dict(titulo=profiles83.EXERCISES.get(e['exercise'],{}).get('title',e['exercise']),nota=e['score'],quando=datetime.fromtimestamp(e['at'],timezone.utc)) for e in sorted(cards,key=lambda e:e['at'],reverse=True)[:25]],amostra=lim['amostra'])


def filtro_registros(o,args):
    r,_,_,pool=acha(o,args);de,ate=periodo(args.get('periodo') or '7');w,v=onde(r['id'],de,ate);text=args.get('texto') or '';run=args.get('execucao') or '';level=args.get('nivel') or ''
    require(isinstance(text,str) and len(text)<=80 and isinstance(run,str) and len(run)<=60 and level in ('','Informação','Aviso','Erro'),422,'Filtro inválido')
    if text.strip():w+=' AND '+listas.PLAIN.format("(texto||' '||fato||' '||coalesce(fase,'')||' '||coalesce(demanda,''))")+' LIKE %s';v.append(listas.like(text))
    if run.strip():w+=' AND (execucao::text=%s OR atividade=%s OR lower(demanda)=lower(%s))';v+=[run.strip()]*3
    if level:w+=' AND nivel=%s';v.append(level)
    return r,pool,w,v
def registros(o,args):
    campos(args,('id',),('periodo','nivel','execucao','texto','antes'));before=args.get('antes');require(before is None or type(before) is int and before>0,422,'Posição inválida');r,pool,w,v=filtro_registros(o,args)
    rows=o.c.execute(f'SELECT * FROM agent_facts WHERE {w} AND (%s::bigint IS NULL OR n<%s) ORDER BY n DESC LIMIT 51',(*v,before,before)).fetchall();return dict(itens=[dizer(o,pool,x) for x in rows[:50]],proximo=rows[49]['n'] if len(rows)>50 else None,exporta=o.exporta)
MAX=5000
def exportar(o,args):
    """Sai o que a tela mostra, com o mesmo filtro. Fica registrado quem exportou."""
    campos(args,('id',),('periodo','nivel','execucao','texto'));require(o.exporta,403,'Exportar exige a permissão Exportar');r,pool,w,v=filtro_registros(o,args);rows=o.c.execute(f'SELECT * FROM agent_facts WHERE {w} ORDER BY n DESC LIMIT %s',(*v,MAX+1)).fetchall();out=io.StringIO();W=csv.writer(out,delimiter=';');cell=lambda t:"'"+t if (t:=str('' if t is None else t))[:1] in '=+-@\t\r' else t
    W.writerow(['Quando','Nível','Fato','Fase','Texto','Demanda','Execução','Tentativa','De','Para'])
    for x in rows[:MAX]:d=dizer(o,pool,x);W.writerow([cell(k) for k in (d['quando'].isoformat(timespec='seconds'),d['nivel'],d['fato'],d['fase'],d['texto'],d['demanda'],d['execucao'],d['tentativa'],d['de'],d['para'])])
    return dict(nome=f"registros-{r['code']}.csv",conteudo='\ufeff'+out.getvalue(),linhas=min(len(rows),MAX),cortada=len(rows)>MAX,agente=r['id'])
def comparar(o,args):
    """As mesmas contas, no mesmo período. Dois agentes da mesma função ou duas versões do mesmo agente."""
    campos(args,('id','com'),('periodo',));r,_,_,pool=acha(o,args);de,ate=periodo(args.get('periodo') or '30');lim=limites(o.c);com=args['com'];require(isinstance(com,str),422,'Escolha com o que comparar')
    if com.startswith('versao:'):
        try:a,b=(int(x) for x in com[7:].split(':'))
        except ValueError:require(False,422,'Escolha duas versões')
        require(a!=b,422,'Escolha duas versões diferentes');sides=[(f"{r['label']} · versão {n}",numeros(o,r['id'],de,ate,lim,versao=n)) for n in (a,b)]
    else:
        q=pool.get(com);require(q and com!=r['id'],404,'Agente não encontrado');require(q['function']==r['function'],409,'Compare agentes da mesma função');sides=[(x['label'],[n for n in numeros(o,x['id'],de,ate,lim,rotulo=x['label'])]) for x in (r,q)]
    small=any(n['chave']=='primeira' and (n['pequena'] or not n['amostra']) for _,ns in sides for n in ns);return dict(lados=[dict(nome=n,numeros=ns) for n,ns in sides],pequena=small,periodo=PERIODOS[args.get('periodo') or '30'],amostra=lim['amostra'])


# ---------- Avisos ----------
def avisa(c,project):
    """Aviso interno a quem responde pelo agente. O mesmo alerta só volta depois do intervalo."""
    lim=limites(c);A=alertas(c,lim)
    if not A:return 0
    org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'];pool=roster.roster(c,org,project);rows={r['person']:r for r in people.factory(project).rows};n=0
    for a in A:
        r=pool.get(a['agente']);who=r and rows.get(r['human'])
        if not who or not who['active'] or who['blocked']:continue
        ref=f"agente-{r['id']}|{digest(a['marca'])[:16]}"
        if c.execute("SELECT 1 FROM activity_notices WHERE person=%s AND ref=%s AND created>now()-make_interval(hours=>%s)",(r['human'],ref,lim['intervalo'])).fetchone():continue
        # O alerta que não ganhou fato novo já foi dito.
        c.execute("INSERT INTO activity_notices(org,id,person,kind,ref,note) VALUES(%s,%s,%s,'Alerta de agente',%s,%s) ON CONFLICT DO NOTHING",(org,digest([r['human'],ref,a['quando'].isoformat()]),r['human'],ref,f"{r['label'][:80]}: {a['titulo'].lower()}"[:200]));n+=c.rowcount
    return n
def tick(connect):
    with connect() as db:found=people.system(db.cursor(row_factory=dict_row))
    for project,f in found.items():
        if not f.jobs or not f.active or not access.extras(project):continue
        try:
            with connect() as db:c=db.cursor(row_factory=dict_row);people.enter(c,project,next(iter(f.jobs)));avisa(c,project)
        except Exception as error:print('Alerta de agente:',type(error).__name__,flush=True)


OPS=dict(lista=lista,ver=ver,atividades=executadas,passos=passos,erros=erros,qualidade=qualidade,registros=registros,exportar=exportar,comparar=comparar)
@router.post('/monitor/{project}')
def monitor(project:str,request:Request,body:dict|None=None):
    person=identity(request,project);body=dict(body or {});op=body.pop('op','lista');require(op in OPS or op in ('limites','definir'),404,'Consulta inexistente');require(access.extras(project),404)
    with access.vez(op!='definir'),connect() as db:
        c=db.cursor(row_factory=dict_row);access.reading(op!='definir');authorize(c,request,project,person,'Ler','demandas');o=olhar(c,project,person)
        if op=='definir':return define(o,body)
        if op=='limites':require(not body,422,'Verifique os campos');now=limites(c);return dict(itens=[dict(chave=k,nome=v[3],minimo=v[0],maximo=v[1],valor=now[k]) for k,v in LIMITES.items()],ajusta=o.admin or o.role=='Operações')
        out=OPS[op](o,body)
    if op=='exportar':
        import admin
        with connect() as db:c=db.cursor(row_factory=dict_row);people.enter(c,project,person);admin.log(c,c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'],person,AREA,'exportar registros',dict(agente=out['agente'],linhas=out['linhas']))
    return out
