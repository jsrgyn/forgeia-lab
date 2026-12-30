"""Trabalho dos setores: a tela e os cadastros (padrão de cada setor, casos, regras de entrada, agenda e orquestradores). A máquina fica em `percurso`."""
import re
import access,backlog,evo,fin112,partidas,percurso,protecao,roster
from catalog import digest,require
from percurso import AREA,ATENDE,NAO,DUVIDA,DIAS,PORTAS

ACEITES={'pessoa':'Uma pessoa do setor aceita','automatico':'O setor recebe direto'}
F=evo.field


def meu(x,s):
    require(s in percurso.setores(x),422,'Escolha um setor ativo da lista');require(percurso.alcanca(x,s),403,'Este setor está fora do seu alcance');return s
def opcoes(x,so_meus=False):return [dict(id=k,name=n['name']) for k,n in sorted(percurso.setores(x).items(),key=lambda i:i[1]['name']) if not so_meus or percurso.alcanca(x,k)]
def caminho(x):
    """Até três setores, na ordem. É a forma mais simples de dizer por onde o trabalho passa."""
    out=[s for s in (str(x.args.get(k) or '') for k in ('setor','depois','fim')) if s];require(all(a!=b for a,b in zip(out,out[1:])),422,'O mesmo setor não pode aparecer duas vezes seguidas');require(set(out)<=set(percurso.setores(x)),422,'Escolha setores ativos da lista');return out
def campos_caminho(x,rota=(),opcional=True):
    O=opcoes(x);r=[*rota,'','',''];return [F('setor','Primeiro setor','text',O,value=r[0],optional=opcional,a_vista=True),F('depois','Depois passa por','text',O,value=r[1],optional=True),F('fim','E termina em','text',O,value=r[2],optional=True)]


# ---------- Trabalho ----------
def novo(x):
    x.check('Editar');code=str(x.args.get('demanda') or '').strip().upper();rota=caminho(x);texto=str(x.args.get('texto') or '').strip();titulo=str(x.args.get('titulo') or '').strip();mais={}
    if code:
        h=backlog.history(x.c).get(code);require(h,404,'Demanda não encontrada');d=h[-1]['content'];mais=dict(externo=protecao.de_fora(h[0]),**({} if titulo else dict(assunto=d['problema'][:120])));titulo=titulo or f'Demanda {code}';texto='\n'.join(filter(None,[f"Problema: {d['problema']}",f"Objetivo: {d['objetivo']}",f"Passo a passo: {d['fluxo']}",f"Regras: {d['regras']}",texto]))
    require(len(titulo)>=3,422,'Dê um nome ao trabalho');w,_=percurso.chega(x,'demanda' if code else 'pessoa',titulo,texto,x.text('chave',60,4) if x.args.get('chave') else '',rota,code,**mais)
    if rota and x.can('Executar'):percurso.comeca(x,w,rota,'pessoa')
    return dict(trabalho=w['code'],situacao='Começou' if w['estado']=='Andando' else 'Espera alguém confirmar o caminho')
def pega(x):w=percurso.trabalho(x,x.num('id',1,10**15),True);require(x.num('versao',1,10**9)==w['versao'],409,'Este trabalho mudou enquanto você lia. Confira de novo');return w
def confirmar(x):
    x.check('Executar');w=pega(x);rota=caminho(x);require(rota,422,'Escolha ao menos o primeiro setor');percurso.comeca(x,w,rota,'pessoa');return dict(trabalho=w['code'],situacao='Começou')
def cancelar(x):
    w=pega(x);require(x.actor in (w['requested_by'],w['conduz']) or x.job=='Operações',403,'Quem cancela é quem pediu, quem conduz ou Operações');require(w['estado'] in percurso.VIVOS,409,'Este trabalho já terminou');percurso.encerra(x,w,'Cancelado',x.text('motivo',300,3),x.actor);return dict(trabalho=w['code'],situacao='Cancelado')


