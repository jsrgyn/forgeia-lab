"""Corridas de fluxo: levam o desenho até o fim, um ponto gravado por nó. Agente e equipe trabalham em `partidas`; ferramenta passa pelas camadas de `ferramentas`.
A regra do que vem depois é a de `fluxo`, a mesma do teste com respostas fixas. Este módulo cuida do banco, das pessoas, do relógio e do que não pode acontecer duas vezes."""
import json,time
from datetime import datetime,timedelta,timezone
from fastapi import HTTPException
from psycopg import Error
from psycopg.types.json import Jsonb
import access,durable,evo,fin112,fluxo,partidas
from catalog import digest,require

AREA='Fluxos'
VIVAS=('Executando','Pausada');ABERTAS=('Trabalhando','Pessoa','Tempo')
FALHA=('Tentar de novo','Seguir sem esta etapa','Parar o fluxo');INCERTO=('Já aconteceu: seguir','Não aconteceu: tentar de novo','Parar o fluxo')
TESTE=dict(gasto=1,dias=7);REPETE=3
agora=lambda:datetime.now(timezone.utc)
quando=datetime.fromisoformat


# ---------- Leitura e escrita ----------
def linha(x,i,trava=False):
    r=x.c.execute('SELECT * FROM flow_runs WHERE id=%s'+(' FOR UPDATE' if trava else ''),(i,)).fetchone();require(r,404,'Corrida não encontrada');return r
def etapas(x,i,trava=False):return x.c.execute('SELECT * FROM flow_steps WHERE run=%s ORDER BY ordem'+(' FOR UPDATE' if trava else ''),(i,)).fetchall()
def eventos(x,i):return x.c.execute('SELECT * FROM flow_events WHERE run=%s ORDER BY n',(i,)).fetchall()
def pontos(x,i):return x.c.execute('SELECT * FROM flow_points WHERE run=%s ORDER BY n',(i,)).fetchall()
def nos(run):return {i['id']:i for i in run['fixo']['spec']['nos']}
def evento(x,run,tipo,quem='Plataforma',no='',**info):
    x.c.execute('INSERT INTO flow_events(run,n,project,no,tipo,quem,info) SELECT %s,coalesce(max(n)+1,0),%s,%s,%s,%s,%s FROM flow_events WHERE run=%s',(run['id'],x.project,no,tipo,quem,Jsonb(evo.scrub(info)),run['id']))
def muda(x,s,estado,**k):
    k={'pedido':None,**k,'estado':estado};v={a:Jsonb(b) if a in ('pedido','info') and b is not None else b for a,b in k.items()}
    s.update(x.c.execute('UPDATE flow_steps SET '+','.join(a+'=%s' for a in v)+' WHERE run=%s AND no=%s RETURNING *',(*v.values(),s['run'],s['no'])).fetchone())
def grava(x,run,**k):
    v={a:Jsonb(b) if a in ('dados','rumo') and b is not None else b for a,b in k.items()};run.update(x.c.execute('UPDATE flow_runs SET '+','.join(a+'=%s' for a in v)+' WHERE id=%s RETURNING *',(*v.values(),run['id'])).fetchone())
def avisa(x,run,pessoas,texto,marca,no=''):
    ref=f"fluxo-{run['id']}.{no or run['fixo']['spec']['nos'][0]['id']}"
    for p in dict.fromkeys(pessoas):x.c.execute("INSERT INTO activity_notices(org,id,person,kind,ref,note) VALUES(%s,%s,%s,'Alerta de agente',%s,%s) ON CONFLICT DO NOTHING",(x.org,digest([p,run['code'],marca]),p,ref,f"{run['code']}: {texto}"[:200]))
def donos(x,run):return [p for p in (run['requested_by'],run['fixo'].get('responsavel')) if p and p in access.jobs(x.project)]


# ---------- O que a fábrica tem ----------
def _entradas(q,no):
    """O que a equipe ou o agente recebe do estado, com o tipo do campo."""
    C={c['nome']:c for c in q.get('campos',[])};return [dict(nome=k,tipo=C[k].get('tipo','texto'),descricao=C[k].get('descricao') or k,obrigatoria=False) for k in no.get('le',[]) if k in C]
def sozinha(q,f,no):
    """Um agente só é uma equipe de um: mesma fila, mesmo teto e mesma conferência."""
    if no['tipo']=='roteador':
        O=[r['nome'] for r in no['rotas']]+['nenhuma'];txt=no['pergunta']+'\nEscolha uma rota:\n'+'\n'.join(f"- {r['nome']}: {r.get('descricao') or r['nome']}" for r in no['rotas'])+'\n- nenhuma: quando nenhuma das outras serve';saida=dict(tipo='json',campos=[dict(nome='rota',opcoes=O),dict(nome='motivo',descricao='Por que esta rota')],itens=[dict(texto='Traz a rota escolhida',confere='regra',regra='preenchido',campo='rota')])
    else:txt=no['descricao'];saida=no['saida']
    falta=[k for k in no.get('le',[]) if '{'+k+'}' not in txt];txt+=''.join(f'\n{k}: {{{k}}}' for k in falta)
    t=dict(apelido='trabalho',nome=no['nome'],descricao=txt,saida=saida,agente='agente',tentativas=3,**{k:no[k] for k in ('habilidades','persona','gasto') if k in no})
    return dict(id=f"fluxo:{f['id']}:{no['id']}",nome=f['nome'],version=f['version'],hash=f['hash'],setor=f.get('setor',''),agentes=[dict(apelido='agente',id=no['agente'])],spec=dict(titulo=no['nome'],entradas=_entradas(q,no),tarefas=[t]))
def equipe(x,no):
    E=[e for e in x.items('equipe','Equipes de agentes').values() if no.get('equipe') in (e['id'],e['nome']) and e['estado']!='Encerrada'];require(len(E)==1,409,f"{no['nome']}: a equipe {no.get('equipe')} não existe ou foi encerrada");return E[0]
def outro(x,no):
    F=[f for f in x.of(AREA).items('fluxo',AREA).values() if no.get('fluxo') in (f['id'],f['nome']) and f['estado']!='Encerrado'];require(len(F)==1,409,f"{no['nome']}: o fluxo {no.get('fluxo')} não existe ou foi encerrado");return F[0]
def valida(f,teste=False):
    """A versão que vale: a publicada para trabalhar, a mais nova para testar."""
    if teste:return f
    require(f['estado']=='Em uso' and f.get('ativo'),409,{'Pausado':'Este fluxo está pausado. Volte a usar para começar','Encerrado':'Este fluxo foi encerrado'}.get(f['estado'],'Publique o fluxo antes de começar'));return dict(f,**f['ativo'])
def ferramenta(x,no):
    import ferramentas
    R=ferramentas.registro(x,no['agente']);k=no['ferramenta'].casefold();return next((t for t in R.values() if k in (t.nome.casefold(),t.rotulo.casefold(),t.chave.casefold())),None)
