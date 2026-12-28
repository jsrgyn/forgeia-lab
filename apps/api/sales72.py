"""CRM sintético. Valores inteiros em centavos e datas de simulação."""
import uuid
from datetime import date,timedelta
from catalog import require
import area_kit, skills68, devkit68, documents66

AREA='Kit de Vendas'
STAGES={'Lead':10,'Qualificada':35,'Proposta':60,'Revisada':70,'Aprovada':85,'Ganha':100,'Perdida':0}
GUIDE={'Preço':'Compare o custo total do piloto com o orçamento. Não prometa desconto.',
       'Prazo':'Confirme capacidade e proponha uma implantação em fases.',
       'Escopo':'Registre as exclusões e valide os critérios de aceite.'}
QUESTIONS=['Qual processo precisa melhorar?','Quem decide a compra?','Qual é o orçamento disponível?','Quando precisa do piloto?']
LABEL='Gerado por IA em simulação · revisão humana obrigatória · sem valor contratual'


@skills68.handler('perfil72','Vendas','Perfil ideal para o piloto de automação')
def profile(x,p):
    size=x.get('size',0)
    fit=x.get('segment') in ('Serviços','Educação') and type(size)==int and 10<=size<=200
    return dict(fit=fit,eligible=fit and x.get('consent') is True,questions=QUESTIONS)


@skills68.handler('funil72','Vendas','Previsão ponderada pela etapa comercial')
def forecast(x,p):
    deals=x['deals']
    counts={s:0 for s in STAGES}
    total=weighted=0
    for d in deals:
        value,stage=d['value'],d['stage']
        require(type(value)==int and value>0 and stage in STAGES,422,'Valor ou etapa inválida')
        counts[stage]+=1
        total+=value
        weighted+=value*STAGES[stage]
    return dict(counts=counts,total=total,forecast=(weighted+50)//100,count=len(deals),
                conversion=round(100*counts['Ganha']/len(deals),2) if deals else 0)


SKILLS=[
 devkit68.skill('prospeccao','perfil72','Qualificar contas fictícias, validar consentimento e registrar descoberta antes de propor o piloto.',
 [dict(input=dict(segment='Serviços',size=50,consent=True),expect=dict(eligible=True)),
  dict(input=dict(segment='Educação',size=15,consent=False),expect=dict(eligible=False))]),
 devkit68.skill('previsao','funil72','Somar a receita ponderada pela etapa e apresentar o funil.',
 [dict(input=dict(deals=[]),expect=dict(forecast=0)),dict(input=dict(deals=[dict(value=10000,stage='Proposta')]),expect=dict(forecast=6000))])]
kit=area_kit.Kit('Vendas','Caio','executivo de vendas',SKILLS,[
 area_kit.tool('crm72','CRM sintético e previsão',dict(id='string'),dict(stage='string')),
 area_kit.tool('proposta72','Editor de documentos local',dict(lines='array'),dict(content='string'))],
 [area_kit.tool('crm-api72','Central 59 · GET /accounts/{id} · desligado',dict(id='string'),dict(account='object'),True)])


def workflow(rows,actor,op,a,me):
    if op=='list':
        return dict(deals=[{k:v for k,v in d.items() if k!='files'} for d in reversed(list(rows.values()))],
                    metrics=forecast(dict(deals=list(rows.values())),{}),guide=GUIDE,questions=QUESTIONS,weights=STAGES)
    if op=='lead':
        require(me.job=='Autoria',403,'Prospecção pela autoria')
        value,size=a.get('value'),a.get('size')
        require(type(value)==int and 0<value<=100000000 and type(size)==int and 1<=size<=5000,422,'Valor ou porte inválido')
        require(a.get('segment') in ('Serviços','Educação','Varejo'),422,'Segmento inválido')
        code=uuid.uuid4().hex[:10]
        return dict(id=code,account='Empresa fictícia '+code,contact='lead-'+code+'@example.invalid',
                    segment=a['segment'],size=size,consent=a.get('consent') is True,stage='Lead',author=actor,
                    fit=profile(a,{})['fit'],value=value,history=['Lead'])
    d=rows.get(a.get('id'))
    require(d,404,'Oportunidade inexistente')
    if op=='revoke':
        require(me.job in ('Autoria','Operações'),403,'Perfil sem autorização')
        return dict(d,consent=False,follow=None)
    if op=='files':
        require(d.get('files'),409,'Proposta pendente')
        return d['files']
    require(d['consent'],403,'Contato sem consentimento')
    transitions={'qualify':('Lead','Autoria','Qualificada'),'proposal':('Qualificada','Autoria','Proposta'),
                 'review':('Proposta','QA','Revisada'),'approve':('Revisada','Produto','Aprovada'),
                 'follow':('Aprovada','Operações','Aprovada'),'win':('Aprovada','Autoria','Ganha'),'lose':('Aprovada','Autoria','Perdida')}
    require(op in transitions,422,'Ação desconhecida')
    before,who,after=transitions[op]
    require(me.job==who,403,'Ação reservada ao perfil de '+who)
    require(d['stage']==before,409,'Etapa incompatível')
    if op=='qualify':
        require(d['fit'],422,'Fora do perfil ideal')
        require(a.get('need') in ('Agendamento','Relatórios') and a.get('decision') is True and
                type(a.get('budget'))==int and a['budget']>=d['value'] and a.get('deadline') in (30,60,90),422,'Descoberta incompleta ou orçamento insuficiente')
        d.update(need=a['need'],budget=a['budget'],deadline=a['deadline'],decision=True)
    if op=='proposal':
        lines=[LABEL,d['account'],'Piloto de automação de '+d['need'],f"Preço total R$ {d['value']//100},{d['value']%100:02d}",
               f"Prazo após aceite de {d['deadline']} dias. Pagamento na entrega.",
               'Inclui configuração e treinamento. Não inclui licenças externas.','Aceite após teste do fluxo com dados sintéticos. Validade de 15 dias.']
        d['files']={ext:documents66.generate(dict(format='REPORT_'+ext,title='Proposta comercial',lines=lines)) for ext in ('DOCX','PDF')}
        d['lines']=lines
    if op=='review':d['reviewer']=actor
    if op=='approve':d.update(approver=actor,approved={k:v['hash'] for k,v in d['files'].items()})
    if op=='follow':
        require(a.get('objection') in GUIDE and type(a.get('days'))==int and 1<=a['days']<=30,422,'Escolha objeção e prazo')
        d['follow']=dict(day=str(date.today()+timedelta(days=a['days'])),message=GUIDE[a['objection']],sent=False)
    if op in ('win','lose'):d['follow']=None
    return dict(d,stage=after,history=d['history']+[op])


def manage(*args):
    return kit.manage(*args,workflow)