# ---------- Padrão do setor ----------
def padrao(x):
    """Critérios, tolerância, limite de voltas, quem confere e quanto o setor pode gastar. Cada mudança é outra versão."""
    x.check('Gerenciar modelo');s=meu(x,x.text('setor',40));itens,des=(str(x.args.get(k) or '').strip()[:6000] for k in ('itens','desejaveis'));L=percurso.lista_de(dict(itens=itens,desejaveis=des));require(L,422,'Escreva ao menos um item');require(len(L)<=30,422,'Use até trinta itens somando os dois quadros')
    tol=x.num('tolerancia',0,20,0);require(tol<=sum(not i['essencial'] for i in L),422,'A tolerância não pode passar do número de itens desejáveis');P,_=percurso.agentes(x);R=x.many('revisores',list(P),10);bad=[P[i]['name'] for i in R if P[i]['status']!='Ativo' or not P[i]['validated']];require(not bad,422,'Coloque em uso antes de escolher como revisor: '+', '.join(bad))
    q=dict(itens=itens,desejaveis=des,tolerancia=tol,voltas=x.num('voltas',0,5,2),revisores=R,horas=x.num('horas',1,720,48),teto=None if x.args.get('teto') in (None,'') else x.num('teto',0,100000,kind=float),aceite=x.pick('aceite',list(ACEITES),'pessoa'),risco=x.pick('risco',['Baixo','Médio','Alto'],'Médio'),orquestrador=str(x.args.get('orquestrador') or ''),assuntos=str(x.args.get('assuntos') or '').strip()[:500])
    if q['orquestrador']:chefe(x,q['orquestrador'],s)
    old=x.items('padrao').get(s);x.save('padrao',dict(q,id=s,version=(old or {}).get('version',0)+1,autor=x.actor),'mudar padrão do setor');return dict(setor=percurso.nome(x,s),versao=(old or {}).get('version',0)+1)
def chefe(x,i,s):
    R,onde=percurso.agentes(x);r=R.get(i);require(r and r['level']=='Orquestrador',422,'Escolha um orquestrador da lista');require(percurso.escopos.sector(percurso.lugares(x),onde.get(i,''))==s,422,f"{r['name']} "+('não fica neste setor. Mude o lugar dele em Agentes ou escolha outro' if s else 'cuida de um setor só. O orquestrador da fábrica não fica em setor nenhum'))
def fabrica(x):
    x.check('Gerenciar modelo');require(not access.confined(x.c),403,'Quem cuida da fábrica inteira escolhe este orquestrador');i=str(x.args.get('orquestrador') or '');i and chefe(x,i,'');x.save('fabrica',dict(id='fabrica',orquestrador=i),'escolher orquestrador da fábrica');return dict(situacao='Gravado')
def caso(x):
    """Entrega de exemplo com a resposta certa, para provar que o revisor sabe conferir antes de confiar nele."""
    x.check('Gerenciar modelo');s=meu(x,x.text('setor',40));n=sum(c['setor']==s and c['estado']=='Ativo' for c in x.items('caso').values());require(n<20,409,'Use até vinte casos por setor');x.save('caso',dict(setor=s,nome=x.text('nome',100,3),texto=x.text('texto',8000,3),espera=x.pick('espera',['passa','barra']),estado='Ativo'),'guardar caso do padrão');return dict(casos=n+1)