def confere(x,f,prof=0,teste=False):
    """Tudo o que impede publicar ou começar, no desenho e na fábrica: [(nó, frase)]. Devolve também o que a corrida fixa."""
    import ferramentas,roster
    q=f['spec'];P=fluxo.confere(q);partes={};A={};V={};add=lambda no,t:P.append((no,t))
    if P:return P,partes,A,V
    N={i['id']:i for i in q['nos']};D=fluxo.condicoes(q);R=roster.roster(x.c,x.org,x.project);J=access.jobs(x.project)
    for i in q['nos']:
        k,id_=i['tipo'],i['id']
        try:
            if i.get('agente'):
                r=R.get(i['agente']);require(r,409,'o agente não existe ou está fora do seu alcance');require(r['status']=='Ativo' and r['validated'],409,f"o agente {r['name']} não está em uso");A[r['id']]=dict(id=r['id'],nome=r['name'],versao=r['version'],apelido=id_)
            if k=='tarefa' or k=='roteador' and i.get('agente'):partes[id_]=partidas.combina(x,sozinha(q,f,i))
            if k=='equipe':
                e=equipe(x,i);partes[id_]=dict(partidas.combina(x,partidas.em_uso(e,teste and not e.get('ativo'))),equipe=e['id'],setor=e.get('setor',''));A.update({a['id']:a for a in partes[id_]['agentes']});given={n['nome'] for n in i.get('entradas',[])}
                for n in partes[id_]['entradas']:
                    if n['nome'] not in given and n.get('obrigatoria') is not False:add(id_,f"a equipe pede a entrada “{n['nome']}”")
                if x_:=given-{n['nome'] for n in partes[id_]['entradas']}:add(id_,'a equipe não pede: '+', '.join(sorted(x_)))
            if k=='subfluxo':
                require(prof<2,409,'um fluxo chama outro até três níveis');g=outro(x,i);require(g['id']!=f['id'],409,'um fluxo não chama ele mesmo');partes[id_]=combina(x,valida(g,teste and not g.get('ativo')),prof+1,teste);A.update({a['id']:a for a in partes[id_]['agentes']})
                E={c['nome']:c for c in partes[id_]['spec'].get('campos',[]) if c.get('entrada')};given={n['nome'] for n in i.get('entradas',[])}
                for c in E.values():
                    if c['nome'] not in given and c.get('obrigatoria',True) and c.get('inicial') is None:add(id_,f"o fluxo pede a entrada “{c['nome']}”")
                if x_:=given-set(E):add(id_,'o fluxo não pede: '+', '.join(sorted(x_)))
                if x_:=set(i.get('escreve',[]))-{c['nome'] for c in partes[id_]['spec'].get('campos',[])}:add(id_,'o fluxo chamado não tem o campo: '+', '.join(sorted(x_)))
            if k in ('ferramenta','compensacao'):
                t=ferramenta(x,i);require(t,409,f"a ferramenta {i['ferramenta']} não existe");V[t.chave]=t.versao;m=ferramentas.Mesa(x,i['agente'],dict(payload={}))
                try:ferramentas.confere(m,t.nome);faz,d=ferramentas.politica(m,t,'Interna',())
                except ferramentas.Negada as n:add(id_,'permissão que falta: '+str(n));continue
                if faz=='simular' and not teste:add(id_,'permissão que falta: a política só deixa simular. '+'; '.join(d['motivos']))
                pedidos=t.entrada.get('properties',{});dados={a['nome'] for a in i.get('argumentos',[])}
                if x_:=set(t.entrada.get('required',[]))-dados:add(id_,f"a ferramenta pede: {', '.join(sorted(x_))}")
                if t.entrada.get('additionalProperties') is False and (x_:=dados-set(pedidos)):add(id_,'a ferramenta não aceita: '+', '.join(sorted(x_)))
                if k=='ferramenta' and t.risco!=ferramentas.LEITURA and not t.rascunho and not any(r=='aprovado' and N[a]['tipo']=='aprovacao' for a,r in D[id_]):add(id_,f'{t.rotulo} muda algo fora do fluxo: ponha uma aprovação antes')
                if k=='ferramenta' and t.risco!=ferramentas.LEITURA and not t.rascunho and (A_:=[a for a,r in D[id_] if r=='aprovado' and N[a]['tipo']=='aprovacao']) and (x_:={a['campo'] for a in i.get('argumentos',[]) if a.get('campo')}-{c for a in A_ for c in N[a].get('mostra',[])}):add(id_,'a aprovação não mostra tudo o que sai do fluxo. Inclua em “mostra”: '+', '.join(sorted(x_)))
            if k=='aprovacao':
                for p in filter(None,(i.get('pessoa'),i.get('substituto'))):
                    if p not in J:add(id_,f'{p} não está ativa nesta fábrica')
                for c in ('funcao','escalada'):
                    if i.get(c) and i[c] not in J.values():add(id_,f'ninguém tem a função {i[c]}')
        except HTTPException as e:add(id_,str(e.detail))
    return P,partes,A,V
def combina(x,f,prof=0,teste=False):
    """O combinado de uma corrida: desenho, equipes, agentes, ferramentas e subfluxos, cada um na versão de agora."""
    P,partes,A,V=confere(x,f,prof,teste);q=f['spec'];require(not P,409,'; '.join(fluxo.frases(q,P)[:5]))
    return dict(id=f['id'],nome=f['nome'],titulo=q.get('titulo') or f['nome'],versao=f['version'],hash=f['hash'],spec=q,partes=partes,agentes=list(A.values()),versoes=V,limites={**fluxo.PADRAO,**q.get('limites',{})},responsavel=f.get('responsavel',''),setor=f.get('setor',''),teste=teste)


# ---------- Começar ----------
def inicia(x,f,dados,origem=None,chave=None,teste=False):
    """Porta única para começar: tela, demanda, agenda, evento e API. Devolve (corrida, nova?)."""
    x.check('Executar');require(f['estado']!='Encerrado',409,'Este fluxo foi encerrado');fixo=combina(x,valida(f,teste),teste=teste)
    if teste:fixo['limites']={**fixo['limites'],**{k:min(v,fixo['limites'][k]) for k,v in TESTE.items()}}
    return abre(x,fixo,dados,origem,chave)
def abre(x,fixo,dados,origem=None,chave=None,mae=None):
    try:E=fluxo.comeca(fixo['spec'],dados)
    except fluxo.Ruim as e:require(False,422,str(e))
    presas=[] if access.people.alone(x.c) else [i['nome'] for i in fixo['spec']['nos'] if i['tipo']=='aprovacao' and i.get('pessoa')==x.actor and not i.get('quem_pediu') and not i.get('substituto') and not i.get('escalada')]
    require(not presas,409,f"Só você pode decidir {', '.join(presas[:3])}, e quem pede não aprova o próprio pedido. Peça a outra pessoa para começar ou ponha um substituto na etapa")
    for v in dados.values():require(not evo.SECRET.search(str(v)),422,'Há um texto com cara de senha ou chave')
    c=x.c;D={k:v for k,v in dados.items() if v is not None};origem=origem or dict(de='tela')
    if chave and (old:=c.execute('SELECT * FROM flow_runs WHERE project=%s AND chave=%s',(x.project,chave)).fetchone()):require(old['fluxo']==fixo['id'] and old['entradas']==D,409,'Esta chave já foi usada com outros dados');return old,False
    run=c.execute('INSERT INTO flow_runs(project,fluxo,fixo,entradas,requested_by,setor,origem,chave,mae,dados) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING *',(x.project,fixo['id'],Jsonb(fixo),Jsonb(D),x.actor,str(fixo.get('setor') or ''),Jsonb(origem),chave,mae,Jsonb(E))).fetchone()
    for n,i in enumerate(fixo['spec']['nos']):c.execute('INSERT INTO flow_steps(run,project,no,ordem) VALUES(%s,%s,%s,%s)',(run['id'],x.project,i['id'],n))
    evento(x,run,'começou',x.actor,versao=fixo['versao'],origem=origem.get('de','tela'),entradas={k:fluxo.mostra(v['valor']) for k,v in E.items() if v['de']=='entrada'});return run,True
def repete(x,ident,no,teste=False):
    """Corrida nova a partir de um ponto. O que veio antes é copiado, sem refazer. Cópia de teste não toca nada fora da plataforma."""
    x.check('Executar');old=_minha(x,ident);N=nos(old);f=x.of(AREA).items('fluxo',AREA).get(old['fluxo']) or {};require(teste or f.get('estado')=='Em uso',409,{'Pausado':'Este fluxo está pausado. Volte a usar para repetir','Encerrado':'Este fluxo foi encerrado'}.get(f.get('estado'),'Este fluxo não está em uso'));require(no in N,404,'Esta etapa não está no fluxo');require(teste or old['estado'] not in VIVAS,409,'Espere a corrida terminar, cancele ou abra uma cópia de teste')
    depois=fluxo.abaixo(old['fixo']['spec'],no);S={s['no']:s for s in etapas(x,ident)};desfeito={i['compensa'] for i in N.values() if i['tipo']=='compensacao' and S[i['id']]['estado']=='Concluída'};alvo=N[no];require(alvo['tipo'] not in ('inicio','compensacao'),409,'Para repetir desde o início, comece de novo')
    fora=[N[a]['nome'] for a in fluxo.antes(old['fixo']['spec'])[no] if S[a]['estado'] not in ('Concluída','Pulada') or a in desfeito];require(not fora,409,'Escolha uma etapa anterior: '+', '.join(fora[:4])+' não terminou ou foi desfeita')
    # Quem repete passa a ser quem pede: a aprovação que essa pessoa deu antes não vale para o próprio pedido.
    minhas=[] if teste or access.people.alone(x.c) else [N[a]['nome'] for a in fluxo.antes(old['fixo']['spec'])[no] if N[a]['tipo']=='aprovacao' and not N[a].get('quem_pediu') and x.actor in S[a]['info'].get('aprovou',[])]
    require(not minhas,409,f"Você aprovou {', '.join(minhas[:3])} nesta corrida, e quem pede não aprova. Peça a outra pessoa para repetir ou comece desta etapa")
    P=pontos(x,ident);ult={p['no']:p for p in P};fixo=dict(old['fixo'],teste=teste or old['fixo'].get('teste',False))
    if teste:fixo['limites']={**fixo['limites'],**{k:min(v,fixo['limites'][k]) for k,v in TESTE.items()}}
    run,_=abre(x,fixo,old['entradas'],dict(old['origem'],repete=old['code'],desde=no,**(dict(copia=True) if teste else {})));E=run['dados'];n=0
    # O estado volta a ser o daquele ponto: só entram as escritas de quem veio antes.
    for p in P:
        if p['no'] in depois or ult[p['no']] is not p:continue
        E=fluxo.escreve(fixo['spec'],E,p['no'],p['resultado'].get('escreveu',{}),p['resultado'].get('origens',()));durable.ponto(x.c,x.project,run['id'],p['no'],0,dict(p['resultado'],dados=E,copiado=old['code']));n+=1
    for s in etapas(x,run['id'],True):
        o=S[s['no']]
        if N[s['no']]['tipo']=='compensacao':continue      # a corrida nova desfaz o que ela mesma tiver
        if s['no'] not in depois and o['estado'] in ('Concluída','Pulada'):muda(x,s,o['estado'],rota=o['rota'],partida=o['partida'],sub=o['sub'],info=dict({k:v for k,v in o['info'].items() if k in ('porque','aprovou','hash','ve','feito')},copiada=old['code']))
        elif o['info'].get('feito') and not fixo['teste'] and s['no'] not in desfeito:muda(x,s,'Espera',info=dict(ja_feito=dict(o['info']['feito'],outra=True)))
    grava(x,run,dados=E);evento(x,run,'repetiu uma corrida',x.actor,no,texto=f"A partir de {alvo['nome']}, com {n} ponto(s) de {old['code']}"+(', como cópia de teste' if teste else ''));return run


