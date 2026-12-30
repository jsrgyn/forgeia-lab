"""Etapa 114 · portal de quem pede. Usa os chamados da 89, o prazo da 102, os artigos da 101 e o vínculo com GLPI.
O solicitante vê só o que é seu e público. Nota interna aparece para a equipe, nunca aqui para quem pediu."""
import base64,binascii,re
import evo,support89 as sup,sla102,glpi101,mem107
from catalog import digest,require

AREA='Portal do solicitante';KIND=['Serviço','Problema','Demanda'];TYPES={'txt':b'','csv':b'','log':b'','md':b'','png':b'\x89PNG\r\n\x1a\n','pdf':b'%PDF-'};SIZE=400000;COUNT=8;DAYS=180


def team(x):return x.job in ('Operações','Engenharia')
def mine(x):
    """Chamado alheio responde como inexistente, para não confirmar que existe."""
    t=x.items('chamado',sup.AREA).get(x.text('id',20));require(t and (t['requester']==x.actor or team(x)),404,'Solicitação indisponível');return t
def public(t):return [e for e in t['timeline'] if e['visibility']=='Pública']
def ask(x):
    """Abre uma solicitação. Repetir o envio com a mesma chave devolve a mesma, sem abrir outra."""
    x.check('Ler');k=str(x.args.get('key') or '')[:60];h=digest([x.actor,k]) if k else '';old=h and next((t for t in x.items('chamado',sup.AREA).values() if t.get('portal_key')==h and t['requester']==x.actor),None)
    if old:return dict(id=old['id'],numero=old['number'],repetida=True)
    kind=x.pick('kind',KIND);title=x.text('title',120,5);text=x.text('text',2000,10);need=str(x.args.get('need') or '')[:600].strip();require(kind!='Demanda' or len(need)>=5,422,'Descreva o resultado esperado da demanda');evo.safe([title,text,need]);S=[i['name'] for i in x.items('ic',sla102.AREA).values() if i['type']=='serviço'];s=x.pick('service',[*S,'Não sei'],'Não sei');impact,urgency=x.pick('impact',sup.SCALE,'Média'),x.pick('urgency',sup.SCALE,'Média');t=sup.create(x,title,text,impact,urgency,'Portal do solicitante',request=kind,service=s,need=need,portal_key=h)
    sla102.start(x.of(sla102.AREA),t)
    import percurso
    percurso.porta(x,'portal',t['number']+' · '+title,'\n'.join(filter(None,[title,text,need and 'Resultado esperado: '+need])),t['id']);return dict(id=t['id'],numero=t['number'],prioridade=t['priority'],repetida=False)
def attach(x):
    t=mine(x);require(t['status']!='Fechado',409,'Solicitação encerrada');f=x.args.get('file');require(isinstance(f,str) and f,422,'Escolha um arquivo');n=str(x.args.get('file_name') or '');require(re.fullmatch(r'[\w. ()-]{1,80}\.(txt|csv|log|md|png|pdf)',n) and '..' not in n,422,'Aceita txt, csv, log, md, png e pdf');end=n.rsplit('.',1)[1]
    try:b=base64.b64decode(f,validate=True)
    except (binascii.Error,ValueError):require(False,422,'Arquivo inválido')
    require(0<len(b)<=SIZE,413,'Arquivo de até 400 KB');require(b.startswith(TYPES[end]),422,'O conteúdo não corresponde ao tipo')
    if not TYPES[end]:
        try:evo.safe(b.decode())
        except UnicodeDecodeError:require(False,422,'Texto precisa ser UTF-8')
    A=[a for a in x.items('anexo').values() if a['ticket']==t['id'] and a['state']=='Disponível'];require(len(A)<COUNT,409,f'Limite de {COUNT} anexos');h=digest(f);same=next((a for a in A if a['hash']==h and a['owner']==x.actor),None)
    if same:return dict(id=same['id'],repetido=True)
    hidden=team(x) and t['requester']!=x.actor and x.args.get('internal') is not False;i=evo.new();mem107.put(x,i,'anexo',dict(name=n,content=f),'portal:'+t['id'],DAYS*1440);x.save('anexo',dict(id=i,ticket=t['id'],name=n,size=len(b),hash=h,owner=x.actor,internal=hidden,state='Disponível'),'anexar evidência');return dict(id=i,repetido=False,interno=hidden)