def tirar_caso(x):x.check('Gerenciar modelo');c=x.get('caso',x.text('id',20));meu(x,c['setor']);x.save('caso',dict(c,estado='Retirado'),'retirar caso')
def provar(x):
    """O revisor confere os casos do setor. O resultado aparece quando ele terminar."""
    x.check('Gerenciar modelo');x.check('Executar');s=meu(x,x.text('setor',40));p=percurso.padrao(x,s);I=percurso.lista_de(p);require(I,409,'Escreva o padrão do setor antes');C=[c for c in x.items('caso').values() if c['setor']==s and c['estado']=='Ativo'];require(C,409,'Guarde ao menos um caso');A=[i for i in I if i['confere']=='agente'];P,_=percurso.agentes(x);r=next((P[i] for i in p['revisores'] if i in P and P[i]['status']=='Ativo' and P[i]['validated']),None);require(r or not A,409,'Escolha um revisor em uso no padrão do setor');v=evo.new();runs={}
    if A:
        for c in C:runs[c['id']]=percurso.manda(x,r['id'],c['texto'],A,s,f"prova|{v}|{c['id']}")['id']
    x.save('prova',dict(id=s,volta=v,padrao=p['version'],itens=I,tolerancia=p['tolerancia'],revisor=r['name'] if r else '',casos=[dict(id=c['id'],nome=c['nome'],texto=c['texto'],espera=c['espera'],partida=runs.get(c['id'])) for c in C]),'provar padrão');return dict(situacao='Prova começou' if A else 'Prova pronta',casos=len(C))
def resultado(x,v):
    """Cada caso com o que se esperava e o que o revisor respondeu."""
    out=[]
    for c in v['casos']:
        r=x.c.execute('SELECT * FROM team_runs WHERE id=%s',(c['partida'],)).fetchone() if c['partida'] else None
        if c['partida'] and not r:out.append([c['nome'],c['espera'],'fora do seu alcance','']);continue
        if r and r['estado'] in partidas.VIVAS:out.append([c['nome'],c['espera'],'conferindo','']);continue
        L=percurso.confere(x,c['texto'],v['itens'],percurso.conteudo(x,r) if r else None);ok,ruins=percurso.pesa(L,v);d=[i['texto'] for i in L if i['resultado']==DUVIDA and i['por']!='Pessoa'];deu='não terminou' if d and ok else 'passa' if ok else 'barra';out.append([c['nome'],c['espera'],deu,'Certo' if deu==c['espera'] else 'Errado: '+('; '.join(d or [i['texto'] for i in ruins]) or 'deixou passar')])
    return out


# ---------- Entrada: regras e agenda ----------
def regra(x):
    x.check('Gerenciar modelo');require(not access.confined(x.c),403,'Regra de entrada vale para a fábrica inteira. Quem cuida dela inteira escreve');rota=caminho(x);require(rota,422,'Escolha ao menos o primeiro setor');de=x.pick('de',['*',*PORTAS]);W=str(x.args.get('contem') or '').strip()[:300];require(de!='*' or W,422,'Diga de onde vem ou quais palavras o pedido traz');x.save('regra',dict(nome=x.text('nome',100,3),de=de,contem=W,rota=rota,confirma=x.args.get('confirma') is True,estado='Ativa'),'criar regra de entrada')
def agenda(x):
    x.check('Executar');rota=caminho(x);h=x.text('hora',5,5);require(re.fullmatch(r'([01]\d|2[0-3]):[0-5]\d',h),422,'Use a hora assim: 08:30');D=x.many('dias',list(DIAS));require(D,422,'Escolha ao menos um dia');require(rota,422,'Escolha ao menos o primeiro setor');x.save('agenda',dict(titulo=x.text('titulo',120,3),texto=x.text('texto',8000,3),rota=rota,hora=h,dias=D,estado='Ativa'),'marcar trabalho')
def parar(x):
    k=x.pick('tipo',['regra','agenda']);i=x.get(k,x.text('id',20));x.check('Gerenciar modelo' if k=='regra' else 'Executar');require(k=='agenda' or not access.confined(x.c),403,'Quem cuida da fábrica inteira para esta regra');x.save(k,dict(i,estado='Parada'),'parar '+k)


