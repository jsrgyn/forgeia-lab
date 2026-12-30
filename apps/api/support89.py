"""Etapa 89 · atendimento N1–N3: filas com turno e substituto, transferência com motivo, histórico único e correção só por pessoa autorizada.
A 101 liga este módulo ao GLPI; a 102 acrescenta prazos e CMDB; a 114 o portal do solicitante."""
import re,time
from datetime import datetime
import evo,people as folk,personas88
from catalog import require
import ambiente

AREA='Central de atendimento'
LEVELS=['N1','N2','N3'];STATES=['Aberto','Em atendimento','Pendente','Resolvido','Fechado']
CATEGORY={'ERP':'nota|fatur|estoque|pedido|cadastro','Banco de Dados':'banco|consulta|travad|sql','Infraestrutura':'servidor|rede|disco|certificado|fora do ar','Integrações':'integra|webhook|arquivo não chegou|api','Aplicações':'tela|erro|lento|portal'}
PERSONA={'N1':'suporte-n1','N2':'suporte-n2','N3':'suporte-n3'}
SPECIAL={'ERP':'suporte-erp','Banco de Dados':'suporte-banco','Infraestrutura':'suporte-infra','Integrações':'suporte-integracoes','Aplicações':'suporte-aplicacoes'}
SCALE=['Baixa','Média','Alta']


def clock(x):
    """Relógio controlado só em simulação; sem valor usa a hora real."""
    v=x.args.get('clock')
    if v:
        ambiente.only_trial('Relógio controlado só existe na simulação')
        try:return datetime.fromisoformat(v).astimezone(folk.tz())
        except (ValueError,TypeError):require(False,422,'Data inválida')
    return datetime.now(folk.tz())
def priority(impact,urgency):return ['Baixa','Baixa','Média','Alta','Crítica'][SCALE.index(impact)+SCALE.index(urgency)]
def classify(text):
    scores={k:len(re.findall(v,text,re.I)) for k,v in CATEGORY.items()};best=max(scores,key=scores.get)
    return best if scores[best] else 'Aplicações'
def staff(x):return [p for p,j in evo.access.jobs(x.project).items() if j!='Agente']
def attends(x):require(x.job in ('Operações','Engenharia'),403,'Atendimento é da equipe de suporte: Operações ou Engenharia')


def setup(x):
    x.check('Editar');require(x.job in ('Operações','Produto'),403);ops,eng=evo.access.holder(x.project,'Operações'),evo.access.holder(x.project,'Engenharia');made=0
    for level,(member,backup) in dict(N1=(ops,eng),N2=(ops,eng),N3=(eng,ops)).items():
        if level not in x.items('fila'):x.save('fila',dict(id=level,member=member,backup=backup,start=8,end=18,days=[0,1,2,3,4],absent=''),'criar fila');made+=1
    return dict(filas=made)
def queue(x):
    x.role('Operações','Produto');f=x.get('fila',x.pick('id',LEVELS));people=staff(x);start,end=x.num('start',0,23),x.num('end',1,24);require(start<end,422,'Início antes do fim')
    x.save('fila',dict(f,member=x.pick('member',people),backup=x.pick('backup',people),start=start,end=end,absent=x.args.get('absent') if x.args.get('absent') in people else ''),'configurar fila')
def on_duty(f,at):
    """Pessoa do turno; fora do horário fica o substituto avisado; ausência troca antes disso."""
    person=f['backup'] if f['absent']==f['member'] else f['member'];inside=at.weekday() in f['days'] and f['start']<=at.hour<f['end']
    return dict(person=person,inside=inside,reason=('substituto por ausência' if person==f['backup'] else 'titular do turno') if inside else 'fora do turno: fila aguarda o próximo expediente')


def event(x,t,kind,text,visibility='Interna',**extra):
    return dict(t,timeline=t['timeline']+[dict(kind=kind,text=text,by=x.actor,at=evo.now(),level=t['level'],visibility=visibility,**extra)])
def create(x,title,text,impact,urgency,source='Portal interno',**extra):
    require(x.items('fila',AREA),409,'Crie as filas antes de abrir chamados');at=clock(x);cat=classify(title+' '+text);n=1+len(x.items('chamado',AREA));duty=on_duty(x.get('fila','N1',AREA),at)
    t=dict(number=f'CH-{n:05}',title=title,text=text,impact=impact,urgency=urgency,priority=priority(impact,urgency),category=cat,level='N1',owner=duty['person'],status='Aberto',opened=at.isoformat(),requester=x.actor,source=source,timeline=[],proposals=[],**extra)
    t=event(x,t,'Abertura',f'{cat}, prioridade {t["priority"]}. {duty["reason"]}');return x.save('chamado',t,'abrir chamado',AREA)
def opened(x):
    x.check('Ler');t=create(x,x.text('title',120,5),x.text('text',2000,10),x.pick('impact',SCALE),x.pick('urgency',SCALE))
    p=personas88.personas(x).get('suporte-n1');return dict(numero=t['number'],categoria=t['category'],prioridade=t['priority'],responsavel=t['owner'],orientacao=personas88.answer(p,t['text'])['achados'] if p else [])


