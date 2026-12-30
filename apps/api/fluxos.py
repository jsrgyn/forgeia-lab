"""Fluxos: o cadastro do caminho, os casos que provam cada versão e as corridas. A tela, a lista e o arquivo YAML mostram o mesmo registro.
Publicar exige conferência sem pendência e todos os casos passando. Quem está correndo continua na versão com que começou."""
import base64,difflib
from datetime import datetime,timedelta
from fastapi import HTTPException
import access,backlog,corridas,designer,evo,fluxo,formato,partidas
from catalog import digest,require

AREA='Fluxos'
ESTADOS=('Rascunho','Em uso','Pausado','Encerrado')
def fluxos(x):return x.items('fluxo',AREA)


# ---------- Registro e arquivo ----------
def atual(x,base=True):
    f=x.get('fluxo',x.text('id',20),AREA);require(not base or 'base' not in x.args or x.num('base',0,99999)==f['version'],409,f"O fluxo está na versão {f['version']}. Atualize antes de salvar");return f
def recebido(x):
    """O desenho que veio da tela ou do arquivo, na forma única."""
    if x.args.get('yaml') is not None:d,lines,_=formato.ler(x.args['yaml']);return fluxo.canonica(d,lines)
    d=x.args.get('desenho');require(isinstance(d,dict),422,'Falta o desenho do fluxo');limpa=lambda v:{k:limpa(i) for k,i in v.items() if i not in ('',None,[])} if isinstance(v,dict) else [limpa(i) for i in v] if isinstance(v,list) else v
    q=fluxo.canonica(limpa(d));t=fluxo.texto(q);require(len(t)<=formato.TOPO,413,'O fluxo passa de 60 mil letras');evo.safe(q);return q
def guarda(x,q,f,como,**mais):
    require(not any(o['nome']==q['nome'] and (not f or o['id']!=f['id']) and o['estado']!='Encerrado' for o in fluxos(x).values()),409,f"Já existe o fluxo {q['nome']}. Abra esse fluxo para mudar, ou troque o nome")
    out=dict(f or dict(ativo=None,estado='Rascunho',setor='',responsavel=x.actor),nome=q['nome'],spec=q,version=(f or {}).get('version',0)+1,autor=x.actor,**mais);out['hash']=digest(q);out['history']=((f or {}).get('history',[])+[dict(version=out['version'],by=x.actor,at=evo.now(),hash=out['hash'],como=como,texto=fluxo.texto(q))])[-30:]
    return x.save('fluxo',out,como,area=AREA)
def pendencias(x,f):
    P,*_=corridas.confere(x,f);return [dict(no=n,texto=t) for n,t in P]
def conferir(x):
    """O que falta, por etapa, e o resultado dos casos. Não grava."""
    f=atual(x,False) if x.args.get('id') else dict(id='novo',version=0,estado='Rascunho',ativo=None);q=recebido(x) if x.args.get('desenho') is not None or x.args.get('yaml') is not None else f['spec'];f=dict(f,spec=q,nome=q['nome'],hash=digest(q));P=pendencias(x,f);C=fluxo.prova(q) if not fluxo.confere(q) else []
    return dict(pendencias=P,frases=[t[0].upper()+t[1:] for t in fluxo.frases(q,[(p['no'],p['texto']) for p in P])],casos=C,texto=fluxo.texto(q),desenho=q,pronto=not P and bool(C) and all(c['ok'] for c in C),igual=bool(x.args.get('id')) and f['hash']==fluxos(x).get(f['id'],{}).get('hash'))
def salvar(x):
    x.check('Gerenciar modelo');f=atual(x) if x.args.get('id') else None;require(not f or f['estado']!='Encerrado',409,'Este fluxo foi encerrado');q=recebido(x);require(not f or digest(q)!=f['hash'],409,'Nada mudou')
    s=guarda(x,q,f,'gravar fluxo');P=pendencias(x,s);return dict(id=s['id'],versao=s['version'],falta=[t for t in fluxo.frases(q,[(p['no'],p['texto']) for p in P])] or 'Nada. Confira os casos e publique')