# ---------- Dinheiro e prazo ----------
def filhas(x,ident):
    """As partidas desta corrida e dos fluxos que ela chamou."""
    return x.c.execute("""WITH RECURSIVE f AS (SELECT id,code FROM flow_runs WHERE id=%s UNION ALL SELECT r.id,r.code FROM flow_runs r JOIN f ON r.mae=f.id)
        SELECT t.* FROM team_runs t JOIN f ON t.origem->>'corrida'=f.code ORDER BY t.id""",(ident,)).fetchall()
def gasto(x,run,T=None):
    """(dinheiro por moeda, tokens, o que ainda dá para prometer)."""
    T=filhas(x,run['id']) if T is None else T;total={};tokens=0;preso=0
    for t in T:
        m,k=partidas.soma(partidas.gastos(x,partidas.feitos(x,t)));tokens+=k
        for a,b in m.items():fin112.add(total,{a:b})
        if t['estado'] in partidas.VIVAS and t['origem'].get('corrida')==run['code']:preso+=max(0,t['fixo']['limites']['gasto']-max(m.values(),default=0))
    # Um subfluxo vivo prende o teto inteiro dele, mesmo o que ainda não virou partida.
    for r in x.c.execute('SELECT * FROM flow_runs WHERE mae=%s AND estado=ANY(%s)',(run['id'],list(VIVAS))).fetchall():preso+=max(0,r['fixo']['limites']['gasto']-max(gasto(x,r)[0].values(),default=0))
    return total,tokens,max(0,run['fixo']['limites']['gasto']-max(total.values(),default=0)-preso)


# ---------- Pessoa ----------
def quem(x,run,no,p):
    """Quem pode decidir agora. Quem pediu não aprova, salvo se o desenho disser; o prazo vencido chama substituto e depois escalada."""
    J=access.jobs(x.project);so=access.people.alone(x.c);fora=set() if so or no.get('quem_pediu') or p['faz']=='escolher' else {run['requested_by']};votou={v['quem'] for v in p.get('votos',[])}
    if p['faz']=='escolher':return [a for a in dict.fromkeys([*donos(x,run),*[a for a,f in J.items() if f=='Operações']])]
    if no.get('pessoa'):
        L=[no['pessoa']]
        if no.get('substituto') and (p.get('venceu') or no.get('quorum')==2 or no['pessoa'] not in J or no['pessoa'] in fora or _fora(x,no['pessoa'])):L.append(no['substituto'])
    elif no.get('funcao'):L=[a for a,f in J.items() if f==no['funcao']];L+=[no['substituto']] if no.get('substituto') and p.get('venceu') else []
    else:L=partidas.aprovadores(x,fora);L+=[no['substituto']] if no.get('substituto') and p.get('venceu') else []
    if p.get('escalou') and no.get('escalada'):L+=[a for a,f in J.items() if f==no['escalada']]
    return [a for a in dict.fromkeys(L) if a in J and a not in fora and a not in votou]
def _fora(x,p):return bool(x.c.execute("SELECT 1 FROM absences WHERE person=%s AND state='Em curso' LIMIT 1",(p,)).fetchone())
def pede(x,run,s,no,hora,faz='aprovar',pergunta='',opcoes=(),**mais):
    """A etapa espera uma pessoa. O que ela vê fica gravado com a impressão; prazo vencido nunca vira aprovação."""
    V=fluxo.valores(run['dados']);ve={k:V.get(k) for k in no.get('mostra',[])} if faz=='aprovar' else {};horas=no.get('prazo_horas',72) if faz=='aprovar' else 72
    p=dict(id=evo.new(),faz=faz,pergunta=pergunta or no.get('pergunta') or ('Pode seguir?' if faz=='aprovar' else ''),opcoes=list(opcoes),ve=ve,hash=fluxo.retrato(run['dados'],ve),desde=hora.isoformat(),prazo=(hora+timedelta(hours=horas)).isoformat(),votos=[],**mais)
    if faz=='aprovar' and no.get('lembrete_horas'):p['lembrete']=(hora+timedelta(hours=no['lembrete_horas'])).isoformat()
    muda(x,s,'Pessoa',pedido=p);L=quem(x,run,no,p);evento(x,run,'espera pessoa','Plataforma',s['no'],faz=faz,hash=p['hash'],podem=L);avisa(x,run,L,f"“{no['nome']}” espera a sua decisão",p['id'],s['no'])
def relogio(x,run,s,no,hora):
    """Lembrete, prazo e escalada, cada um uma vez. Se o que a pessoa vê mudou, o pedido é outro."""
    p=s['pedido']
    if p['faz']=='aprovar' and fluxo.retrato(run['dados'],p['ve'])!=p['hash']:evento(x,run,'aprovação pedida de novo','Plataforma',s['no'],motivo='O conteúdo mudou enquanto a decisão esperava',votos=p['votos']);return pede(x,run,s,no,hora,'aprovar')
    prazo=quando(p['prazo']);novo=None
    if p.get('lembrete') and not p.get('lembrou') and quando(p['lembrete'])<=hora<prazo:novo=dict(lembrou=hora.isoformat());texto,fato=f"“{no['nome']}” ainda espera a sua decisão",'lembrete enviado'
    elif not p.get('venceu') and prazo<=hora:novo=dict(venceu=hora.isoformat());texto,fato=f"“{no['nome']}” passou do prazo e espera uma decisão",'prazo da pessoa venceu'
    elif p.get('venceu') and no.get('escalada') and not p.get('escalou') and quando(p['venceu'])+timedelta(hours=max(1,no.get('prazo_horas',72)/2))<=hora:novo=dict(escalou=hora.isoformat());texto,fato=f"“{no['nome']}” foi escalada e espera uma decisão",'escalada para '+no['escalada']
    if novo:p=dict(p,**novo);muda(x,s,'Pessoa',pedido=p);L=quem(x,run,no,p);evento(x,run,fato,'Plataforma',s['no'],podem=L);avisa(x,run,[*L,*(donos(x,run) if 'venceu' in novo else [])],texto,next(iter(novo))+p['id'],s['no'])