def ticket(x,area=None):return x.get('chamado',x.text('id',20),AREA)
def note(x):
    attends(x);t=ticket(x);require(t['status']!='Fechado',409,'Chamado fechado');v=x.pick('visibility',['Interna','Pública'])
    x.save('chamado',dict(event(x,t,'Nota',x.text('text',1500,3),v),status='Em atendimento' if t['status']=='Aberto' else t['status']),'nota',AREA)
def transfer(x):
    attends(x);t=ticket(x);to=x.pick('level',LEVELS);require(t['status'] not in ('Fechado','Resolvido'),409,'Chamado encerrado');require(to!=t['level'],409,'Escolha outro nível')
    require(abs(LEVELS.index(to)-LEVELS.index(t['level']))==1,409,'Transfira um nível por vez, para não pular o diagnóstico');reason=x.text('reason',600,10)
    if LEVELS.index(to)>LEVELS.index(t['level']):require(any(e['kind']=='Diagnóstico' and e['level']==t['level'] for e in t['timeline']),409,f'Registre o diagnóstico do {t["level"]} antes de escalar')
    duty=on_duty(x.get('fila',to,AREA),clock(x));t=event(x,t,'Transferência',f'{t["level"]} → {to}: {reason}');t=dict(t,level=to,owner=duty['person'],status='Em atendimento');x.save('chamado',t,'transferir',AREA)
    return dict(nivel=to,responsavel=duty['person'],turno=duty['reason'],historico=len(t['timeline']))
def diagnose(x):
    attends(x);t=ticket(x);items=personas88.personas(x);require('suporte-n1' in items,409,'Instale o pacote Atendimento na Biblioteca de personas');names=[PERSONA[t['level']]]+([SPECIAL[t['category']]] if t['level']!='N1' else [])
    found=[f for n in names for f in personas88.answer(items[n],t['title']+' '+t['text']+' '+str(x.args.get('note','')))['achados']]
    t=event(x,t,'Diagnóstico',(str(x.args.get('note','')).strip()[:600]+' Orientação: '+('; '.join(found) or 'sem regra aplicável, avaliar com a pessoa responsável')).strip(),personas=names);x.save('chamado',t,'diagnosticar',AREA);return dict(personas=[items[n]['name'] for n in names],orientacao=found)
def agent(x):
    """Ação de agente: leitura passa pela política; correção nunca é executada, só registrada como tentativa recusada."""
    x.check('Executar');t=ticket(x);tool=x.text('tool',80);who=x.text('agent',60);r=personas88.decide(x,who,tool)
    x.save('chamado',event(x,t,'Ação de agente',f"{tool}: {'permitida' if r['permitido'] else 'recusada, '+'; '.join(r['motivos'])}",agent=who),'ação de agente',AREA)
    return dict(permitido=r['permitido'],motivos=r['motivos'],efeito='somente leitura' if r['permitido'] else 'nenhum')
def propose(x):
    attends(x);t=ticket(x);require(t['level']=='N3',409,'Correção é proposta pelo N3');p=dict(id=evo.new(),text=x.text('text',1500,10),risk=x.pick('risk',SCALE),rollback=x.text('rollback',600,5),by=x.actor,state='Aguardando autorização')
    x.save('chamado',event(x,dict(t,proposals=t['proposals']+[p]),'Proposta',p['text']),'propor correção',AREA);return dict(id=p['id'],estado=p['state'])
def authorize(x):
    t=ticket(x);x.role('Operações','Produto');p=next((p for p in t['proposals'] if p['id']==x.args.get('proposal')),None);require(p and p['state']=='Aguardando autorização',409);require(p['by']!=x.actor,403,'Quem propõe não autoriza')
    t=dict(t,proposals=[dict(q,state='Autorizada',approved=x.actor) if q['id']==p['id'] else q for q in t['proposals']]);x.save('chamado',event(x,t,'Autorização','Correção autorizada para execução manual na janela. O ForgeIA não executa.'),'autorizar correção',AREA);return dict(estado='Autorizada',execucao='manual, fora do ForgeIA')
def resolve(x):
    attends(x);t=ticket(x);require(t['status'] not in ('Resolvido','Fechado'),409);x.save('chamado',dict(event(x,t,'Solução',x.text('text',1500,10),'Pública'),status='Resolvido',resolved=clock(x).isoformat()),'resolver',AREA)
def reopen(x):
    t=ticket(x);require(x.actor==t['requester'] or x.job in ('Operações','Engenharia'),403);require(t['status'] in ('Resolvido','Fechado'),409,'Só chamado resolvido pode ser reaberto')
    x.save('chamado',dict(event(x,t,'Reabertura',x.text('reason',600,5),'Pública'),status='Em atendimento',reopened=t.get('reopened',0)+1),'reabrir',AREA)