def desenhar(x):
    """O desenho e o que cada etapa pode usar nesta fábrica."""
    import ferramentas,roster
    f=atual(x,False) if x.args.get('id') else None;R=[r for r in roster.roster(x.c,x.org,x.project).values() if r['status']=='Ativo' and r['validated']];J=access.jobs(x.project);nome=lambda p:access.people.label(x.project,p);T=ferramentas.registro(x)
    por={t.chave:t for t in T.values()};mine={r['id']:[dict(id=por[i].nome,nome=por[i].rotulo,entradas=list(por[i].entrada.get('properties',{})),muda=por[i].risco!=ferramentas.LEITURA) for i in r['tools'] if i in por]+[dict(id=t.nome,nome=t.rotulo,entradas=list(t.entrada.get('properties',{})),muda=t.risco!=ferramentas.LEITURA) for t in T.values() if t.trabalho] for r in R}
    return dict(desenho=f['spec'] if f else None,base=f['version'] if f else 0,opcoes=dict(tipos=fluxo.TIPOS,agentes=[dict(id=r['id'],nome=r['label'],ferramentas=mine[r['id']]) for r in R],equipes=[dict(id=e['nome'],nome=e['spec'].get('titulo') or e['nome'],entradas=[n['nome'] for n in (e.get('ativo') or e)['spec'].get('entradas',[])]) for e in x.items('equipe','Equipes de agentes').values() if e['estado']=='Ativa'],
        fluxos=[dict(id=g['nome'],nome=g['spec'].get('titulo') or g['nome'],entradas=[c['nome'] for c in g['spec'].get('campos',[]) if c.get('entrada')]) for g in fluxos(x).values() if g['estado']=='Em uso' and (not f or g['id']!=f['id'])],pessoas=[dict(id=p,nome=nome(p)) for p in J],funcoes=sorted(set(J.values())),juncoes=fluxo.JUNCOES))
def exportar(x):
    f=atual(x,False);return dict(name=f['nome']+'.yaml',content=base64.b64encode(fluxo.texto(f['spec']).encode()).decode(),info=dict(versao=f['version']))
def comparar(x):
    f=atual(x,False);H={h['version']:h['texto'] for h in f['history']};a,b=x.num('de',1,99999),x.num('ate',1,99999);require(a in H and b in H,404,'Versão fora do histórico')
    return dict(diferenca='\n'.join(difflib.unified_diff(H[a].splitlines(),H[b].splitlines(),f'versão {a}',f'versão {b}',lineterm='')) or 'Sem diferença')
def publicar(x):
    """Põe a versão em uso. Conferência, casos e permissões são refeitos agora, e não quando foram vistos."""
    x.check('Gerenciar modelo');f=atual(x);require(f['estado']!='Encerrado',409,'Este fluxo foi encerrado');q=f['spec'];require((f.get('ativo') or {}).get('version')!=f['version'],409,'Esta versão já está em uso');P=pendencias(x,f);require(not P,409,'Falta acertar: '+'; '.join(fluxo.frases(q,[(p['no'],p['texto']) for p in P])[:5]))
    require(q.get('casos'),409,'Guarde ao menos um caso de teste antes de publicar');R=fluxo.prova(q);ruim=[f"{r['caso']}: {r['falta']}" for r in R if not r['ok']];require(not ruim,409,'Há caso que não passa. '+'; '.join(ruim[:3]))
    n=x.c.execute("SELECT count(*) n FROM flow_runs WHERE fluxo=%s AND estado IN ('Executando','Pausada')",(f['id'],)).fetchone()['n'];x.save('fluxo',dict(f,estado='Em uso',ativo={k:f[k] for k in ('version','spec','hash','nome')},publicou=x.actor),'publicar fluxo',area=AREA)
    return dict(id=f['id'],versao=f['version'],casos=f'{len(R)} passaram',corridas_em_curso=f'{n} continuam na versão com que começaram' if n else 'Nenhuma')