def attachment(x,i):
    a=x.items('anexo').get(i);t=a and x.items('chamado',sup.AREA).get(a['ticket']);require(t and a['state']=='Disponível' and (team(x) or t['requester']==x.actor and not a['internal']),404,'Anexo indisponível');return a
def download(x):a=attachment(x,x.text('file',20));b=mem107.body(x,a['id']);require(b,410,'O prazo do anexo venceu');return dict(name=b['name'],content=b['content'],info=dict(tamanho=a['size']))
def remove(x):a=attachment(x,x.text('file',20));require(a['owner']==x.actor,403,'Só quem anexou apaga');mem107.erase(x,a['id']);x.save('anexo',dict(a,state='Apagado',name='anexo apagado'),'apagar anexo')
def question(x):
    """A equipe pergunta. O prazo de SLA só para por pausa justificada na 102, não por esta pergunta."""
    sup.attends(x);t=mine(x);require(t['status'] not in ('Resolvido','Fechado'),409,'Solicitação encerrada');x.save('chamado',dict(sup.event(x,t,'Pergunta',x.text('text',1000,5),'Pública'),status='Em atendimento',waiting=True),'perguntar ao solicitante',sup.AREA)
def answer(x):t=mine(x);require(t['requester']==x.actor,403,'Só o solicitante responde');require(t['status'] not in ('Resolvido','Fechado'),409,'Reabra a solicitação para continuar');x.save('chamado',dict(sup.event(x,t,'Resposta',evo.mask(x.text('text',1500,2)),'Pública'),waiting=False),'responder dúvida',sup.AREA)
def read(x):t=mine(x);require(t['requester']==x.actor,403);x.save('leitura',dict(id=t['id'],seen=len(public(t))),'marcar como lido')
def confirm(x):
    """Confirma o atendimento e convida para a pesquisa uma única vez por solicitação, mesmo depois de reabrir."""
    t=mine(x);require(t['requester']==x.actor,403,'Só o solicitante confirma');sup.close(x.of(sup.AREA,dict(id=t['id'])));sent=sla102.notice(x.of(sla102.AREA),'pesquisa:'+t['id'],x.actor,f"Avalie o atendimento {t['number']}",t['id']);return dict(situacao='Encerrada',pesquisa='convite registrado' if sent else 'já enviada antes')
def reopen(x):
    t=mine(x);require(t['requester']==x.actor,403,'Só o solicitante reabre aqui');sup.reopen(x.of(sup.AREA,dict(id=t['id'],reason=x.text('reason',600,5))))
def rate(x):mine(x);sla102.survey(x.of(sla102.AREA,x.args));return dict(situacao='Obrigado. Avaliação registrada')
def search(x):
    """Só artigos aprovados. Rascunho e causa interna não aparecem."""
    x.check('Ler');q=x.text('query',200,3);R=sorted(((glpi101.alike(q,a['title']+' '+a['text']),a) for a in x.items('artigo',glpi101.AREA).values() if a['state']=='Aprovado'),key=lambda r:-r[0]);return dict(artigos=[dict(titulo=a['title'],texto='\n\n'.join(p for p in a['text'].split('\n\n') if not p.startswith('Causa:'))) for n,a in R[:5] if n>=.15] or 'Nenhum artigo aprovado sobre isso')
def news(x):
    """Avisos derivam dos registros públicos feitos por outra pessoa depois da última leitura. Nada é copiado."""
    out=[]
    for t in x.items('chamado',sup.AREA).values():
        if t['requester']==x.actor:n=x.items('leitura').get(t['id'],{}).get('seen',0);out+=[(t,e) for e in public(t)[n:] if e['by']!=x.actor]
    return out


