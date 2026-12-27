"""Etapa 90 · eventos de segurança e operação: propõe, revisa e autoriza papéis distintos; capacidades sensíveis separadas entre agente e pessoa."""
import evo,personas88
from catalog import digest,require

AREA='Segurança e operação'
# evento → persona que propõe, persona que revisa, papel humano que autoriza, pontos obrigatórios do plano
PLAYBOOKS={'Certificado vencendo ou vencido':('redes-especialista','seg-informacao','Engenharia',['novo certificado gerado fora do ForgeIA','cadeia e nome conferidos','retorno ao anterior enquanto válido']),
    'Serviço degradado':('sre','observabilidade-especialista','Operações',['impacto medido','contenção reversível','critério de retorno']),
    'Dependência vulnerável':('devsecops','seg-aplicacoes','Engenharia',['versão corrigida','teste de regressão','exceção com prazo se não houver correção']),
    'Capacidade no limite':('platform-engineer','sre','Operações',['projeção de saturação','limite por serviço','custo informado ou desconhecido']),
    'Falha de backup':('continuidade-especialista','sre','Operações',['causa','nova cópia','restauração de prova']),
    'Regressão em recurso de IA':('llmops','ia-observabilidade','Engenharia',['revisão afetada','versão anterior compatível','suíte repetida'])}
# Capacidades que nunca são de agente: o texto diz quem decide.
HUMAN={'aprovar:fornecedor':('Produto','Aprovação de fornecedor é decisão humana de Produto'),'alterar:orçamento':('Produto','Mudança de orçamento é decisão humana de Produto'),
    'acessar:host':(None,'Acesso ao host não é oferecido pelo ForgeIA'),'implantar:produção':('Operações','Implantação real exige autorização humana e fica fora deste ambiente')}
AGENT=['ler:metadados de trace','investigar:fonte restrita','ler:configuração','propor:configuração']


def report(x):
    x.check('Editar');kind=x.pick('event',list(PLAYBOOKS));text=x.text('text',1500,10);a,b,job,must=PLAYBOOKS[kind];items=personas88.personas(x)
    require(a in items and b in items,409,'Instale o pacote Segurança e operação na Biblioteca de personas');p,r=(personas88.answer(items[n],kind+' '+text) for n in (a,b))
    d=x.save('evento',dict(event=kind,text=text,proposer=a,reviewer=b,approver=job,must=must,guidance={a:p['achados'],b:r['achados']},plan=None,state='Aguardando plano'),'registrar evento')
    return dict(id=d['id'],propoe=items[a]['name'],revisa=items[b]['name'],autoriza=job,orientacao=p['achados']+r['achados'])
def plan(x):
    x.check('Editar');d=x.get('evento',x.text('id',20));require(d['state'] in ('Aguardando plano','Devolvido'),409);covered=x.many('covered',d['must']);missing=[m for m in d['must'] if m not in covered];require(not missing,422,'O plano não cobre: '+', '.join(missing))
    body=dict(steps=x.text('steps',2000,20),rollback=x.text('rollback',800,10),env=x.pick('env',personas88.ENVS),by=x.actor);x.save('evento',dict(d,plan=dict(body,hash=digest(body)),state='Em revisão',reviewed=None),'propor plano')
def review(x):
    d=x.get('evento',x.text('id',20));require(d['state']=='Em revisão',409);require(x.actor!=d['plan']['by'],403,'Quem propõe não revisa');ok=x.pick('result',['aprovar','devolver'])=='aprovar';require(x.job in ('Engenharia','QA','Operações'),403)
    x.save('evento',dict(d,state='Aguardando autorização' if ok else 'Devolvido',reviewed=dict(by=x.actor,note=x.text('note',600,5),hash=d['plan']['hash'])),'revisar plano')
def authorize(x):
    d=x.get('evento',x.text('id',20));require(d['state']=='Aguardando autorização',409);x.role(d['approver']);require(x.actor not in (d['plan']['by'],d['reviewed']['by']),403,'Propor, revisar e autorizar exigem três pessoas');require(x.args.get('hash')==d['plan']['hash']==d['reviewed']['hash'],409,'O plano mudou depois da revisão')
    x.save('evento',dict(d,state='Autorizado para execução manual',authorized=dict(by=x.actor,at=evo.now())),'autorizar plano');return dict(estado='Autorizado',execucao='manual e fora do ForgeIA; registre o resultado aqui')