def situacao(x):
    x.check('Gerenciar modelo');f=atual(x);acao=x.pick('acao',('pausar','voltar','encerrar'));de,para=dict(pausar=('Em uso','Pausado'),voltar=('Pausado','Em uso'),encerrar=(f['estado'],'Encerrado'))[acao];require(f['estado']==de!=para,409,f"O fluxo está em {f['estado'].lower()}")
    x.save('fluxo',dict(f,estado=para),acao+' fluxo',area=AREA);return dict(situacao=para)
def dono(x):
    """Setor e pessoa responsável. São desta fábrica e não vão no arquivo."""
    import equipes
    x.check('Gerenciar modelo');f=atual(x);x.save('fluxo',dict(f,**equipes.dono(x)),'mudar dados do fluxo',area=AREA);return dict(situacao='Gravado')


# ---------- De onde nasce ----------
def do_processo(x):
    """Um processo de aprovações do Designer, aberto neste motor. O processo de origem continua como está."""
    x.check('Gerenciar modelo');p=designer.rows(x.c,x.project).get(x.text('processo',60));require(p and 'done' not in p,404,'Processo indisponível');q=fluxo.do_processo(p);nome=q['nome'];q=dict(q,nome=formato.apelido(nome,[f['nome'] for f in fluxos(x).values()]));s=guarda(x,q,None,'abrir processo como fluxo',processo=dict(id=p['id'],versao=p['version'],hash=p['hash']));return dict(id=s['id'],etapas=len(q['nos']),situacao='Rascunho')
def da_equipe(x):
    """Leva uma equipe pronta para dentro de um fluxo novo, com uma pessoa conferindo no fim. Nada da equipe é refeito."""
    x.check('Gerenciar modelo');e=x.get('equipe',x.text('equipe',20),'Equipes de agentes');require(e['estado']=='Ativa' and e.get('ativo'),409,'Teste e ative a equipe antes');q=fluxo.da_equipe(e['nome'],e['spec'].get('titulo') or e['nome'],e['ativo']['spec'].get('entradas',[]));q=dict(q,nome=formato.apelido(q['nome'],[f['nome'] for f in fluxos(x).values()]));s=guarda(x,q,None,'levar equipe para fluxo',setor=e.get('setor',''));return dict(id=s['id'],situacao='Rascunho. Confira e publique')
MODELO=dict(versao=1,nome='pedido-com-valor',titulo='Pedido com valor',objetivo='Calcula o total de um pedido, separa o que precisa de aprovação e registra o caminho.',campos=[dict(nome='pedido',descricao='O que está sendo pedido',entrada=True,exemplo='Dez cadeiras'),dict(nome='quantidade',tipo='numero',descricao='Quantidade',entrada=True,exemplo=10),dict(nome='preco',tipo='numero',descricao='Preço de cada um',entrada=True,exemplo=80),dict(nome='total',tipo='numero',descricao='Total do pedido')],
    nos=[dict(id='inicio',tipo='inicio',nome='Início',gatilhos=['manual','api']),dict(id='somar',tipo='calculo',nome='Calcular o total',depois=['inicio'],contas=[dict(campo='total',conta='quantidade * preco')]),dict(id='valor',tipo='decisao',nome='Passa de 500?',depois=['somar'],se='total > 500'),dict(id='aprovar',tipo='aprovacao',nome='Aprovar a compra',depois=['valor:sim'],pergunta='Esta compra pode seguir?',mostra=['pedido','total'],prazo_horas=48,lembrete_horas=24),dict(id='fim',tipo='fim',nome='Fim',quando='qualquer',depois=['aprovar','valor:nao'])],
    casos=[dict(nome='Compra pequena',entradas=[dict(nome='pedido',valor='Uma cadeira'),dict(nome='quantidade',valor=1),dict(nome='preco',valor=80)],passa_por=['valor:nao','fim'],nao_passa=['aprovar']),dict(nome='Compra grande aprovada',entradas=[dict(nome='pedido',valor='Dez cadeiras'),dict(nome='quantidade',valor=10),dict(nome='preco',valor=80)],passa_por=['valor:sim','aprovar:aprovado','fim']),dict(nome='Compra grande recusada',entradas=[dict(nome='pedido',valor='Dez cadeiras'),dict(nome='quantidade',valor=10),dict(nome='preco',valor=80)],respostas=[dict(no='aprovar',rota='recusado')],nao_passa=['fim'],termina='Recusada')])