def responde(c,org,project,person,ident,nome,versao,decisao,texto):
    """A decisão vale para o que a pessoa viu, na versão que ela viu."""
    import admin
    x=evo.Ctx(c,org,project,person,AREA,{},0,admin.log);access.lock(c,org);run=linha(x,ident,True);s=next((s for s in etapas(x,ident,True) if s['no']==nome),None);require(s,404,'Etapa não encontrada');p=s['pedido'];no=nos(run)[nome]
    require(p and s['versao']==versao,409,'Esta etapa mudou enquanto você lia. Confira antes de responder');require(run['estado']=='Executando' and (not run['rumo'] or no['tipo']=='compensacao' and p['faz']=='escolher'),409,'Esta corrida está pausada ou já terminou')
    require(p['faz']!='aprovar' or fluxo.retrato(run['dados'],p['ve'])==p['hash'],409,'O conteúdo mudou depois que você abriu. Confira de novo antes de decidir')
    require(person in quem(x,run,no,p),403,'Quem pediu não decide aqui' if person==run['requested_by'] and p['faz']=='aprovar' else 'Você já decidiu. Falta outra pessoa' if person in [v['quem'] for v in p['votos']] else 'Quem responde é outra pessoa')
    if p['faz']=='escolher':
        require(texto in p['opcoes'],422,'Escolha uma das opções: '+', '.join(p['opcoes']));evento(x,run,'pessoa respondeu',person,nome,texto=texto);I=s['info']
        if texto==INCERTO[0]:conclui(x,run,s,no,novos={},porque=access.people.label(project,person)+' confirmou que já aconteceu',info=dict(feito=dict(hash=digest([no['ferramenta'],{k:v for k,v in I['tool']['args'].items() if v is not None}]),args=I['tool']['args'],texto='Conferido por uma pessoa')))
        elif texto in (INCERTO[1],FALHA[0]):recomeca(x,s,dict({k:v for k,v in I.items() if k not in ('tool','falhas','desde','visto')},tenta=I.get('tenta',0)+1,**(dict(nova_versao=True) if I.get('mudou') else {})))
        elif texto==FALHA[1]:conclui(x,run,s,no,rota='falhou' if no.get('se_falhar')=='continuar' else '',novos={},porque='Dispensada por '+access.people.label(project,person))
        else:muda(x,s,'Falhou');para(x,run,f"{no['nome']}: {I.get('falha','falhou')}",person)
        return texto+'.'
    evento(x,run,'aprovou' if decisao=='aprovar' else 'recusou',person,nome,texto=texto[:2000],hash=p['hash'],viu={k:fluxo.mostra(v) for k,v in p['ve'].items()})
    if decisao!='aprovar':
        usadas=s['info'].get('voltas',{}).get('recusado',0);volta=no.get('volta_para','') if usadas<no.get('vezes',1) else '';ouve=any(fluxo.ref(r)==(nome,'recusado') for i in nos(run).values() for r in i.get('depois',[]))
        if volta:conclui(x,run,s,no,rota='recusado',porque=f'{access.people.label(project,person)}: {texto}',volta=volta,motivo=texto);return 'Voltou para corrigir.'
        conclui(x,run,s,no,rota='recusado',porque=f'{access.people.label(project,person)}: {texto}',info=dict(hash=p['hash']))
        if not ouve:para(x,run,f"{no['nome']}: {texto}",person,'Recusada');return 'Recusado. O fluxo termina aqui.'
        return 'Recusado. O fluxo segue pelo caminho da recusa.'
    votos=[*p['votos'],dict(quem=person,em=evo.now(),texto=texto[:500])]
    if len(votos)<no.get('quorum',1):muda(x,s,'Pessoa',pedido=dict(p,votos=votos));return 'Sua aprovação foi gravada. Falta outra pessoa.'
    conclui(x,run,s,no,rota='aprovado',porque='Aprovado por '+' e '.join(access.people.label(project,v['quem']) for v in votos),info=dict(hash=p['hash'],ve=list(p['ve']),aprovou=[v['quem'] for v in votos]));return 'Aprovado. O fluxo continua.'


# ---------- Um nó terminou ----------
def guarda(o):
    """O que uma etapa leva quando recomeça: o que ela já fez fora da plataforma e os eventos que já usou."""
    I=o['info'];f=I.get('feito') or I.get('ja_feito');return {**({'ja_feito':f} if f else {}),**({'visto':I['visto']} if I.get('visto') else {})}
def recomeca(x,s,info=None):muda(x,s,'Espera',volta=s['volta']+1,rota='',partida=None,sub=None,info=info if info is not None else {})
def conclui(x,run,s,no,rota='',novos=None,porque='',origens=(),volta='',info=None,motivo='',simulado=False):
    """Grava o ponto do nó e o estado, juntos. É daqui que a corrida continua depois de uma queda."""
    try:E=fluxo.escreve(run['fixo']['spec'],run['dados'],s['no'],novos or {},origens)
    except fluxo.Ruim as e:return falhou(x,run,s,no,str(e))
    novos={k:fluxo.tipa(next(c for c in run['fixo']['spec']['campos'] if c['nome']==k),v) for k,v in (novos or {}).items()}
    r=durable.ponto(x.c,x.project,run['id'],s['no'],s['volta'],dict(rota=rota,porque=porque,escreveu=novos,origens=list(origens),dados=E));E=r['dados'];grava(x,run,dados=E)
    V=dict(s['info'].get('voltas',{}));V.update({rota:V.get(rota,0)+1} if volta else {})
    muda(x,s,'Concluída',rota=r['rota'],info=dict({k:v for k,v in s['info'].items() if k not in ('tool','falha','desde')},porque=porque,voltas=V,**(info or {})))
    evento(x,run,'etapa concluída','Plataforma',s['no'],rota=rota,porque=porque,escreveu={k:fluxo.mostra(v) for k,v in novos.items()},campos={k:E[k]['versao'] for k in novos},simulado=simulado,partida=s['partida'],sub=s['sub'])
    if volta:
        N=nos(run)
        for o in etapas(x,run['id'],True):
            if o['no'] in fluxo.abaixo(run['fixo']['spec'],volta) and N[o['no']]['tipo']!='compensacao':
                interrompe(x,o,'O fluxo voltou para uma etapa anterior');antes=o['info'];recomeca(x,o,dict(voltas=V if o['no']==s['no'] else antes.get('voltas',{}),**guarda(o),**(dict(correcao=(motivo or porque)[:2000]) if o['no']==volta else {})))
        evento(x,run,'voltou','Plataforma',volta,motivo=motivo or porque,vez=V[rota])
def interrompe(x,s,motivo):
    """Para o trabalho em curso de uma etapa, sem apagar o que já foi feito."""
    if s['partida'] and s['estado'] in ABERTAS:
        t=partidas.linha(x,s['partida'],True)
        if t['estado'] in partidas.VIVAS:
            partidas.solta(x,t,motivo,'Plataforma')
            for o in partidas.tarefas(x,t['id'],True):
                if o['estado'] not in partidas.FIM:partidas.muda(x,o,'Cancelada')
            partidas.encerra(x,t,'Cancelada',motivo)
    if s['sub'] and s['estado'] in ABERTAS and (r:=linha(x,s['sub'],True))['estado'] in VIVAS:cancela(x,r,motivo)
def cancela(x,run,motivo,quem='Plataforma'):
    if run['rumo']:return
    S=etapas(x,run['id'],True)
    if any(i['tipo']=='compensacao' for i in nos(run).values()) or any((s['info'].get('tool') or {}).get('estado')=='rodando' for s in S):
        # Há o que desfazer ou esperar: a corrida encerra sozinha depois disso.
        para(x,run,motivo,quem,'Cancelada');run['estado']=='Pausada' and grava(x,run,estado='Executando');return
    for s in etapas(x,run['id'],True):
        interrompe(x,s,motivo)
        if s['estado'] not in fluxo.FIM:muda(x,s,'Cancelada')
    encerra(x,run,'Cancelada',motivo+incertas(run,S),quem)
def incertas(run,S):
    L=[nos(run)[s['no']]['nome'] for s in S if (s['info'].get('tool') or {}).get('estado')=='incerto' and s['estado']!='Concluída'];return ' Pode ter acontecido e ninguém conferiu: '+', '.join(L)+'.' if L else ''
def encerra(x,run,estado,motivo='',quem='Plataforma'):grava(x,run,estado=estado,motivo=motivo[:600]);evento(x,run,estado.lower(),quem,motivo=motivo[:600])
def falhou(x,run,s,no,motivo,opcoes=FALHA,**info):
    """O que o desenho manda fazer quando uma etapa falha."""
    motivo=motivo[:600];n=s['info'].get('falhas',0)+1;evento(x,run,'etapa falhou','Plataforma',s['no'],motivo=motivo);I=dict(s['info'],falha=motivo,falhas=n,**info)
    if opcoes is INCERTO:I['tool']=dict(I['tool'],estado='incerto')
    if run['rumo'] and no['tipo']!='compensacao':return muda(x,s,'Falhou',info=I)      # já está parando: o que ficou incerto é dito no fim
    # O que já aconteceu lá fora não se tenta de novo, nem sozinho nem por escolha.
    feito=bool(I.get('feito'));opcoes=FALHA[1:] if feito and opcoes is FALHA else opcoes
    if opcoes is FALHA and not info and n<=no.get('tentativas',0):return recomeca(x,s,dict({k:v for k,v in I.items() if k not in ('tool','desde')},tenta=I.get('tenta',0)+1))
    regra=no.get('se_falhar','parar')
    if opcoes is INCERTO or info or regra=='pessoa':s['info']=I;muda(x,s,'Espera',info=I);return pede(x,run,s,no,agora(),'escolher',f"“{no['nome']}” não terminou. {motivo[:400]} O que fazer?",opcoes)
    if regra=='continuar':s['info']=I;return conclui(x,run,s,no,rota='falhou',porque=motivo)
    muda(x,s,'Falhou',info=I);para(x,run,f"{no['nome']}: {motivo}")
def para(x,run,motivo,quem='Plataforma',estado='Parada'):
    """Interrompe o que está em curso e marca o rumo. As compensações correm antes de encerrar."""
    if run['rumo']:return
    for s in etapas(x,run['id'],True):
        if s['estado'] in ABERTAS and (s['info'].get('tool') or {}).get('estado')!='rodando':interrompe(x,s,'O fluxo parou');muda(x,s,'Cancelada')
    grava(x,run,rumo=dict(estado=estado,motivo=motivo[:600],quem=quem))