# ---------- Concordância ----------
def concordancia(x):
    """O parecer do revisor ao lado da decisão da pessoa. Só entra o que uma pessoa decidiu depois de um parecer."""
    G={}
    for h in x.c.execute("SELECT setor,info FROM sector_events WHERE tipo='decisão' AND info->>'revisor'<>'' AND info->'passa'<>'null'::jsonb ORDER BY created DESC LIMIT 2000"):
        i=h['info'];g=G.setdefault((h['setor'],i['revisor']),dict(nome=i['nome'],n=0,igual=0,passou=0,demais=0));aceitou=i['decisao']=='aprovar';g['n']+=1;g['igual']+=aceitou==i['passa'];g['passou']+=i['passa'] and not aceitou;g['demais']+=not i['passa'] and aceitou
    say=lambda g:'Poucas decisões para concluir' if g['n']<5 else 'Deixa passar demais: ponha casos parecidos no padrão' if g['passou']/g['n']>=.2 else 'Reprova demais: reescreva os itens que a pessoa aceita assim mesmo' if g['demais']/g['n']>=.2 else 'De acordo com as pessoas'
    return [[percurso.nome(x,s),g['nome'],g['n'],f"{round(100*g['igual']/g['n'])}%",g['passou'],g['demais'],say(g)] for (s,_),g in G.items()]


# ---------- Tela ----------
SAY={'Chegada':'Espera o setor aceitar','Espera':'Na fila do setor','Escolha':'Orquestrador escolhendo quem faz','Fazendo':'Em trabalho','Revisão':'Em revisão','Pessoa':'Espera uma pessoa'}
DITO=dict(por='escolha',porque='motivo',quem_faz='quem faz',execucao='execução',sem_conferir='itens sem conferir',decisao='decisão',passa='atende ao padrão',faltou='faltou',nome='conferido por')
def conta(h):
    """O que aconteceu, em palavras. Chave de registro e zero não ajudam quem lê."""
    fala=lambda v:'sim' if v is True else 'não' if v is False else ', '.join(map(str,v)) if isinstance(v,list) else str(v)
    return '; '.join(f"{DITO.get(k,k.replace('_',' '))}: {fala(v)}" for k,v in h['info'].items() if (v is False or v not in ('',None,[],{},0)) and k!='hash' and not (h['tipo']=='decisão' and k=='revisor'))
def historia(x):
    w=percurso.trabalho(x,x.num('id',1,10**15));n=lambda p:access.people.label(x.project,p);T=percurso.trechos(x,w['id']);H=percurso.historia(x,w['id'])
    return dict(trabalho=w['code'],situacao=w['estado'],caminho=[percurso.nome(x,s) for s in w['rota']],setores=[dict(setor=percurso.nome(x,t['setor']),situacao=t['estado'],recebeu=t['entrada'].get('texto',''),quem_fez=(t['info'].get('quem') or {}).get('titulo',''),entrega=(t['entrega'] or {}).get('texto',''),conferido=percurso.itens_em_texto(t),voltas=t['volta']) for t in T],
        historia=[dict(quando=evo.hora(h['created'].isoformat()),quem=n(h['quem']),o_que=h['tipo'],setor=percurso.nome(x,h['setor']) if h['setor'] else '',detalhe=conta(h)) for h in H])