def modelo(x):
    x.check('Gerenciar modelo');q=fluxo.canonica(MODELO);q=dict(q,nome=formato.apelido(q['nome'],[f['nome'] for f in fluxos(x).values()]));s=guarda(x,q,None,'usar fluxo de exemplo');return dict(id=s['id'],situacao='Rascunho. Confira e publique')
def criar(x):
    """Fluxo em branco: início, uma aprovação e fim. O resto entra pelo desenho."""
    x.check('Gerenciar modelo');t=x.text('titulo',80,2);q=fluxo.canonica(dict(versao=1,nome=formato.apelido(t,[f['nome'] for f in fluxos(x).values()]),titulo=t,**({'objetivo':str(x.args['objetivo'])[:1000]} if x.args.get('objetivo') else {}),campos=[dict(nome='pedido',descricao='O que entra no fluxo',entrada=True)],nos=[dict(id='inicio',tipo='inicio',nome='Início',gatilhos=['manual']),dict(id='conferir',tipo='aprovacao',nome='Conferir o pedido',depois=['inicio'],mostra=['pedido']),dict(id='fim',tipo='fim',nome='Fim',depois=['conferir'])],casos=[dict(nome='Caminho comum',entradas=[dict(nome='pedido',valor='Exemplo')],passa_por=['conferir:aprovado','fim'])]))
    s=guarda(x,q,None,'criar fluxo');return dict(id=s['id'],situacao='Rascunho. Abra o desenho para incluir etapas')
# Uma pergunta por vez: a resposta diz se já dá para recomendar ou qual é a próxima.
PERGUNTAS=[('ordem','Dá para dizer antes quais são os passos e quem aprova?'),('auditar','Alguém vai precisar saber depois por que cada decisão foi tomada?'),('especialidades','O trabalho pede agentes de especialidades diferentes?'),('debate','O que você quer é ouvir opiniões e chegar a uma conclusão?')]
def escolher(x):
    R=x.args.get('respostas') or {};require(isinstance(R,dict) and set(R)<={k for k,_ in PERGUNTAS} and all(v in ('sim','não') for v in R.values()),422,'Responda sim ou não');q=lambda k:R.get(k)=='sim'
    if 'debate' in R and q('debate'):r=('Conversa','Os participantes debatem com pauta e limite de rodadas, e uma pessoa decide.','Conversas')
    elif q('auditar') or q('ordem') and q('auditar'):r=('Fluxo com equipe','O caminho fica fixo e registrado; onde há trabalho de criação, uma equipe entra como etapa.','Fluxos') if 'especialidades' in R else None
    elif 'especialidades' in R and 'debate' in R:r=('Equipe','É o jeito mais rápido de experimentar. Se virar rotina, leve a equipe pronta para dentro de um fluxo.','Equipes de agentes') if q('especialidades') else ('Fluxo','Os passos são conhecidos e não pedem especialistas.','Fluxos') if q('ordem') else ('Um agente só','Uma especialidade dá conta. Uma equipe custaria mais.','Pessoas e agentes')
    else:r=None
    if r:return dict(sugestao=r[0],por_que=r[1],tela=r[2])
    k,t=next((k,t) for k,t in PERGUNTAS if k not in R);return dict(pergunta=dict(id=k,texto=t),passo=len(R)+1)


# ---------- Corridas ----------
def _dadas(x):return {k[2:]:v for k,v in x.args.items() if k.startswith('e_') and v not in (None,'')}
def comeca(x):
    f=atual(x);run,_=corridas.inicia(x,f,_dadas(x));return dict(corrida=run['code'],id=run['id'],situacao='Começou')
def testa(x):
    """Corrida de teste da versão mais nova, com os exemplos no que ficar vazio. Nada sai da plataforma."""
    x.check('Gerenciar modelo');f=atual(x);padrao=dict(numero=1,sim_nao='sim',data=datetime.now().strftime('%Y-%m-%d'));D={c['nome']:c.get('exemplo') if c.get('exemplo') is not None else padrao.get(c.get('tipo'),'Exemplo') for c in f['spec'].get('campos',[]) if c.get('entrada')}|_dadas(x);run,_=corridas.inicia(x,f,D,dict(de='teste'),teste=True);return dict(corrida=run['code'],id=run['id'],situacao='Teste. Nada sai da plataforma')