# ---------- Começar um nó ----------
def resultado(x,no,T):
    """Os campos que a etapa escreve, tirados da entrega. Um campo recebe o texto; vários vêm de uma entrega em JSON."""
    F=no.get('escreve',[]);usados={a for t in T for a in partidas.antes(t['spec'])};L=[t for t in T if t['entrega'] and not t['mae'] and t['estado']=='Concluída' and not partidas.gerente.dele(t)]
    if no.get('tarefa'):L=[t for t in L if t['tarefa']==no['tarefa']]
    else:L=[t for t in L if t['tarefa'] not in usados] or L[-1:]
    require(L,409,'a equipe terminou sem uma entrega para o fluxo');o=sorted({o for t in L for o in t['entrega']['origens']});sim=any(t['entrega']['simulado'] for t in L);v=L[-1]['entrega']['conteudo']
    if isinstance(v,str) and len(F)>1:
        try:v=json.loads(v)
        except ValueError:pass
    if not F:return {},o,sim
    if isinstance(v,dict) and set(F)<=set(v):return {k:'\n'.join(map(str,v[k])) if isinstance(v[k],list) else v[k] for k in F},o,sim
    require(len(F)==1,409,'a entrega não trouxe os campos '+', '.join(F));import tarefa
    return {F[0]:'\n\n'.join(tarefa.legivel(t['spec'],t['entrega']['conteudo']) for t in L)},o,sim
def do_estado(L,V):return {a['nome']:V.get(a['campo']) if a.get('campo') else a.get('valor') for a in L}
def externo(run):return run['origem'].get('de') in ('api','evento') or bool(run['origem'].get('externo'))
def origens(run,no):return sorted({o for k in no.get('le',[]) for o in (run['dados'].get(k) or {}).get('origens',[])}|({'ferramenta'} if externo(run) else set()))
def comeca(x,run,s,no,hora,quantos=1):
    """Devolve 'saldo' quando a etapa precisa esperar o que as outras reservaram."""
    k=no['tipo'];V=fluxo.valores(run['dados'])
    if k in ('inicio','divisao','juncao','fim'):return conclui(x,run,s,no)
    if k=='calculo':
        try:novos=fluxo.contas(no,V)
        except fluxo.Ruim as e:return falhou(x,run,s,no,str(e))
        return conclui(x,run,s,no,novos=novos,origens=origens(run,no),porque='; '.join(f"{c['campo']} = {fluxo.explica(c['conta'],V)}" for c in no['contas'])[:500])
    if k=='decisao' or k=='roteador' and not no.get('agente'):
        try:rota,porque,volta=fluxo.decide(run['fixo']['spec'],no,V,s['info'].get('voltas',{}))
        except fluxo.Ruim as e:return falhou(x,run,s,no,'a condição '+str(e))
        return conclui(x,run,s,no,rota=rota,porque=porque,volta=volta)
    if k=='espera':ate=hora+timedelta(minutes=no.get('minutos',0),hours=no.get('horas',0),days=no.get('dias',0)) if any(no.get(a) for a in ('minutos','horas','dias')) else None;muda(x,s,'Tempo',info=dict(s['info'],desde=hora.isoformat(),ate=ate.isoformat() if ate else ''));return evento(x,run,'espera','Plataforma',s['no'],ate=ate.isoformat() if ate else '',evento=no.get('evento',''))
    if k=='aprovacao':return pede(x,run,s,no,hora)
    if k in ('ferramenta','compensacao'):
        if k=='ferramenta' and (velha:=vencida(run,no,etapas(x,run['id'],True))):
            if velha['info'].get('reaberta',0)>=REPETE:return falhou(x,run,s,no,'o conteúdo aprovado mudou várias vezes antes desta etapa')
            evento(x,run,'aprovação pedida de novo','Plataforma',velha['no'],motivo='O conteúdo aprovado mudou antes de '+no['nome'])
            for o in etapas(x,run['id'],True):
                if o['no'] in fluxo.abaixo(run['fixo']['spec'],velha['no']) and nos(run)[o['no']]['tipo']!='compensacao':interrompe(x,o,'O conteúdo aprovado mudou');recomeca(x,o,dict(voltas=o['info'].get('voltas',{}),**guarda(o),**(dict(reaberta=velha['info'].get('reaberta',0)+1) if o['no']==velha['no'] else {})))
            return
        return usa(x,run,s,no)
    try:return trabalha(x,run,s,no,V,quantos)
    except HTTPException as e:falhou(x,run,s,no,str(e.detail))
def vencida(run,no,S):
    """A aprovação que vale para esta etapa e já não corresponde ao que está no estado."""
    A=fluxo.antes(run['fixo']['spec'])[no['id']]
    return next((s for s in S if s['no'] in A and s['estado']=='Concluída' and s['rota']=='aprovado' and s['info'].get('hash') and fluxo.retrato(run['dados'],s['info'].get('ve',[]))!=s['info']['hash']),None)
def trabalha(x,run,s,no,V,quantos=1):
    """Equipe, agente e subfluxo: abre o trabalho uma vez, pela chave, e espera."""
    import jobs
    fixo=run['fixo'];parte=fixo['partes'][no['id']];chave=f"fluxo|{run['id']}|{no['id']}|{s['volta']}";orig=origens(run,no);correcao=s['info'].get('correcao','')
    usou,_,sobra=gasto(x,run);teto=fixo['limites']['gasto'];require(not teto or max(usou.values(),default=0)<teto,409,'O fluxo chegou ao teto de gasto')
    if teto and not sobra:
        # O saldo existe, mas está reservado por quem trabalha agora. A etapa espera a vez.
        if not s['info'].get('sem_saldo'):muda(x,s,'Espera',info=dict(s['info'],sem_saldo=True));evento(x,run,'espera saldo','Plataforma',s['no'],motivo='O teto de gasto está reservado pelas etapas em curso')
        return 'saldo'
    sobra/=max(1,quantos)      # ramos que começam juntos dividem o que resta
    if no['tipo']=='subfluxo':
        r,_=abre(x,dict(parte,teste=fixo.get('teste',False),limites=dict(parte['limites'],gasto=min(parte['limites']['gasto'],sobra))),{k:v for k,v in do_estado(no.get('entradas',[]),V).items() if v is not None},dict(de='fluxo',corrida=run['code'],no=no['id'],externo=externo(run) or bool(orig)),chave,run['id']);return muda(x,s,'Trabalhando',sub=r['id'])
    E=do_estado(no.get('entradas',[]),V) if no['tipo']=='equipe' else {k:V.get(k) for k in no.get('le',[])}
    L=dict(parte['limites'],gasto=min(parte['limites']['gasto'],sobra,no.get('gasto',10**9)));dados=partidas.entradas(parte,{k:v for k,v in E.items() if v is not None},60000);e=dict(id=parte.get('equipe') or f"fluxo:{fixo['id']}:{no['id']}",setor=parte.get('setor') or fixo.get('setor',''))
    t,novo=partidas.abre(x,e,dict(parte,limites=L,teste=fixo.get('teste',False),contexto=jobs.pinned(x.c,x.project,dict(decisions={}))),dados,dict(de='fluxo',corrida=run['code'],no=no['id'],externo=externo(run) or bool(orig)),chave)
    if novo:
        for a in partidas.tarefas(x,t['id'],True):partidas.muda(x,a,a['estado'],info=dict(a['info'],externo=orig,**(dict(orientacao='A versão anterior voltou para correção. Motivo: '+correcao) if correcao else {})))
    muda(x,s,'Trabalhando',partida=t['id']);evento(x,run,'etapa começou','Plataforma',s['no'],partida=t['code'],volta=s['volta'])