def cartao(x,w):
    T=percurso.trechos(x,w['id']);n=lambda p:access.people.label(x.project,p);b=dict(id=w['id'],versao=w['versao']);forms=[];A=[evo.action('historia','Ver história',id=w['id'])];rows=[];avisos=[];atalho=''
    q=w['info'].get('sugestao') or {}
    if w['estado']=='Triagem':
        avisos.append(('Sugestão: '+' → '.join(percurso.nome(x,s) for s in q['rota'])+'. ' if q.get('rota') else 'Sem sugestão de setor. ')+q.get('porque',''))
        if x.can('Executar'):forms.append(evo.form('confirmar','Confirmar o caminho',*campos_caminho(x,q.get('rota',[]),False),extra=b))
    if w['estado'] in percurso.VIVOS and (x.actor in (w['requested_by'],w['conduz']) or x.job=='Operações'):forms.append(evo.form('cancelar','Cancelar trabalho',F('motivo','Motivo'),extra=b,confirm=True))
    for t in T:
        i=t['info'];r=(t['parecer'] or {}).get('revisor') or i.get('revisor') or {};L=(t['parecer'] or {}).get('itens',[]);why=i.get('motivo','') or (i.get('pedido') or {}).get('motivo','') or (i.get('recusa') and 'Recusou: '+i['recusa']) or (f"{sum(k['resultado']==ATENDE for k in L)} de {len(L)} itens atendem" if L else '')
        if t['estado'] in ('Espera','Fazendo','Escolha','Revisão') and i.get('motivo'):avisos.append(f"{percurso.nome(x,t['setor'])} espera: {i['motivo']}");atalho=i.get('atalho')
        if t['estado']=='Fazendo' and x.c.execute("SELECT EXISTS(SELECT 1 FROM team_tasks WHERE run=%s AND estado='Pessoa') OR EXISTS(SELECT 1 FROM flow_steps WHERE run=%s AND estado='Pessoa') ok",(t['partida'],t['corrida'])).fetchone()['ok']:avisos.append(f"{percurso.nome(x,t['setor'])}: quem faz parou e espera a decisão de uma pessoa. Veja em Minhas atividades.")
        if q_:=percurso.sem_quem(x,w,t):avisos.append(f"{percurso.nome(x,t['setor'])}: {q_}.")
        rows.append([f"{t['n']}. {percurso.nome(x,t['setor'])}",SAY.get(t['estado'],t['estado'])+(' · atrasado' if i.get('atrasou') and t['estado'] in percurso.ABERTOS else ''),(i.get('quem') or {}).get('titulo','—'),r.get('nome','—'),t['volta'],evo.hora(t['prazo'].isoformat()) if t['prazo'] else '—',why[:220] or '—'])
    # O assunto fica com o pedido original: só aparece para quem alcança o primeiro setor ou fez o pedido.
    assunto=percurso.pedido(x,w).get('assunto','');G={}
    for t in T:
        for k,v in percurso.limitado(x,t).items():G[k]=G.get(k,0)+v
    return evo.card(f"{w['code']} · {w['titulo']}",f"Veio de: {PORTAS[w['origem']['de']]}"+(f" {w['demanda']}" if w['demanda'] else '')+f". Pedido por {n(w['requested_by'])} em {evo.hora(w['created'].isoformat())}",'Assunto: '+assunto if assunto else '',*avisos,w['info'].get('motivo',''),f"Custo até agora: {fin112.shown(G)}" if T else '',badge=w['estado'],key=w['code'],actions=A,forms=forms,table=evo.table(['Setor','Situação','Quem faz','Quem confere','Voltas','Prazo','Por quê'],rows,'Caminho de '+w['code']) if rows else None,atalho=dict(tela=atalho,nome='Abrir '+('Fluxos' if atalho=='Fluxos' else 'Equipes de IA')) if atalho else None)