def da_demanda(x):
    """Começa a partir de uma demanda. A primeira entrada de texto que sobrar recebe o pedido inteiro."""
    import protecao
    require('Ler' in access.effective(x.c,access.row(x.c,x.project,x.actor),'Interna','demandas'),403,'Você não lê demandas');f=atual(x);q=corridas.valida(f)['spec'];code=x.text('demanda',20).upper();H=backlog.history(x.c);require(code in H,404,'Demanda não encontrada');v=H[code][-1];D=por_demanda(q,v['content'],_dadas(x))
    require('demanda' in inicio(q).get('gatilhos',['manual']),409,'Este fluxo não começa por demanda. Marque “demanda” no início');run,novo=corridas.inicia(x,f,D,dict(de='demanda',demanda=code,versao=v['version'],externo=protecao.de_fora(H[code][0])),f"demanda|{f['id']}|{code}|{v['version']}");return dict(corrida=run['code'],id=run['id'],situacao='Começou' if novo else 'Esta versão da demanda já tinha começado este fluxo')
def por_demanda(q,d,D):
    D=dict(D);inteiro='\n'.join(f'{r}: {d[k]}' for k,r in (('problema','Problema'),('objetivo','Objetivo'),('perfis','Quem usa'),('fluxo','Fluxo'),('regras','Regras')) if d.get(k))
    for c in q.get('campos',[]):
        if not c.get('entrada') or c['nome'] in D:continue
        if d.get(c['nome']):D[c['nome']]=str(d[c['nome']])
        elif c.get('tipo','texto')=='texto' and inteiro:D[c['nome']],inteiro=inteiro,''
    return D
def inicio(q):return next(i for i in q['nos'] if i['tipo']=='inicio')
def repetir(x):r=corridas.repete(x,x.num('id',1,10**15),x.text('no',40),x.args.get('teste') is True);return dict(corrida=r['code'],id=r['id'],situacao='Cópia de teste' if x.args.get('teste') is True else 'Começou')
def historia(x):return corridas.historia(x,x.num('id',1,10**15))
def baixar_historia(x):h=corridas.historia(x,x.num('id',1,10**15));return dict(name=h['corrida']+'.md',content=base64.b64encode(corridas.relato(h).encode()).decode(),info=dict(corrida=h['corrida']))
def evento(x):
    """Um acontecimento com nome e chave. Solta quem espera por ele e começa os fluxos que nascem dele, uma vez por chave."""
    x.check('Executar');nome=x.text('nome',60);return recebe(x,nome,str(x.args.get('chave') or '')[:120],x.args.get('dados') if isinstance(x.args.get('dados'),dict) else {})
def recebe(x,nome,chave,dados):
    require(len(dados)<=20 and all(isinstance(k,str) and (v is None or type(v) in (str,int,float,bool)) and len(str(v))<=8000 for k,v in dados.items()),422,'Os dados do evento são até 20 valores simples');e=x.save('sinal',dict(nome=nome,chave=chave,dados=dados,em=corridas.agora().isoformat()),'receber evento',area=AREA);out=[];ruins=[]
    for f in fluxos(x).values():
        if f['estado']!='Em uso' or 'evento' not in (i:=inicio(f['ativo']['spec'])).get('gatilhos',[]) or i.get('evento')!=nome:continue
        campos={c['nome'] for c in f['ativo']['spec'].get('campos',[]) if c.get('entrada')};code,why=sozinho(x,f,{k:v for k,v in dados.items() if k in campos},dict(de='evento',evento=nome,externo=True),f"evento|{f['id']}|{nome}|{chave}" if chave else None);code and out.append(code);why and ruins.append(f"{f['ativo']['spec'].get('titulo') or f['nome']}: {why}")
    return dict(evento=e['id'],comecaram=out,**(dict(nao_comecaram=ruins) if ruins else {}))