def usa(x,run,s,no):
    """Uma chamada de ferramenta, pelas mesmas camadas. A chave da chamada é da corrida, do nó e da volta: religar não faz de novo."""
    import escopos,ferramentas
    fixo=run['fixo'];T=s['info'].get('tool') or dict(estado='pendente',ref=digest([run['id'],no['id'],s['volta'],'fluxo'])[:40],args=do_estado(no.get('argumentos',[]),fluxo.valores(run['dados'])));args={k:v for k,v in T['args'].items() if v is not None};impressao=digest([no['ferramenta'],args])
    if T['estado']=='rodando' and agora()-quando(T['desde'])<timedelta(minutes=2):return
    def ja(f):
        f={k:v for k,v in f.items() if k!='outra'};s['info']=dict(s['info'],feito=f)
        if f.get('novos',{}) is None:return falhou(x,run,s,no,'isto já foi feito, mas a ferramenta não devolveu os campos '+', '.join(no.get('escreve',[])))
        conclui(x,run,s,no,novos=f.get('novos',{}),porque='Já tinha sido feito antes, com os mesmos dados',info=dict(feito=f))
    if (f:=s['info'].get('ja_feito')) and f.get('hash')==impressao:return ja(f)
    t=ferramenta(x,no);job=dict(id=None,code=run['code'],project=x.project,version=1,specialty='',requested_by=run['requested_by'],audit=[],payload=dict(tarefa=dict(apelido=no['id'],teste=bool(fixo.get('teste')),versoes={} if s['info'].get('nova_versao') else fixo['versoes'],memoria=True)))
    if not t:return falhou(x,run,s,no,f"a ferramenta {no['ferramenta']} não existe mais")
    fora=t.risco!=ferramentas.LEITURA and not t.rascunho
    def pronto(y,r,s_,texto,**info):
        try:v=json.loads(texto)
        except ValueError:v=texto
        F=no.get('escreve',[]);novos={} if not F or info.get('simulado') else {k:v[k] for k in F} if isinstance(v,dict) and set(F)<=set(v) else {F[0]:next(iter(v.values())) if isinstance(v,dict) and len(v)==1 else texto} if len(F)==1 else None
        # Primeiro fica gravado que aconteceu. Só depois se tenta entender a resposta.
        if fora and not info.get('simulado'):muda(y,s_,s_['estado'],info=dict(s_['info'],feito=dict(hash=impressao,args=args,texto=texto[:300],novos=novos)))
        if novos is None:return falhou(y,r,s_,no,'a ferramenta não devolveu os campos '+', '.join(F))
        conclui(y,r,s_,no,novos=novos,origens=sorted({*origens(r,no),*([t.origem] if t.origem!='plataforma' else [])}),porque=texto[:300],simulado=info.get('simulado',False))
    try:r=ferramentas.usa(x.of(ferramentas.AREA),job,no['agente'],'Interna',t.nome,args,[t.oferta()],tuple(origens(run,no)),{},T['ref'],escopos.execucao(x.c,x.org,x.project,no['agente'],None)[0])
    except ferramentas.Negada as n:
        if 'Efeito incerto' in n.regra:return falhou(x,run,s,no,'A chamada começou antes de uma queda e pode já ter acontecido. Confira no sistema de destino',INCERTO,tool=T)
        if 'mudou durante' in n.regra:return falhou(x,run,s,no,f'A ferramenta {t.rotulo} mudou de versão depois que o fluxo começou',FALHA,mudou=True)
        return falhou(x,run,s,no,str(n))
    except HTTPException as n:return falhou(x,run,s,no,str(n.detail))
    if r.get('simulada'):return pronto(x,run,s,r['texto'],simulado=True) if fixo.get('teste') else falhou(x,run,s,no,r['texto'])
    if r.get('espera'):
        if T['estado']!='espera':muda(x,s,'Trabalhando',info=dict(s['info'],tool=dict(T,estado='espera')));evento(x,run,'ferramenta espera aprovação','Plataforma',s['no'],ferramenta=t.rotulo,pedido=r['espera'].get('pedido'))
        return
    if 'rodar' not in r:return pronto(x,run,s,r.get('texto',''))
    muda(x,s,'Trabalhando',info=dict(s['info'],tool=dict(T,estado='rodando',desde=agora().isoformat())));evento(x,run,'ferramenta começou','Plataforma',s['no'],ferramenta=t.rotulo,versao=t.versao);project,actor,ident,volta=x.project,x.actor,run['id'],s['volta']
    def roda():
        incerto=False
        try:texto,certo=r['rodar'](),True
        except ferramentas.Negada as n:texto,certo,incerto=str(n),False,n.incerto
        def fim(y):
            R=linha(y,ident,True);a=next(e for e in etapas(y,ident,True) if e['no']==no['id'])
            if certo:r['fim'](y.of(ferramentas.AREA),texto)
            if a['volta']!=volta or (a['info'].get('tool') or {}).get('estado')!='rodando' or R['estado'] not in VIVAS:return evento(y,R,'a ferramenta terminou depois','Plataforma',no['id'],texto=texto[:300])
            pronto(y,R,a,texto) if certo else falhou(y,R,a,no,texto,INCERTO,tool=T) if incerto else falhou(y,R,a,no,texto)
        evo.within(project,actor,AREA,fim)
    x.after.append(roda)


# ---------- Relógio ----------
def recolhe(x,run,S,N,hora):
    """O que terminou desde a última volta."""
    for s in S:
        # Uma etapa anterior desta volta pode ter mandado o fluxo voltar: vale o que está gravado agora.
        s=x.c.execute('SELECT * FROM flow_steps WHERE run=%s AND no=%s FOR UPDATE',(s['run'],s['no'])).fetchone();no=N[s['no']]
        if s['estado']=='Pessoa':relogio(x,run,s,no,hora)
        elif s['estado']=='Tempo':
            I=s['info'];e=sinal(x,run,s,no) if no.get('evento') else None
            if e:conclui(x,run,s,no,rota='evento',porque=f"Chegou o evento {no['evento']}",novos={k:v for k,v in e['dados'].items() if k in no.get('escreve',[])},origens=('ferramenta',),info=dict(visto=[*vistos(s),e['id']]))
            elif I['ate'] and quando(I['ate'])<=hora:conclui(x,run,s,no,rota='tempo' if no.get('evento') else '',porque='O tempo passou')
        elif s['estado']=='Trabalhando' and s['partida']:
            t=partidas.linha(x,s['partida'])
            if t['estado']=='Concluída':
                try:novos,o,sim=resultado(x,no,partidas.tarefas(x,t['id']))
                except HTTPException as e:falhou(x,run,s,no,str(e.detail));continue
                if no['tipo']=='roteador':
                    v=partidas.tarefas(x,t['id'])[0]['entrega']['conteudo'];rota=str(v.get('rota','')).strip().casefold();r=next((r for r in no['rotas'] if r['nome']==rota),None);volta=(r or {}).get('volta_para','')
                    if volta and s['info'].get('voltas',{}).get(rota,0)>=r.get('vezes',1):r,volta=None,''
                    conclui(x,run,s,no,rota=r['nome'] if r else 'nenhuma',porque=f"O agente respondeu “{str(v.get('rota',''))[:60]}”: {str(v.get('motivo',''))[:300]}",volta=volta,simulado=sim)
                else:conclui(x,run,s,no,novos=novos,origens=o,porque='Entrega de '+t['code'],simulado=sim)
            elif t['estado'] in ('Parada','Cancelada'):falhou(x,run,s,no,t['motivo'] or 'O trabalho foi cancelado')
        elif s['estado']=='Trabalhando' and s['sub']:
            r=linha(x,s['sub'])
            if r['estado']=='Concluída':V=fluxo.valores(r['dados']);conclui(x,run,s,no,novos={k:V.get(k) for k in no.get('escreve',[])},origens=sorted({o for k in no.get('escreve',[]) for o in (r['dados'].get(k) or {}).get('origens',[])}),porque='Resultado de '+r['code'])
            elif r['estado'] not in VIVAS:falhou(x,run,s,no,f"{r['code']} terminou como {r['estado'].lower()}. {r['motivo']}")
        elif s['estado']=='Trabalhando' and s['info'].get('tool'):usa(x,run,s,no)
        if run['rumo']:return
def vistos(s):v=s['info'].get('visto') or [];return [v] if isinstance(v,str) else v
def sinal(x,run,s,no):
    """Evento com este nome e esta chave, recebido depois que a corrida começou e ainda não usado aqui."""
    want=str(fluxo.valores(run['dados']).get(no['chave'])) if no.get('chave') else None
    return next((e for e in x.of(AREA).items('sinal',AREA).values() if e['nome']==no['evento'] and (want is None or e['chave']==want) and quando(e['em'])>=run['created'] and e['id'] not in vistos(s)),None)
def desfaz(x,run,S,N):
    """Depois de uma parada, desfaz o que tem compensação, do último para o primeiro. O que não deu para desfazer é dito."""
    if any((s['info'].get('tool') or {}).get('estado')=='rodando' and s['estado']=='Trabalhando' and N[s['no']]['tipo']!='compensacao' for s in S):
        for s in S:
            if s['estado']=='Trabalhando' and s['info'].get('tool'):usa(x,run,s,N[s['no']])
        return
    por={s['no']:s for s in S};O=[p['no'] for p in pontos(x,run['id'])][::-1];
    # Conta o que aconteceu de fato, mesmo que a etapa tenha voltado para a fila ou falhado depois.
    def aconteceu(s):f=s['info'].get('ja_feito') or {};return s['estado']=='Concluída' and s['rota']!='falhou' or bool(s['info'].get('feito')) or bool(f) and not f.get('outra')
    C=sorted([i for i in N.values() if i['tipo']=='compensacao' and aconteceu(por[i['compensa']])],key=lambda i:O.index(i['compensa']) if i['compensa'] in O else -1)
    for i in C:
        s=por[i['id']]
        if s['estado'] in ('Espera','Trabalhando'):
            if s['estado']=='Espera':evento(x,run,'desfazendo','Plataforma',i['id'],motivo=N[i['compensa']]['nome'])
            usa(x,run,s,i);return
        if s['estado']=='Pessoa':return
    R=run['rumo'];ruim=[i['nome'] for i in C if por[i['id']]['estado']=='Falhou'];motivo=R['motivo']+(' Não foi possível desfazer: '+', '.join(ruim)+'.' if ruim else '')+incertas(run,S)
    for s in etapas(x,run['id'],True):
        if s['estado'] not in (*fluxo.FIM,'Falhou'):muda(x,s,'Cancelada')
    encerra(x,run,R['estado'],motivo,R['quem']);avisa(x,run,donos(x,run),'o fluxo '+('foi recusado' if R['estado']=='Recusada' else 'parou')+'. Abra para ver o motivo','parou')
