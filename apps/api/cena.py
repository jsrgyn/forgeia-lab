"""Fábrica ao vivo: a cena do escritório. O quadro sai uma vez; depois só entram os fatos novos, na ordem em que foram gravados.
Só leitura. A situação de cada agente é a mesma do monitor: nenhum estado aparece sem o fato que o originou."""
import json,time
from datetime import datetime,timedelta,timezone
from fastapi import Request
from fastapi.responses import StreamingResponse
import access,agents,ambiente,ausencias,fatos,monitor,office,profiles83,profissoes,roster
from catalog import authorize,connect,dict_row,identity,require,router

AREA='Fábrica ao vivo'
LINHA=60      # fatos recentes que já entram na linha do tempo
LOTE=500      # fatos por resposta
LONGE=5000    # daqui para cima é mais barato montar o quadro de novo
TRECHO=200    # fatos por parte da reprodução
CADASTROS=(roster.AREA,ausencias.AREA)
COLUNAS='n,utc,agente,atividade,tipo,demanda,tentativa,fato,fase,marca,nivel,de,para,texto'

REGRAS=dict(ordem=fatos.ORDEM,ativas=fatos.ATIVAS,breves=fatos.BREVES,passageira=fatos.PASSAGEIRA,fases=fatos.FASES)


def marca(c):
    """Última mudança de cadastro que muda o cenário: agente, setor ou lugar."""
    r=access.aberta(c,lambda:c.execute('SELECT max(seq) n FROM admin_log WHERE area=ANY(%s)',(list(CADASTROS),)).fetchone());return r['n'] or 0
def cursor(c):
    """O último fato gravado. Lido antes dos fatos: o que chegar no meio fica para a próxima resposta."""
    r=c.execute('SELECT f FROM live_clock WHERE project=lab_project()').fetchone();return r['f'] if r else 0
def fila(c):return c.execute("SELECT count(*)::int n FROM jobs WHERE state='fila'").fetchone()['n']


class Elenco:
    """Quem está na cena e onde. Pessoa e agente fora do alcance aparecem só como "outro setor"."""
    def __init__(e,o):
        c=o.c;e.o=o;e.todos=roster.roster(c,o.org,o.project);e.pool={k:r for k,r in e.todos.items() if r['status'] not in ('Rascunho','Em avaliação','Inativo')}
        e.where=roster.placed(c,e.pool);e.nodes=o.every(lambda:roster.sectors(c));e.jobs=profissoes.all_(c)
    def ponta(e,v):
        if not v:return None
        if v in e.todos:return dict(id=v,nome=e.todos[v]['label'],quem='agente')
        if v in e.o.rows:return dict(id=v,nome=e.o.name(v),quem='pessoa')
        return dict(id='',nome=dict(orquestrador='Orquestrador',verificador='Verificador automático').get(v,'Outro setor'),quem=v if v in ('orquestrador','verificador') else 'fora')
    def fato(e,x):return dict({k:x[k] for k in COLUNAS.split(',') if k not in ('de','para')},nome=e.todos[x['agente']]['label'] if x['agente'] in e.todos else 'Agente fora de uso',de=e.ponta(x['de']),para=e.ponta(x['para']))
    def cenario(e):
        """Escritório → setor → mesas. Quem coordena outros agentes do lugar senta na mesa de chefia."""
        chefia={r['superior'] for r in e.pool.values() if r['superior']};mesas=[]
        for k,r in e.pool.items():
            n=e.nodes.get(e.where.get(k,'')) or {};up=e.nodes.get(str(n.get('parent') or '')) or {}
            mesas.append(dict(id=k,nome=r['label'],codigo=r['code'],funcao=r['function'],profissao=(e.jobs.get(r['profession']) or {}).get('nome') or r['function'],cor=r['color'],nivel=r['level'],cadastro=r['status'],setor=str(n.get('id') or 'area:'+r['area']),chefe=r['superior'] if r['superior'] in e.pool else '',chefia=k in chefia,responsavel=r['human'],
                sala=n.get('name') or r['area'],escritorio=(up.get('name') if up else n.get('name') if n.get('kind')=='Unidade' else '') or 'Escritório'))
        humanos=sorted({r['human'] for r in e.pool.values() if r['human']});o=e.o;up=lambda n:(e.nodes.get(str(n['parent'] or '')) or {}).get('name') or 'Escritório'
        # Setor sem ninguém também é uma sala: vazia, no lugar dela.
        vazias=[dict(id=i,nome=n['name'],escritorio=up(n)) for i,n in e.nodes.items() if n['kind']=='Setor' and not n['archived'] and i not in {m['setor'] for m in mesas} and (not o.limited or i in o.nodes)]
        return dict(mesas=mesas,vazias=vazias,pessoas=[dict(id=h,nome=o.name(h)) for h in humanos])