def sozinho(x,f,dados,origem,chave):
    """Começa um fluxo sem ninguém na tela. O que não pode começar deixa o motivo no cartão e não atrapalha os outros. Devolve (corrida nova, motivo)."""
    code=why='';old=x.of(AREA).items('falha',AREA).get(f['id']) or {}
    try:
        with x.c.connection.transaction():run,novo=corridas.inicia(x,f,dados,origem,chave)
        code=run['code'] if novo else ''
    except HTTPException as e:why=str(e.detail)[:300]
    if why!=old.get('motivo',''):x.save('falha',dict(id=f['id'],motivo=why,de=origem['de'],em=corridas.agora().isoformat()),'anotar fluxo que não começou',area=AREA)
    return code,why
def agenda(x,hora):
    """Começa o que está marcado para agora, uma vez por dia. Corre com quem publicou."""
    local=hora.astimezone(access.people.tz());dia=('seg','ter','qua','qui','sex','sab','dom')[local.weekday()];out=[]
    for f in fluxos(x).values():
        if f['estado']!='Em uso' or f.get('publicou')!=x.actor or 'agenda' not in (i:=inicio(f['ativo']['spec'])).get('gatilhos',[]) or i.get('dias_semana') and dia not in i['dias_semana']:continue
        marca=local.replace(hour=int(i['hora'][:2]),minute=int(i['hora'][3:]),second=0,microsecond=0)
        # Religar depois da hora ainda começa, até três horas depois. Mais do que isso, espera o próximo dia.
        if not marca<=local<marca+timedelta(hours=3):continue
        code,_=sozinho(x,f,{},dict(de='agenda',marcado=marca.isoformat()),f"agenda|{f['id']}|{local.date()}");code and out.append(code)
    return out
def relogio(hora=None):
    """Volta do executor: começa o que está na agenda e leva cada corrida adiante."""
    import motor
    hora=hora or corridas.agora()
    for r in motor._mundo(lambda c:c.execute("SELECT DISTINCT info->>'project' project,info->>'publicou' quem FROM admin_log WHERE area=%s AND tipo='fluxo' AND info->>'publicou' IS NOT NULL AND info->'ativo'->'spec'->'nos' @> '[{\"tipo\":\"inicio\",\"gatilhos\":[\"agenda\"]}]'",(AREA,)).fetchall()) if hora.second<20 or hora.minute%5==0 else []:
        try:evo.within(r['project'],r['quem'],AREA,lambda x:agenda(x,hora))
        except HTTPException as e:print('Agenda de fluxo:',str(e.detail)[:200],flush=True)


# ---------- Tela ----------
SAY={'Espera':'Espera a vez','Pessoa':'Espera uma pessoa','Tempo':'Espera o tempo ou um evento','Pulada':'Fora do caminho'}
def entradas(q,livre=False):
    F=evo.field;return [F('e_'+c['nome'],c.get('descricao') or c['nome'].replace('_',' ').capitalize(),{'numero':'number','data':'date','sim_nao':'text'}.get(c.get('tipo'),'textarea'),['sim','não'] if c.get('tipo')=='sim_nao' else None,value='' if c.get('exemplo') is None else c['exemplo'],optional=livre or c.get('obrigatoria') is False or c.get('inicial') is not None) for c in q.get('campos',[]) if c.get('entrada')]