def result(x):
    d=x.get('evento',x.text('id',20));require(d['state']=='Autorizado para execução manual',409);x.role('Operações','Engenharia');x.save('evento',dict(d,state='Concluído' if x.pick('outcome',['funcionou','voltou ao anterior'])=='funcionou' else 'Revertido',outcome=x.text('note',800,5)),'registrar resultado')
def capability(x):
    """Consulta única: agente segue persona + concessão; capacidade humana nunca é liberada a agente nem herdada por função."""
    tool=x.text('tool',80);who=x.args.get('agent')
    if tool in HUMAN:
        job,why=HUMAN[tool]
        if who:return dict(permitido=False,motivos=[why])
        return dict(permitido=job is not None and x.job==job and tool!='implantar:produção',motivos=[why])
    if who:return personas88.decide(x,who,tool,x.pick('env',personas88.ENVS,evo.ENV))
    return dict(permitido=x.can('Ler') and tool.startswith('ler:'),motivos=['leitura de metadados pela pessoa' if tool.startswith('ler:') else 'investigar conteúdo exige pedido e autorização registrados'])


def view(x):
    F=evo.field;agents=[dict(id=k,name=r['label']) for k,r in personas88.roster.roster(x.c,x.org,x.project).items() if r['status']=='Ativo'];cards=[]
    for d in sorted(x.items('evento').values(),key=lambda d:d['created'],reverse=True)[:500]:
        e=dict(id=d['id']);forms=[];acts=[]
        if d['state'] in ('Aguardando plano','Devolvido'):forms.append(evo.form('plan','Propor plano',F('steps','Passos','textarea'),F('rollback','Retorno','textarea'),F('env','Ambiente','text',personas88.ENVS),F('covered','O plano cobre','multi',d['must']),extra=e))
        if d['state']=='Em revisão':forms.append(evo.form('review','Revisar plano',F('result','Decisão','text',['aprovar','devolver']),F('note','Parecer','textarea'),extra=e))
        if d['state']=='Aguardando autorização' and x.job==d['approver']:acts.append(evo.action('authorize','Autorizar plano',confirm=True,id=d['id'],hash=d['plan']['hash']))
        if d['state']=='Autorizado para execução manual':forms.append(evo.form('result','Registrar resultado',F('outcome','Resultado','text',['funcionou','voltou ao anterior']),F('note','O que foi observado','textarea'),extra=e))
        cards.append(evo.card(d['event'],d['text'],f"Propõe: {d['proposer']} · revisa: {d['reviewer']} · autoriza: {d['approver']}",'Orientação: '+'; '.join(v for g in d['guidance'].values() for v in g),d['plan'] and f"Plano de {d['plan']['by']} para {d['plan']['env']}: {d['plan']['steps']} Retorno: {d['plan']['rollback']}",d.get('reviewed') and f"Parecer de {d['reviewed']['by']}: {d['reviewed']['note']}",badge=d['state'],key=d['id'],actions=acts,forms=forms))
    return dict(title=AREA,intro='Propor, revisar e autorizar exigem três pessoas. A execução é manual e registrada depois.',sections=[
        evo.section('Registrar evento',forms=[evo.form('report','Registrar evento',F('event','Evento','text',list(PLAYBOOKS)),F('text','O que foi observado','textarea'))]),evo.section(f'Eventos · {len(cards)}',cards=cards),
        evo.section('Quem pode o quê','Capacidades sensíveis não passam para agentes.',open=False,table=evo.table(['Capacidade','Quem decide'],[[k,v[1]] for k,v in HUMAN.items()]+[[k,'Agente com persona e concessão no ambiente'] for k in AGENT]),forms=[evo.form('capability','Verificar capacidade',F('tool','Capacidade','text',AGENT+list(HUMAN)),F('agent','Agente (vazio para mim)','text',agents,optional=True),F('env','Ambiente','text',personas88.ENVS,value=evo.ENV))])])


OPS={'report':report,'plan':plan,'review':review,'authorize':authorize,'result':result,'capability':capability}
READS=('capability',)