def quadro(o,args):
    """Tudo de uma vez: só ao abrir, ao mudar o cadastro ou ao voltar de muito longe."""
    campos(args);c=o.c;ate=cursor(c);selo=marca(c);e=Elenco(o);S,B=fatos.abertas(c,ate),fatos.breves(c,ate)
    linha=c.execute(f"SELECT {COLUNAS} FROM agent_facts WHERE marca<>'fim' AND n<=%s ORDER BY n DESC LIMIT %s",(ate,LINHA)).fetchall()
    return dict(e.cenario(),cursor=ate,cadastro=selo,fila=fila(c),agora=time.time(),abertas=[e.fato(x) for v in S.values() for x in v],breves=[e.fato(x) for x in B.values()],linha=[e.fato(x) for x in reversed(linha)],
        regras=REGRAS,planos=planos(o),demonstra=ambiente.trial(),abre=abre(o),dias=min(30,fatos.RETENCAO))
def abre(o):return dict(atividade='Ler' in o.acts,monitor='Ler' in o.acts,cadastra=o.gere)
def cenario(o,args):
    """Só o cadastro, sem refazer a situação de ninguém."""
    campos(args);selo=marca(o.c);return dict(Elenco(o).cenario(),cadastro=selo)
def planos(o):return office.plans(o.c,o.project)
def arvore(o,args):campos(args);return dict(planos=planos(o))
def novidades(o,args):
    """O que foi gravado depois do cursor. Sem lacuna e sem repetição: o número do fato segue a ordem da gravação."""
    campos(args,('cursor',));k=args['cursor'];require(type(k) is int and k>=0,422,'Posição inválida');c=o.c;ate=cursor(c);base=dict(cadastro=marca(c),fila=fila(c),agora=time.time())
    if k>ate or ate-k>LONGE:return dict(base,refaz=True,cursor=k,fatos=[],mais=False)
    rows=c.execute(f"SELECT {COLUNAS} FROM agent_facts WHERE marca<>'fim' AND n>%s AND n<=%s ORDER BY n LIMIT %s",(k,ate,LOTE)).fetchall() if ate>k else [];full=len(rows)==LOTE;e=Elenco(o) if rows else None
    return dict(base,refaz=False,cursor=rows[-1]['n'] if full else ate,fatos=[e.fato(x) for x in rows],mais=full)


# ---------- Um agente ----------
PASSAGENS=('atribuída','transferida','entregue','devolvida','retomada','pergunta','respondida','aceita','reprovada')
def agente(o,args):
    """O painel da mesa: o que faz, desde quando, por onde o trabalho passou e quem responde por ele."""
    campos(args,('id',));k=args['id'];require(isinstance(k,str) and len(k)<=80,422,'Escolha um agente');c=o.c;e=Elenco(o);require(k in e.pool,404,'Agente não encontrado');r=e.pool[k]
    S,B=fatos.abertas(c).get(k,[]),fatos.breves(c).get(k);sit,top=fatos.situacao(r['status'],S,B);boss=e.todos.get(r['superior']) or (r['superior'] and o.every(lambda:roster.roster(c,o.org,o.project)).get(r['superior'])) or {}
    T=monitor.titulos(c,[x['demanda'] for x in S]) if 'Ler' in o.acts else {};s=profiles83.state(c,o.project);tied=s['assignment'].get(k) or {};name=lambda i:s['profile'].get(i,{}).get('name','')
    last=c.execute(f"SELECT {COLUNAS} FROM agent_facts WHERE agente=%s AND fato=ANY(%s) AND marca<>'fim' ORDER BY n DESC LIMIT 8",(k,list(PASSAGENS))).fetchall();n=e.nodes.get(e.where.get(k,'')) or {}
    return dict(id=k,nome=r['label'],codigo=r['code'],funcao=r['function'],profissao=(e.jobs.get(r['profession']) or {}).get('nome') or r['function'],setor=n.get('name') or r['area'],chefe=boss.get('label',''),responsavel=o.name(r['human']),cadastro=r['status'],situacao=sit,fato=top and top['texto'],desde=top and top['utc'],
        persona=name(r['persona'] or tied.get('principal','')),especialidades=[x for x in map(name,r['specialties'] or tied.get('specializations',[])) if x],
        abertas=[dict(id=x['atividade'],tipo=x['tipo'],demanda=x['demanda'],titulo=T.get(x['demanda']) or '',fase=x['fase'],fato=x['texto'],desde=x['utc']) for x in sorted(S,key=lambda x:-x['n'])[:10]],total=len(S),passagens=[e.fato(x) for x in last],abre=abre(o))


# ---------- Reprodução e demonstração ----------
def reproducao(o,args):
    """Um trecho do que já aconteceu, com a situação de antes dele. `antes`: número do fato em que o trecho termina."""
    campos(args,(),('antes',));k=args.get('antes');require(k is None or type(k) is int and k>0,422,'Posição inválida');c=o.c;e=Elenco(o);since=datetime.now(timezone.utc)-timedelta(days=30);ate=cursor(c)
    rows=c.execute(f"SELECT {COLUNAS} FROM agent_facts WHERE marca<>'fim' AND n<=%s AND utc>%s ORDER BY n DESC LIMIT %s",(min(ate,k-1) if k else ate,since,TRECHO+1)).fetchall();part=rows[:TRECHO][::-1]
    if not part:return dict(fatos=[],abertas=[],breves=[],antes=None)
    base=part[0]['n']-1;return dict(fatos=[e.fato(x) for x in part],abertas=[e.fato(x) for v in fatos.abertas(c,base).values() for x in v],breves=[e.fato(x) for x in fatos.breves(c,base,True).values()],antes=part[0]['n'] if len(rows)>TRECHO else None)