def cartao(x,run):
    F=evo.field;N=corridas.nos(run);S=corridas.etapas(x,run['id']);money,tokens,_=corridas.gasto(x,run);dono_=x.actor in (run['requested_by'],run['fixo'].get('responsavel')) or x.job=='Operações';b=dict(id=run['id'],versao=run['versao']);A=[];rows=[]
    if dono_ and x.can('Executar'):
        if run['estado']=='Executando':A.append(evo.action('controla','Pausar',acao='pausar',**b))
        if run['estado']=='Pausada':A.append(evo.action('controla','Retomar',acao='retomar',**b))
        if run['estado'] in corridas.VIVAS:A.append(evo.action('controla','Cancelar',confirm='O fluxo para. O que tem compensação é desfeito.',acao='cancelar',**b))
    A+=[evo.action('baixar_historia','Baixar a história',id=run['id'])]
    for s in S:
        i=s['info'];why=i.get('porque') or i.get('falha') or ''
        if s['estado']=='Tempo':why='até '+evo.hora(i['ate']) if i.get('ate') else 'espera o evento '+N[s['no']].get('evento','')
        if s['estado']=='Pessoa':why='até '+evo.hora(s['pedido']['prazo'])
        rows.append([N[s['no']]['nome'],fluxo.TIPOS[N[s['no']]['tipo']],SAY.get(s['estado'],s['estado'])+(' · '+s['rota'] if s['rota'] else ''),why[:200] or '—',s['volta']+1 if s['estado'] not in ('Espera','Pulada') else '—'])
    por={s['no']:s for s in S};V=[dict(id=k,name=i['nome']) for k,i in N.items() if i['tipo'] not in ('inicio','compensacao') and all(por[a]['estado'] in ('Concluída','Pulada') for a in fluxo.antes(run['fixo']['spec'])[k])] if len(S)==len(N) and dono_ and x.can('Executar') else [];forms=[]
    if V and run['estado'] not in corridas.VIVAS:forms.append(evo.form('repetir','Repetir a partir de uma etapa',F('no','Etapa','text',V,help='O que veio antes é aproveitado. O que já foi feito fora da plataforma, com os mesmos dados, não se repete.'),extra=dict(id=run['id'])))
    if V:forms.append(evo.form('repetir','Abrir cópia de teste',F('no','A partir de','text',V,help='Nada sai da plataforma.'),extra=dict(id=run['id'],teste=True)))
    de=run['origem'];return evo.card(f"{run['code']} · {run['fixo']['titulo']}",run['motivo'],{'teste':'Teste: nada sai da plataforma','demanda':f"Veio da demanda {de.get('demanda')}",'agenda':'Começou pela agenda','evento':f"Começou pelo evento {de.get('evento')}",'api':f"Veio da API, pelo cliente {de.get('cliente')}",'fluxo':f"Chamado por {de.get('corrida')}"}.get(de.get('de'),''),f"Repete {de['repete']}" if de.get('repete') else '',f"Versão {run['fixo']['versao']}, por {access.people.label(x.project,run['requested_by'])}",f"Custo até agora: {evo.importlib.import_module('fin112').shown(money)}. {tokens} tokens",
        badge=run['estado'],key=run['code'],actions=A,forms=forms,table=evo.table(['Etapa','Tipo','Situação','Por quê','Vez'],rows,'Etapas de '+run['code']),widget=dict(name='HistoriaFluxo',id=run['id']))