def passo(x,ident,hora=None):
    """Um passo da corrida: recolhe o que terminou e começa o que ficou pronto. Tudo numa transação; cada nó deixa seu ponto."""
    run=linha(x,ident,True)
    if run['estado']!='Executando':return run
    hora=hora or agora();N=nos(run);L=run['fixo']['limites']
    if run['rumo']:
        for _ in N:
            v=run['versao'];n=len(eventos(x,ident));desfaz(x,run,etapas(x,ident,True),N)
            if run['estado']!='Executando' or n==len(eventos(x,ident)) and v==run['versao']:break
        return run
    recolhe(x,run,etapas(x,ident,True),N,hora)
    if not run['rumo'] and hora>run['created']+timedelta(days=L['dias']):para(x,run,f"O fluxo passou de {L['dias']} dias")
    caro=lambda k:N[k]['tipo'] in ('tarefa','equipe','subfluxo') or N[k]['tipo']=='roteador' and bool(N[k].get('agente'));adiadas=set()
    while not run['rumo']:
        S=etapas(x,ident,True);vao,fora=fluxo.avanca(run['fixo']['spec'],{s['no']:s for s in S});por={s['no']:s for s in S}
        for k in fora:muda(x,por[k],'Pulada')
        vao=[k for k in vao if k not in adiadas]
        if not vao:break
        if sum(s['volta']+1 for s in S if s['estado'] not in ('Espera','Pulada'))>=L['passos']:para(x,run,f"O fluxo passou de {L['passos']} passos");break
        # Um por vez: um laço ou uma aprovação vencida muda o que está pronto.
        if comeca(x,run,por[vao[0]],N[vao[0]],hora,sum(map(caro,vao)))=='saldo':adiadas.add(vao[0])
    if run['rumo']:return passo(x,ident,hora) if run['estado']=='Executando' else run
    if all(s['estado'] in fluxo.FIM or N[s['no']]['tipo']=='compensacao' for s in etapas(x,ident)):encerra(x,run,'Concluída');run['mae'] or avisa(x,run,donos(x,run)[:1],'o fluxo terminou','pronta')
    return run
VISTAS={}      # corrida → (sinal, quando) da última volta deste executor
def novidades(c):
    """Corridas com o que fazer. Quem só espera pessoa ou tempo não é aberta a cada volta."""
    R=c.execute("""SELECT r.id,r.project,r.requested_by,r.versao+s.v+s.f+CASE WHEN s.tempo THEN coalesce((SELECT max(l.seq) FROM admin_log l WHERE l.info->>'project'=r.project AND l.area='Fluxos' AND l.tipo='sinal'),0) ELSE 0 END sinal,s.faz FROM flow_runs r JOIN LATERAL (SELECT sum(a.versao) v,coalesce(sum(t.versao),0)+coalesce(sum(f.versao),0) f,bool_or(a.estado='Tempo') tempo,bool_or(CASE a.estado
          WHEN 'Trabalhando' THEN t.estado IN ('Concluída','Parada','Cancelada') OR f.estado IN ('Concluída','Parada','Recusada','Cancelada') OR a.info ? 'tool'
          WHEN 'Tempo' THEN coalesce(nullif(a.info->>'ate','')::timestamptz<=clock_timestamp(),false)
          WHEN 'Pessoa' THEN NOT a.pedido ? 'venceu' AND (a.pedido->>'prazo')::timestamptz<=clock_timestamp() OR a.pedido ? 'lembrete' AND NOT a.pedido ? 'lembrou' AND (a.pedido->>'lembrete')::timestamptz<=clock_timestamp()
          ELSE false END) faz
        FROM flow_steps a LEFT JOIN team_runs t ON t.id=a.partida LEFT JOIN flow_runs f ON f.id=a.sub WHERE a.run=r.id) s ON true WHERE r.estado='Executando' ORDER BY r.changed DESC LIMIT 1000""").fetchall();now=time.monotonic()
    for k in set(VISTAS)-{r['id'] for r in R}:del VISTAS[k]
    return [r for r in R if r['faz'] or (v:=VISTAS.get(r['id'])) is None or v[0]!=r['sinal'] or now-v[1]>=300][:100]
def tick(hora=None):
    """Volta do executor: um passo por corrida com novidade, cada uma na sua transação."""
    import motor
    for r in motor._mundo(novidades):
        VISTAS[r['id']]=(r['sinal'],time.monotonic())
        try:evo.within(r['project'],r['requested_by'],AREA,lambda x:passo(x,r['id'],hora))
        except HTTPException as e:
            why=f'Quem pediu não pode mais executar: {e.detail}'
            def go(c):
                if c.execute("UPDATE flow_runs SET estado='Pausada',motivo=%s WHERE id=%s AND estado='Executando'",(why[:300],r['id'])).rowcount:c.execute("INSERT INTO flow_events(run,n,project,tipo,quem,info) SELECT %s,coalesce(max(n)+1,0),%s,'pausada','Plataforma',%s FROM flow_events WHERE run=%s",(r['id'],r['project'],Jsonb(dict(motivo=why[:300])),r['id']))
            motor._mundo(go)
        except (Error,KeyError,ValueError,AssertionError,TypeError,StopIteration) as e:print('Corrida de fluxo:',r['id'],type(e).__name__,str(e)[:200] if not isinstance(e,Error) else '',flush=True)


# ---------- Comandos ----------
def _minha(x,ident):
    run=linha(x,ident,True);require(x.actor in (run['requested_by'],run['fixo'].get('responsavel')) or x.job=='Operações' or access.row(x.c,x.project,x.actor)['admin'],403,'Quem conduz a corrida é quem pediu, a pessoa responsável ou Operações');return run
def controla(x):
    """Pausar segura a corrida e o que ela pôs para trabalhar. Retomar continua do último ponto."""
    x.check('Executar');run=_minha(x,x.num('id',1,10**15));acao=x.pick('acao',('pausar','retomar','cancelar'))
    if 'versao' in x.args:require(x.num('versao',1,10**9)==run['versao'],409,'A corrida mudou. Atualize antes de decidir')
    require(run['estado'] in dict(pausar=('Executando',),retomar=('Pausada',),cancelar=VIVAS)[acao],409,{'pausar':'Só dá para pausar o que está andando','retomar':'Esta corrida não está pausada'}.get(acao,'Esta corrida já terminou'))
    def segue(r):
        for s in etapas(x,r['id'],True):
            if s['estado']!='Trabalhando':continue
            if s['partida'] and partidas.linha(x,s['partida'])['estado']==('Executando' if acao=='pausar' else 'Pausada'):partidas.controla(x.of(partidas.AREA,dict(id=s['partida'],acao=acao)))
            if s['sub'] and (f:=linha(x,s['sub'],True))['estado']==('Executando' if acao=='pausar' else 'Pausada'):segue(f)
        encerra(x,r,'Pausada' if acao=='pausar' else 'Executando',quem=x.actor)
    if acao=='cancelar':access.aberta(x.c,lambda:para(x,run,'Cancelada por '+access.people.label(x.project,x.actor),x.actor,'Cancelada'));run['estado']=='Pausada' and grava(x,run,estado='Executando')
    else:segue(run)
    return dict(corrida=run['code'],situacao='Cancelando' if acao=='cancelar' else run['estado'])


# ---------- Minhas atividades ----------
SITUACAO={'Trabalhando':'Em andamento','Tempo':'Em andamento','Concluída':'Finalizada','Falhou':'Bloqueada','Pulada':'Cancelada','Cancelada':'Cancelada'}
def linhas(o,abertas=False):
    """Só as etapas que pedem uma pessoa, agora ou antes. As de agente já aparecem como tarefa de equipe."""
    out=[]
    for s in o.c.execute("SELECT s.*,r.code,r.requested_by,r.setor,r.estado viva,r.fixo->>'titulo' titulo,(SELECT n->>'nome' FROM jsonb_array_elements(r.fixo->'spec'->'nos') n WHERE n->>'id'=s.no) nome FROM flow_steps s JOIN flow_runs r ON r.id=s.run WHERE "+("s.estado='Pessoa' AND r.estado IN ('Executando','Pausada')" if abertas else "(s.estado='Pessoa' OR s.rota IN ('aprovado','recusado'))")+' ORDER BY s.run DESC,s.ordem LIMIT 500'):
        p=s['pedido'];viva=s['viva'] in VIVAS;out.append(dict(id=f"fluxo-{s['run']}.{s['no']}",tipo='Etapa de fluxo',codigo=s['code'],titulo=f"{s['nome']} · {s['titulo']}",setor=s['setor'],agente='',solicitante=s['requested_by'],responsavel=s['requested_by'],situacao=('Pausada' if s['viva']=='Pausada' else 'Aguardando aprovação' if p['faz']=='aprovar' else 'Com dúvida') if p and viva else SITUACAO.get(s['estado'],'Cancelada'),etapa=s['estado'],prioridade='Média',prazo=p['prazo'] if p else None,movimento=s['changed'].isoformat(),
            versao=str(s['versao']),origem=dict(tela=AREA,registro=''),autores=[s['requested_by']],risco='Alto',corrida=s['run'],no=s['no'],pedido=p,viva=s['viva']=='Executando'))
    return out