def demonstracao(o,args):
    """Cem agentes inventados e um roteiro em volta. Não lê nem grava nada da fábrica, e só existe na simulação."""
    campos(args);require(ambiente.trial(),404,'A demonstração só existe na simulação');P=office.demonstration();now=time.time();mesas=[];roles=list(agents.SPECIALTIES);chefes={}
    for i,p in enumerate(P):
        boss=chefes.setdefault(p['area'],p['id']);mesas.append(dict(id=p['id'],nome=p['name'],codigo=f'EX{i+1}',funcao=roles[i%len(roles)],profissao=roles[i%len(roles)],cor=roster.COLORS[i%len(roster.COLORS)],nivel='Líder' if boss==p['id'] else 'Executor',cadastro='Ativo',setor='demo:'+p['area'],sala=p['area'],escritorio='Escritório de exemplo',chefe='' if boss==p['id'] else boss,chefia=boss==p['id'],responsavel='exemplo'))
    humano=dict(id='exemplo',nome='Pessoa de exemplo',quem='pessoa');ag=lambda m:dict(id=m['id'],nome=m['nome'],quem='agente');F=[]
    def put(m,k,fato,fase,texto,de=None,para=None,nivel='Informação'):F.append(dict(n=len(F)+1,utc=None,agente=m['id'],nome=m['nome'],atividade=f'exemplo-{k}',tipo='Execução',demanda=f'EX{k:03}',tentativa=1,fato=fato,fase=fase,marca='fato',nivel=nivel,de=de,para=para,texto=texto))
    for k in range(40):
        a,b=mesas[(k*7)%100],mesas[(k*7+25+k%3)%100]
        put(a,k,'atribuída','Recebendo','Recebeu um exemplo',humano,ag(a));put(a,k,'iniciada','Lendo','Abriu a entrada');put(a,k,'busca','Pesquisando','Consultou as fontes ligadas');put(a,k,'motor','Pensando','Chamou o motor de IA');put(a,k,'produção','Trabalhando','Monta o resultado')
        if k%4==1:put(a,k,'pergunta','Com dúvida','Fez uma pergunta',ag(a),humano,'Aviso');put(a,k,'retomada','Recebendo','A dúvida foi respondida',humano,ag(a))
        put(a,k,'transferida','Passando','Passou o exemplo para outro agente',ag(a),ag(b));put(b,k,'atribuída','Recebendo','Recebeu o exemplo',ag(a),ag(b));put(b,k,'produção','Revisando' if k%3==0 else 'Trabalhando','Confere o exemplo');put(b,k,'entregue','Passando','Entregou o resultado',ag(b),humano);put(b,k,'aguarda decisão','Aguardando aprovação','Espera uma pessoa conferir',ag(b),humano)
        put(b,k,'aceita','Concluindo','A entrega foi aceita',humano,ag(b))
    return dict(mesas=mesas,vazias=[],pessoas=[dict(id='exemplo',nome='Pessoa de exemplo')],cursor=0,cadastro=0,fila=sum(p['state']=='Recebendo' for p in P),agora=now,abertas=[],breves=[],linha=[],roteiro=F,regras=REGRAS,planos=[],demonstra=True,abre=dict(atividade=False,monitor=False,cadastra=False))


def campos(args,need=(),maybe=()):require(set(need)<=set(args)<=set(need)|set(maybe),422,'Verifique os campos')
OPS=dict(quadro=quadro,cenario=cenario,novidades=novidades,planos=arvore,agente=agente,reproducao=reproducao,demonstracao=demonstracao)
@router.post('/cena/{project}')
def cena(project:str,request:Request,body:dict|None=None):
    body=dict(body or {});op=body.pop('op','quadro');stream=body.pop('stream',False);require(op in OPS and type(stream) is bool and (not stream or op=='novidades'),404,'Consulta inexistente');require(access.extras(project),404)
    def le():
        """Cada leitura confere a sessão e a permissão de novo: quem perdeu o acesso para de ver no próximo lote."""
        person=identity(request,project)
        with access.vez(),connect() as db:c=db.cursor(row_factory=dict_row);access.reading(True);authorize(c,request,project,person,'Ler','paineis');return OPS[op](monitor.olhar(c,project,person),body)
    first=le()
    if not stream:return first
    def corre():
        out=first
        for i in range(5):
            if i:
                time.sleep(.2 if out['mais'] else .75)
                try:out=le()
                except Exception:return   # A próxima chamada diz o motivo, com o código certo.
            body['cursor']=out['cursor'];yield f"id: {out['cursor']}\ndata: {json.dumps(out,default=str,ensure_ascii=False)}\n\n"
            if out['refaz']:return
    return StreamingResponse(corre(),media_type='text/event-stream',headers={'Cache-Control':'no-store'})