def view(x):
    import equipes
    F=evo.field;M=x.can('Gerenciar modelo');cards=[];S=equipes.setores(x);H=equipes.pessoas(x)
    for f in evo.novos(fluxos(x).values()):
        q=f['spec'];uso=f.get('ativo');b=dict(id=f['id'],base=f['version']);vale=f['estado']!='Encerrado';A=[evo.action('exportar','Baixar arquivo',id=f['id'])];forms=[];novo=(uso or {}).get('version')!=f['version'];C=q.get('casos',[])
        if M and vale:
            if novo:A.insert(0,evo.action('publicar','Publicar',confirm='Os casos guardados rodam agora. Se passarem, esta versão vale para as próximas corridas.',**b))
            if f['estado']=='Em uso':A.append(evo.action('situacao','Pausar fluxo',confirm='Nenhuma corrida nova começa. As que estão em curso continuam.',acao='pausar',**b))
            if f['estado']=='Pausado':A.append(evo.action('situacao','Voltar a usar',acao='voltar',**b))
            A.append(evo.action('situacao','Encerrar',confirm='O fluxo sai de uso de vez. O histórico fica guardado.',acao='encerrar',**b))
        if x.can('Executar') and f['estado']=='Em uso':
            g=inicio(uso['spec']).get('gatilhos',['manual'])
            if 'manual' in g:forms.append(evo.form('comecar','Começar',*entradas(uso['spec']),extra=b))
            if 'demanda' in g:forms.append(evo.form('da_demanda','Começar de uma demanda',F('demanda','Código da demanda',help='Como D12.'),extra=b))
        if M and vale:
            forms+=[evo.form('testar','Testar',*entradas(q,True),extra=b),evo.form('dono','Setor e responsável',F('setor','Setor','text',S,value=f.get('setor',''),optional=True),F('responsavel','Pessoa responsável','text',H,value=f.get('responsavel',''),optional=True),extra=b)]
            if f['version']>1:forms.append(evo.form('comparar','Comparar versões',F('de','De','number',value=f['version']-1),F('ate','Até','number',value=f['version']),extra=dict(id=f['id'])))
        cards.append(evo.card(q.get('titulo') or f['nome'],q.get('objetivo',''),f"Versão {f['version']}"+(f" em rascunho. Em uso: versão {uso['version']}" if uso and novo else '')+f", por {access.people.label(x.project,f['autor'])}",f"{len(q['nos'])} etapas · {len(C)} caso(s) de teste",'Aberto a partir de um processo de aprovações' if f.get('processo') else '',f"Não começou sozinho em {evo.hora(ruim['em'])}: {ruim['motivo']}" if (ruim:=x.items('falha',AREA).get(f['id'])) and ruim['motivo'] else '',badge=f['estado'],key=f['id'],actions=A,forms=forms,widget=dict(name='DesenhoFluxo',id=f['id'],base=f['version'],pode=M and vale)))
    E=[dict(id=e['id'],name=e['spec'].get('titulo') or e['nome']) for e in x.items('equipe','Equipes de agentes').values() if e['estado']=='Ativa'];P=[dict(id=k,name=p['name']) for k,p in designer.rows(x.c,x.project).items() if 'done' not in p and p['status']!='Arquivado']
    novas=[evo.section('Novo fluxo','O resultado é sempre um rascunho. Nada corre antes de publicar.',open=not cards,forms=[evo.form('modelo','Usar o exemplo pronto'),evo.form('criar','Criar em branco',F('titulo','Nome do fluxo'),F('objetivo','Objetivo','textarea',optional=True)),*([evo.form('da_equipe','Levar uma equipe para um fluxo',F('equipe','Equipe','text',E,help='A equipe entra pronta, como uma etapa, e uma pessoa confere no fim.'))] if E else []),*([evo.form('do_processo','Abrir um processo de aprovações como fluxo',F('processo','Processo','text',P,help='Cada etapa vira uma aprovação, com as mesmas pessoas e prazos.'))] if P else [])]),
        evo.section('Trazer de um arquivo','Cole o arquivo YAML. Você vê o que falta antes de gravar.',open=False,widget=dict(name='DesenhoFluxo',id='',base=0,pode=True,arquivo=True))] if M else []
    runs=[cartao(x,r) for r in x.c.execute('SELECT * FROM flow_runs WHERE mae IS NULL ORDER BY id DESC LIMIT 15').fetchall()]
    return dict(title=AREA,intro='Um fluxo é um caminho com ordem certa: agentes, equipes, contas, decisões e aprovações, com registro de cada passo.',sections=[evo.section('Equipe, fluxo ou conversa?','Uma pergunta por vez, até a recomendação.',open=not cards,widget=dict(name='EscolheCaminho')),evo.section(f'Fluxos · {len(cards)}',cards=cards),*novas,*([evo.section(f'Corridas · {len(runs)}','Cada vez que um fluxo trabalha.',cards=runs)] if runs else [])])


OPS=dict(conferir=conferir,salvar=salvar,desenhar=desenhar,exportar=exportar,comparar=comparar,publicar=publicar,situacao=situacao,dono=dono,do_processo=do_processo,da_equipe=da_equipe,modelo=modelo,criar=criar,escolher=escolher,comecar=comeca,testar=testa,da_demanda=da_demanda,repetir=repetir,controla=corridas.controla,historia=historia,baixar_historia=baixar_historia,evento=evento)
READS=('conferir','desenhar','exportar','comparar','escolher','historia','baixar_historia')