def _podem(o,a):x=partidas._x(o);return access.aberta(o.c,lambda:quem(x,(r:=linha(x,a['corrida'])),nos(r)[a['no']],a['pedido']))
def pode(o,a):
    if not a['pedido'] or not a['viva'] or o.person not in _podem(o,a):return {}
    return {k:dict(op=k) for k in (('aprovar','reprovar') if a['pedido']['faz']=='aprovar' else ('responder',))}
def explica(a,k):
    p=a['pedido']
    if k=='responder':return dict(texto='obrigatorio',rotulo=p['pergunta'] or 'Sua resposta',ajuda='',opcoes=p['opcoes'],efeito='O fluxo continua pelo que você escolher.')
    if k=='reprovar':return dict(texto='obrigatorio',rotulo='Motivo',ajuda='Fica no registro e vai para quem corrige.',efeito='O fluxo volta para corrigir, segue pelo caminho da recusa ou termina, conforme o desenho.')
    return dict(texto='opcional',rotulo='Comentário',ajuda='Fica no registro.',efeito='Vale só para o conteúdo que você está vendo. Se ele mudar, o fluxo pede de novo.')
def detalhe(o,a):
    x=partidas._x(o);run=linha(x,a['corrida']);no=nos(run)[a['no']];p=a['pedido'];C={c['nome']:c.get('descricao') or c['nome'] for c in run['fixo']['spec'].get('campos',[])};n=lambda q:o.name(q) if q in o.rows else q
    return dict(pedido=[('Fluxo',run['fixo']['titulo']),('Etapa',no['nome']),('O que decidir',(p or {}).get('pergunta') or no.get('pergunta','')),*[(C.get(k,k),(t if len(t:=v if isinstance(v,str) else fluxo.mostra(v))<=300 else t[:300]+'… O texto inteiro está em Resultado')) for k,v in (p or {}).get('ve',{}).items()]],criterios=[],resultados=[dict(titulo=C.get(k,k),conteudo={'Texto':v if isinstance(v,str) else fluxo.mostra(v)}) for k,v in (p or {}).get('ve',{}).items()],pergunta=p['pergunta'] if p and p['faz']=='escolher' else '',motivo='',fontes=[],quem=[],texto='',
        linha=[dict(quando=e['created'].isoformat(),quem=n(e['quem']),texto=e['tipo'][:1].upper()+e['tipo'][1:],detalhe=str(e['info'].get('porque') or e['info'].get('motivo') or e['info'].get('texto') or '')) for e in eventos(x,run['id']) if e['no'] in ('',a['no'])],feito=[f"{len(p['votos'])} de {no.get('quorum',1)} aprovações já dadas."] if p and p.get('votos') else [])
def falta(o,a):
    if not a['pedido']:return ''
    L=_podem(o,a);return ('Você pediu este fluxo. ' if o.person==a['solicitante'] and a['pedido']['faz']=='aprovar' else '')+('Quem responde: '+', '.join(o.name(p) for p in L[:4])+'.' if L else 'Ninguém pode responder agora. Peça a quem administra a fábrica.')


# ---------- Registro que se lê como história ----------
def historia(x,ident):
    """O que entrou, por onde foi e por quê, quem decidiu, a versão de tudo e o custo."""
    run=linha(x,ident);f=run['fixo'];N=nos(run);n=lambda p:access.people.label(x.project,p) if p in access.jobs(x.project) or p==run['requested_by'] else p;T=filhas(x,ident);money,tokens,_=gasto(x,run,T);L=[]
    DE=dict(tela='pela tela',teste='como teste',demanda='de uma demanda',agenda='pela agenda',evento='por um evento',api='pela API',fluxo='por outro fluxo')
    for e in eventos(x,ident):
        i=e['info'];t=e['tipo'];nome=N[e['no']]['nome'] if e['no'] in N else ''
        if t=='começou':frase=f"{n(e['quem'])} começou {DE.get(i.get('origem'),'')}, na versão {i['versao']}."+(' Entrou: '+'; '.join(f'{k} = {v}' for k,v in i['entradas'].items())+'.' if i.get('entradas') else '')
        elif t=='etapa concluída':frase=f'{nome} terminou'+(f", pelo caminho “{i['rota']}”" if i.get('rota') else '')+(f". Por quê: {i['porque']}" if i.get('porque') else '')+(' · Escreveu '+'; '.join(f"{k} (versão {i['campos'][k]}) = {v}" for k,v in i['escreveu'].items()) if i.get('escreveu') else '')+(' · Simulado' if i.get('simulado') else '')
        elif t in ('aprovou','recusou'):frase=f"{n(e['quem'])} {t} {nome}"+(f": {i['texto']}" if i.get('texto') else '')+'. Viu: '+'; '.join(f'{k} = {v}' for k,v in i.get('viu',{}).items())+f". Impressão {i['hash'][:12]}"
        elif t=='espera pessoa':frase=f"{nome} espera "+(', '.join(n(p) for p in i.get('podem',[])[:4]) or 'alguém que possa decidir')
        else:frase=(f'{nome}: ' if nome else '')+t+(f". {i.get('motivo') or i.get('texto') or i.get('ferramenta') or i.get('partida') or ''}" if any(i.get(k) for k in ('motivo','texto','ferramenta','partida')) else '')
        L.append(dict(quando=e['created'].isoformat(),etapa=nome,texto=frase))
    versoes=[f"Fluxo {f['titulo']}, versão {f['versao']}, impressão {f['hash'][:12]}",*[f"Agente {a['nome']}, versão {a['versao']}" for a in f['agentes']],*[f"Equipe {p['titulo']}, versão {p['versao']}" for k,p in f['partes'].items() if N[k]['tipo']=='equipe'],*[f"Subfluxo {p['titulo']}, versão {p['versao']}" for k,p in f['partes'].items() if N[k]['tipo']=='subfluxo'],*[f'Ferramenta {k}, versão {v}' for k,v in f['versoes'].items()],
        *[f"Modelo {m['m']}" for m in x.c.execute("SELECT DISTINCT a.info->>'modelo' m FROM agent_turns a JOIN jobs j ON j.id=a.job WHERE j.code=ANY(%s) AND coalesce(a.info->>'modelo','')<>'' ORDER BY 1",([t['code'] for t in T],)).fetchall()]]
    return dict(corrida=run['code'],fluxo=f['titulo'],situacao=run['estado'],motivo=run['motivo'],entrou={k:fluxo.mostra(v) for k,v in run['entradas'].items()},caminho=[N[p['no']]['nome']+(f" → {p['resultado']['rota']}" if p['resultado'].get('rota') else '') for p in pontos(x,ident)],decidiu=[dict(etapa=N[p['no']]['nome'],caminho=p['resultado']['rota'],porque=p['resultado']['porque']) for p in pontos(x,ident) if p['resultado'].get('rota') and N[p['no']]['tipo'] in ('decisao','roteador')],
        aprovou=[dict(etapa=N[e['no']]['nome'],quem=n(e['quem']),decisao=e['tipo'],quando=e['created'].isoformat(),impressao=e['info']['hash']) for e in eventos(x,ident) if e['tipo'] in ('aprovou','recusou')],versoes=versoes,custo=fin112.shown(money),tokens=tokens,partidas=[t['code'] for t in T],historia=L)
def relato(h):
    """A história em texto corrido, para guardar ou entregar."""
    B=lambda t,L:['',f'## {t}','',*([f'- {i}' for i in L] or ['- Nada'])]
    return '\n'.join([f"# {h['corrida']} · {h['fluxo']}",'',f"Situação: {h['situacao']}"+(f". {h['motivo']}" if h['motivo'] else ''),f"Custo: {h['custo']} · {h['tokens']} tokens",*B('O que entrou',[f'{k}: {v}' for k,v in h['entrou'].items()]),*B('O que decidiu o caminho',[f"{d['etapa']}: {d['caminho']}, porque {d['porque']}" for d in h['decidiu']]),*B('Quem decidiu',[f"{d['quem']} {d['decisao']} {d['etapa']} em {evo.hora(d['quando'])}" for d in h['aprovou']]),*B('Versões',h['versoes']),*B('História',[f"{evo.hora(l['quando'])} · {l['texto']}" for l in h['historia']])])+'\n'