def close(x):
    t=ticket(x);require(x.actor==t['requester'] or x.job=='Operações',403,'O solicitante confirma o encerramento');require(t['status']=='Resolvido',409,'Resolva antes de fechar');x.save('chamado',dict(event(x,t,'Encerramento','Confirmado','Pública'),status='Fechado'),'fechar',AREA)

def levar(x):
    """O chamado vira trabalho de um setor. O atendimento e o prazo continuam no chamado."""
    import percurso
    attends(x);t=ticket(x);require(t['status']!='Fechado',409,'Chamado fechado');return percurso.leva(x,'chamado',t['id'],t['number']+' · '+t['title'],t['title']+'\n'+t['text'])


def view(x):
    F=evo.field;people=staff(x);team=x.job in ('Operações','Engenharia');queues=x.items('fila');cards=[];agents=[dict(id=k,name=r['label']) for k,r in personas88.roster.roster(x.c,x.org,x.project).items() if r['status']=='Ativo'];tools=sorted({t for p in personas88.personas(x).values() for t in p['tools']}|{'aplicar:correção'})
    # Solicitante vê só os próprios chamados e as notas públicas; Produto acompanha todos.
    mine=[t for t in x.items('chamado').values() if team or x.job=='Produto' or t['requester']==x.actor]
    for t in sorted(mine,key=lambda t:t['created'],reverse=True)[:500]:
        see=[e for e in t['timeline'] if team or x.job=='Produto' or e['visibility']=='Pública' or e['kind']=='Abertura'];e=dict(id=t['id']);live=t['status'] not in ('Resolvido','Fechado');forms=[];acts=[]
        if team and live:
            nexts=[l for l in LEVELS if abs(LEVELS.index(l)-LEVELS.index(t['level']))==1]
            forms+=[evo.form('diagnose','Registrar diagnóstico',F('note','O que foi conferido','textarea'),extra=e),evo.form('transfer','Transferir',F('level','Nível','text',nexts),F('reason','Motivo','textarea'),extra=e),evo.form('note','Adicionar nota',F('visibility','Visibilidade','text',['Interna','Pública']),F('text','Texto','textarea'),extra=e),evo.form('resolve','Resolver',F('text','Solução para o solicitante','textarea'),extra=e)]
            if t['level']=='N3':forms.append(evo.form('propose','Propor correção',F('text','Correção','textarea'),F('risk','Risco','text',SCALE),F('rollback','Como voltar','textarea'),extra=e))
            forms.append(evo.form('agent','Ação de agente',F('agent','Agente','text',agents),F('tool','Ferramenta','text',tools),extra=e))
        if team and live and x.can('Editar'):acts.append(evo.action('levar','Levar a um setor',**e))
        if t['status']=='Resolvido' and (t['requester']==x.actor or x.job=='Operações'):acts.append(evo.action('close','Confirmar encerramento',**e))
        if t['status'] in ('Resolvido','Fechado') and (t['requester']==x.actor or team):forms.append(evo.form('reopen','Reabrir',F('reason','Motivo'),extra=e))
        acts+=[evo.action('authorize','Autorizar correção',confirm=True,id=t['id'],proposal=p['id']) for p in t['proposals'] if p['state']=='Aguardando autorização' and x.job in ('Operações','Produto')]
        cards.append(evo.card(t['number']+' · '+t['title'],f"{t['category']} · prioridade {t['priority']} · com {t['owner']}",'Solicitante: '+t['requester'],badge=t['level']+' · '+t['status'],key=t['id'],actions=acts,forms=forms,table=evo.table(['Quando','Nível','Registro','Texto','Pessoa'],[[evo.hora(h['at']),h['level'],h['kind']+(' · interna' if h['visibility']=='Interna' and team else ''),h['text'],h['by']] for h in see[-60:]])))
    return dict(title=AREA,intro='N1 atende e classifica, N2 diagnostica, N3 propõe correção. Nenhum agente aplica mudança.',sections=[
        evo.section('Novo chamado',forms=[evo.form('open','Abrir chamado',F('title','Assunto'),F('text','O que aconteceu','textarea'),F('impact','Impacto','text',SCALE),F('urgency','Urgência','text',SCALE))] if queues else [evo.form('setup','Criar filas N1 a N3')]),
        evo.section(f'Chamados · {len(mine)}',cards=cards),
        evo.section('Filas e turnos',open=False,table=evo.table(['Nível','Titular','Substituto','Expediente','Ausente'],[[f['id'],f['member'],f['backup'],f"{f['start']}h às {f['end']}h, dias úteis",f['absent'] or 'ninguém'] for f in queues.values()]),forms=[evo.form('queue','Configurar fila',F('id','Nível','text',LEVELS),F('member','Titular','text',people),F('backup','Substituto','text',people),F('start','Início','number',value=8),F('end','Fim','number',value=18),F('absent','Ausente hoje','text',people,optional=True))] if x.job in ('Operações','Produto') else [])])


OPS={'setup':setup,'queue':queue,'open':opened,'note':note,'transfer':transfer,'diagnose':diagnose,'agent':agent,'propose':propose,'authorize':authorize,'resolve':resolve,'reopen':reopen,'close':close,'levar':levar}
