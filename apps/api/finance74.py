"""Fechamento sintético em centavos de BRL, sem conexão bancária."""
import csv,io
from decimal import Decimal,ROUND_HALF_UP
from datetime import date,timedelta
from catalog import require,digest
import area_kit,devkit68,documents66,people,skills68

AREA='Kit de Finanças'
def label():return 'Apoio à decisão · não substitui contador · simulação em BRL · '+people.zone()
STATEMENT='id,centavos\nREC,800000\nCUSTO,-399000\nTARIFA,-5000\n'
DEFAULT=dict(revenue=1000000,cost=400000,expense=200000,budget=1100000,unit=7000,income=300000,outflow=250000)
TONES={'Cordial':'Olá, podemos ajudar com o pagamento?','Direto':'Confira o vencimento e informe a previsão de pagamento.'}


def calculate(a):
    inputs={k:a.get(k,v) for k,v in DEFAULT.items()}
    require(all(type(x)==int and 0<=x<=100000000 for x in inputs.values()),422,'Use centavos inteiros não negativos')
    require(inputs['revenue']>=200000 and inputs['unit']>0,422,'Receita mínima de R$ 2.000 e custo unitário positivo')
    capital,receivable=500000,200000
    revenue,cost,expense,budget,unit,income,outflow=inputs.values()
    profit=revenue-cost-expense
    change=profit-receivable
    cash=capital+change
    variance=revenue-budget
    ledger={'REC':revenue-receivable,'CUSTO':-cost,'DESP':-expense}
    bank={r['id']:int(r['centavos']) for r in csv.DictReader(io.StringIO(STATEMENT))}
    differences=[dict(id=k,ledger=ledger.get(k),bank=bank.get(k)) for k in sorted(ledger.keys()|bank.keys()) if ledger.get(k)!=bank.get(k)]
    projections={str(i*30):cash+receivable+i*(income-outflow) for i in (1,2,3)}
    tone=a.get('tone','Cordial')
    require(tone in TONES,422,'Tom inválido')
    reminders=[dict(day=str(date(2027,1,15)+timedelta(days=i)),text=TONES[tone]+' '+msg,sent=False)
               for i,msg in [(-3,'Vencimento em três dias.'),(0,'Vence hoje.'),(7,'Sete dias após o vencimento. Desconsidere se já pagou.')]]
    prices=[]
    for name,n,margin in [('Essencial',1,20),('Equipe',5,30),('Escala',10,40)]:
        price=int((Decimal(unit*n*100)/(100-margin)).quantize(Decimal(1),rounding=ROUND_HALF_UP))
        prices.append(dict(plan=name,quantity=n,margin=margin,price=price,profit=price-unit*n))
    return {'financial-statements':dict(receita=revenue,custos=cost,despesas=expense,lucro=profit,inicial=capital,
            fluxo=change,caixa=cash,receber=receivable,ativo=cash+receivable,passivo=0,patrimonio=capital+profit),
            'variance-analysis':dict(orcado=budget,realizado=revenue,desvio=variance,
                motivo='Receita inferior à meta' if variance<0 else 'Receita acima da meta' if variance>0 else 'Meta atingida'),
            'reconciliation':dict(differences=differences,delta=sum(bank.values())-sum(ledger.values())),
            'cash-flow-snapshot':projections,'invoice-chase':dict(tone=tone,steps=reminders),'pricing':dict(plans=prices)}


def skill(name,description,expected):
    def execute(a,p):return calculate(a)[name]
    skills68.handler(name+'74','Finanças',description)(execute)
    tests=[dict(input=dict(revenue=n),expect=check) for n,check in zip((1000000,1100000),expected)]
    return devkit68.skill(name,name+'74',description,tests)


kit=area_kit.Kit('Finanças','Otávio','analista financeiro',[
 skill('financial-statements','Conferir DRE, fluxo de caixa e balanço em centavos.',[dict(lucro=400000),dict(lucro=500000)]),
 skill('variance-analysis','Explicar diferença para o orçamento.',[dict(desvio=-100000),dict(desvio=0)]),
 skill('reconciliation','Conciliar extrato CSV por identificador.',[dict(differences='#3'),dict(differences='#4')]),
 skill('cash-flow-snapshot','Projetar três períodos de caixa.',[{'30':950000},{'30':1050000}]),
 skill('invoice-chase','Simular cobrança sem envio.',[dict(steps='#3'),dict(tone='Cordial')]),
 skill('pricing','Simular pacotes e margens.',[dict(plans='#3'),dict(plans='#3')])],
 [area_kit.tool('financas74','Fechamento fictício e Calc 66',dict(revenue='integer'),dict(content='string'))])


def workflow(rows,actor,op,a,me):
    if op=='list':
        return dict(defaults=DEFAULT,label=label(),statement=STATEMENT,reports=[{k:v for k,v in r.items() if k!='files'} for r in list(rows.values())[::-1][:500]])
    if op=='files':return rows[a['id']]['files']
    require(me.job in ('Autoria','Produto') and op=='close',403,'Fechamento pela autoria ou produto')
    r=calculate(a)
    s=r['financial-statements']
    v=r['variance-analysis']
    vals=[s[k] for k in ('inicial','receita','custos','despesas','receber')]+[v['orcado']]+[a.get(k,DEFAULT[k]) for k in ('income','outflow','unit')]
    doc=documents66.generate(dict(format='FINANCE',values=vals,zone=people.zone()))
    expected=[s[k] for k in ('lucro','caixa','ativo','patrimonio')]+[v['desvio'],s['fluxo']]+list(r['cash-flow-snapshot'].values())+[p['price'] for p in r['pricing']['plans']]
    require(s['ativo']==s['patrimonio']+s['passivo'] and expected==doc['checks']['cents'],409,'Divergência entre Calc e fechamento')
    return dict(id=digest([vals,r]),report=r,label=label(),files=doc,checked=len(expected))


def manage(*args):return kit.manage(*args,workflow)