def view(x):
    M=x.can('Gerenciar modelo');E=x.can('Editar');W=x.c.execute("SELECT * FROM sector_works ORDER BY (estado IN ('Triagem','Andando')) DESC,id DESC LIMIT 30").fetchall();tri=[w for w in W if w['estado']=='Triagem'];S=percurso.setores(x);R,onde=percurso.agentes(x);P=[dict(id=k,name=r['label']) for k,r in R.items() if r['status']=='Ativo'];cards=[]
    for s in opcoes(x,True):
        k=s['id'];p=percurso.padrao(x,k);n=S[k];o,why=percurso.orquestrador(x,k);L=percurso.lista_de(p);ap,fora=percurso.aptas(x,k);C=[c for c in x.items('caso').values() if c['setor']==k and c['estado']=='Ativo'];pv=x.items('prova').get(k);b=dict(setor=k);carga=x.c.execute('SELECT count(*) n,count(*) FILTER (WHERE prazo<now()) atrasados FROM sector_legs WHERE setor=%s AND estado=ANY(%s)',(k,list(percurso.ABERTOS))).fetchone()
        forms=[evo.form('padrao','Mudar o padrão',F('itens','O que a entrega precisa ter, um item por linha','textarea',value=p['itens'],help='Comece com “contém:”, “não contém:”, “mínimo de letras:” ou “cita a fonte” para a plataforma conferir sozinha. Outros itens vão para o revisor. Com “pessoa:”, só uma pessoa confere.'),F('desejaveis','O que é bom ter, um item por linha','textarea',value=p['desejaveis'],optional=True),F('tolerancia','Quantos itens desejáveis podem faltar','number',value=p['tolerancia']),F('voltas','Quantas vezes volta a quem fez','number',value=p['voltas']),
                F('revisores','Agentes que podem conferir','multi',P,a_vista=True,value=p['revisores'],optional=True),F('orquestrador','Orquestrador do setor','text',[dict(id=i,name=r['name']) for i,r in R.items() if r['level']=='Orquestrador' and percurso.escopos.sector(percurso.lugares(x),onde.get(i,''))==k],value=p['orquestrador'],optional=True),F('assuntos','Assuntos do setor, separados por vírgula',value=p['assuntos'],optional=True,help='Ajudam a triagem a sugerir este setor.'),
                F('horas','Prazo do setor em horas','number',value=p['horas']),F('teto','Teto de gasto por trabalho','number',value='' if p['teto'] is None else p['teto'],optional=True),F('aceite','Quando chega de outro setor','text',[dict(id=a,name=v) for a,v in ACEITES.items()],value=p['aceite']),F('risco','Risco do trabalho deste setor','text',['Baixo','Médio','Alto'],value=p['risco'],help='Só trabalho de risco baixo pode dispensar uma pessoa, e só com uma exceção aprovada em Autonomia e emergência.'),extra=b),
            evo.form('caso','Guardar um caso',F('nome','Nome do caso'),F('texto','Entrega de exemplo','textarea'),F('espera','O revisor deve','text',[dict(id='passa',name='Deixar passar'),dict(id='barra',name='Barrar')],value='barra'),extra=b)] if M else []
        A=([evo.action('provar','Provar o revisor',confirm='Os casos do setor vão para o revisor agora.',**b)] if M and C and L else [])+([evo.action('tirar_caso','Retirar caso: '+c['nome'][:40],confirm=True,id=c['id']) for c in C] if M else [])
        cards.append(evo.card(s['name'],'Responde: '+(', '.join(access.people.label(x.project,q) for q in percurso.responsaveis(x,k)) or 'ninguém com acesso'),'Orquestrador: '+(o['name'] if o else why or 'nenhum; fica com quem tem menos trabalho'),'Quem pode fazer: '+(', '.join(a['titulo'] for a in ap) or 'ninguém ainda'),'Não pode começar: '+'; '.join(fora[:4]) if fora else '','Confere: '+(', '.join(R[i]['name'] for i in p['revisores'] if i in R) or 'nenhum revisor. Tudo vai direto a uma pessoa'),f"{len(L)} itens no padrão, {p['tolerancia']} desejáveis podem faltar, volta até {p['voltas']} vezes" if L else 'Sem padrão escrito',f"{len(C)} caso(s) guardados" if C else '',
            badge=f"{carga['n']} em curso"+(f", {carga['atrasados']} em atraso" if carga['atrasados'] else ''),key=k,actions=A,forms=forms,table=evo.table(['Caso','Esperado','Revisor','Resultado'],resultado(x,pv),f"Prova com {pv['revisor'] or 'as regras'}, padrão versão {pv['padrao']}") if pv else None))
    rota=lambda r:' → '.join(percurso.nome(x,s) for s in r);regras=[evo.card(r['nome'],'Vem de: '+('qualquer lugar' if r['de']=='*' else PORTAS[r['de']]),r['contem'] and 'Fala de: '+r['contem'],'Vai para: '+rota(r['rota']),'Começa sem ninguém confirmar' if r['confirma'] else 'Uma pessoa confirma',badge=r['estado'],key=r['id'],actions=[evo.action('parar','Parar regra',confirm=True,tipo='regra',id=r['id'])] if M and r['estado']=='Ativa' else []) for r in evo.novos(x.items('regra').values())]
    marcadas=[evo.card(a['titulo'],f"{', '.join(a['dias'])} às {a['hora']}",'Vai para: '+rota(a['rota']),'Não chegou na hora marcada: '+a['falha'] if a.get('falha') else '',badge=a['estado'],key=a['id'],actions=[evo.action('parar','Parar agenda',confirm=True,tipo='agenda',id=a['id'])] if x.can('Executar') and a['estado']=='Ativa' else []) for a in evo.novos(x.items('agenda').values())];og,why=percurso.orquestrador(x);cc=concordancia(x)
    return dict(title=AREA,intro='O pedido chega, o setor distribui, a equipe faz, outro agente confere e uma pessoa decide.',sections=[
        *([evo.section('Novo trabalho','Escolha os setores ou deixe em branco para a plataforma sugerir.',open=not W,forms=[evo.form('novo','Levar a um setor',F('titulo','Nome do trabalho',optional=True,a_vista=True),F('texto','O que precisa ser feito','textarea',optional=True,a_vista=True),F('demanda','Código da demanda',optional=True,a_vista=True,help='Como D12. O texto da demanda entra no pedido, e a demanda continua com as aprovações dela.'),*campos_caminho(x))])] if E else []),
        *([evo.section(f'Triagem · {len(tri)}','Chegaram e esperam alguém confirmar por onde passam.',cards=[cartao(x,w) for w in tri])] if tri else []),
        evo.section(f'Trabalhos · {len(W)-len(tri)}',cards=[cartao(x,w) for w in W if w['estado']!='Triagem']),
        evo.section(f'Setores · {len(cards)}','O padrão diz o que uma entrega precisa ter para sair do setor.',cards=cards),
        evo.section('O revisor concorda com as pessoas?','' if cc else 'Ainda não há decisão depois de um parecer.',open=bool(cc),table=evo.table(['Setor','Revisor','Decisões','Concordância','Deixou passar','Reprovou demais','Leitura'],cc) if cc else None),
        evo.section('Regras de entrada','Portal, e-mail, Slack e API só viram trabalho quando uma regra diz.',open=False,cards=regras,forms=[evo.form('regra','Nova regra',F('nome','Nome da regra'),F('de','De onde vem','text',[dict(id='*',name='Qualquer lugar'),*[dict(id=k,name=v) for k,v in PORTAS.items()]],value='portal'),F('contem','Palavras do pedido, separadas por vírgula',optional=True),*campos_caminho(x,opcional=False),F('confirma','Começar sem ninguém confirmar','checkbox',value=False))] if M else []),
        evo.section('Agenda','Trabalhos que chegam sozinhos em dia e hora marcados.',open=False,cards=marcadas,forms=[evo.form('agenda','Marcar trabalho',F('titulo','Nome do trabalho'),F('texto','O que precisa ser feito','textarea'),*campos_caminho(x,opcional=False),F('dias','Dias','multi',[dict(id=d,name=n) for d,n in zip(DIAS,('Segunda','Terça','Quarta','Quinta','Sexta','Sábado','Domingo'))]),F('hora','Hora',value='08:00'))] if x.can('Executar') else []),
        evo.section('Orquestrador da fábrica','Sugere o caminho quando nenhuma regra nem assunto combina. Não manda dentro dos setores.',open=False,cards=[evo.card(og['name'] if og else 'Nenhum',why)],forms=[evo.form('fabrica','Escolher orquestrador',F('orquestrador','Orquestrador','text',[dict(id=i,name=r['name']) for i,r in R.items() if r['level']=='Orquestrador' and not percurso.escopos.sector(percurso.lugares(x),onde.get(i,''))],value=(x.items('fabrica').get('fabrica') or {}).get('orquestrador',''),optional=True))] if M else [])])


OPS=dict(novo=novo,confirmar=confirmar,cancelar=cancelar,padrao=padrao,fabrica=fabrica,caso=caso,tirar_caso=tirar_caso,provar=provar,regra=regra,agenda=agenda,parar=parar,historia=historia)
READS=('historia',)