def view(x):
    F=evo.field;T=[t for t in x.items('chamado',sup.AREA).values() if t['requester']==x.actor];S=sorted({i['name'] for i in x.items('ic',sla102.AREA).values() if i['type']=='serviço'});now=sup.clock(x);link={v['ticket']:v for v in x.items('vinculo',glpi101.AREA).values()};done={s['ticket'] for s in x.items('satisfacao',sla102.AREA).values()};P=x.items('prazo',sla102.AREA);A=x.items('anexo');N=news(x)
    def files(t,staff):return [a for a in A.values() if a['ticket']==t['id'] and a['state']=='Disponível' and (staff or not a['internal'])]
    def due(t):
        d=P.get(t['id'])
        if not d:return 'Prazo: ainda sem acordo de atendimento'
        m=next(m for m in sla102.measure(x.of(sla102.AREA),d,now) if m['goal']=='Solução');return f"Prazo: {m['due'].strftime('%d/%m/%Y %H:%M') if hasattr(m['due'],'strftime') else str(m['due'] or 'pausado')[:16]} · {m['state']}"
    cards=[]
    for t in sorted(T,key=lambda t:t['created'],reverse=True)[:500]:
        e=dict(id=t['id']);live=t['status'] not in ('Resolvido','Fechado');new=sum(k is t for k,_ in N);acts=[evo.action('read','Marcar como lido',**e)] if new else [];fm=[]
        if t.get('waiting') and live:fm.append(evo.form('answer','Responder dúvida',F('text','Resposta','textarea'),extra=e))
        elif live:fm.append(evo.form('answer','Enviar mensagem',F('text','Mensagem','textarea'),extra=e))
        if t['status']!='Fechado':fm.append(evo.form('attach','Anexar evidência',F('file','Arquivo','file'),extra=e))
        if t['status']=='Resolvido':acts.append(evo.action('confirm','Confirmar atendimento',**e))
        if not live:fm.append(evo.form('reopen','Reabrir',F('reason','O que ainda falta','textarea'),extra=e))
        if t['status']=='Fechado' and t['id'] not in done:fm.append(evo.form('rate','Avaliar',F('score','Nota de 1 a 5','number',value=5),F('comment','Comentário',optional=True),F('consent','Autorizo o uso desta resposta para melhorar o atendimento','checkbox'),extra=e))
        acts+=[evo.action('download','Baixar '+a['name'],file=a['id'],**e) for a in files(t,False)];l=link.get(t['id']);cards.append(evo.card(t['number']+' · '+t['title'],(t.get('request') or 'Chamado')+(f" · {t['service']}" if t.get('service') else ''),due(t),t.get('waiting') and live and 'A equipe aguarda sua resposta',new and f'{new} novidade(s)',l and 'Acompanhado também no GLPI',badge=t['status'],key=t['id'],actions=acts,forms=fm,table=evo.table(['Quando','Registro','Texto','Por'],[[evo.hora(h['at']),h['kind'],h['text'],'você' if h['by']==x.actor else 'equipe'] for h in public(t)[-30:]]) if public(t) else None))
    ready=bool(x.items('fila',sup.AREA));sec=[evo.section('Novidades',cards=[evo.card(t['number']+' · '+t['title'],e['text'][:200],badge=e['kind']) for t,e in reversed(N[-500:])])] if N else []
    sec+=[evo.section('Pedir',forms=[evo.form('search','Procurar solução pronta',F('query','O que você precisa')),evo.form('ask','Nova solicitação',F('kind','Tipo','text',KIND,'Serviço'),F('service','Serviço','text',[*S,'Não sei'],'Não sei'),F('title','Assunto'),F('text','Detalhes','textarea'),F('need','Resultado esperado, para demanda','textarea',optional=True),F('impact','Impacto','text',sup.SCALE,'Média'),F('urgency','Urgência','text',sup.SCALE,'Média'),extra=dict(key=evo.new()))] if ready else [],text='' if ready else 'A equipe ainda não criou as filas de atendimento.'),evo.section(f'Minhas solicitações · {len(T)}',cards=cards)]
    if team(x):
        Q=[t for t in x.items('chamado',sup.AREA).values() if t['requester']!=x.actor and t['source']=='Portal do solicitante' and t['status'] not in ('Fechado',)]
        sec.append(evo.section('Para a equipe','Anexo da equipe fica interno. Resolver e transferir continuam na Central de atendimento.',open=False,cards=[evo.card(t['number']+' · '+t['title'],t['text'],t.get('need') and 'Resultado esperado: '+t['need'],t.get('waiting') and 'Aguardando o solicitante',badge=t['status'],key=t['id'],actions=[evo.action('download','Baixar '+a['name'],file=a['id'],id=t['id']) for a in files(t,True)],forms=[evo.form('question','Perguntar',F('text','Pergunta ao solicitante','textarea'),extra=dict(id=t['id'])),evo.form('attach','Anexar para a equipe',F('file','Arquivo','file'),extra=dict(id=t['id']))]) for t in sorted(Q,key=lambda t:t['created'],reverse=True)[:500]]))
    return dict(title=AREA,intro='Peça, acompanhe e avalie. Você vê só as suas solicitações.',sections=sec)


OPS={k:globals()[k] for k in ('ask','attach','download','remove','question','answer','read','confirm','reopen','rate','search')}
READS=('download','search')
