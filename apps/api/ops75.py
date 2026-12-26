"""Exercício simulado, sem acesso a comandos de infraestrutura."""
import uuid
from datetime import datetime,timezone
from catalog import require
import area_kit,devkit68,skills68,documents66,inbox42,support51,text62

AREA='Kit de Operações'
POP=['Conferir recebimento da ocorrência','Classificar o impacto','Registrar o resultado e comunicar']
RUN=['Pausar fila fictícia','Conferir fila isolada','Retomar fila fictícia','Verificar fila normal']
NAMES=['process-doc','incident-response','runbook','status-report','internal-comms','xlsx']
DOC=['Definir responsáveis, entradas e controles do POP','Triar e conter o incidente em simulação','Simular execução com verificação e retorno',
     'Calcular indicadores da fila','Preparar comunicado e perguntas frequentes','Calcular horas de revisão por evento']


def plan(i,x):
    n=x['count']
    require(type(n)==int and n>=0,422)
    return [dict(steps=POP,owner='Nina',input='Incidente recebido',output='Triagem conferida',control='Verificação por Ivo',cases=n),
            dict(priority='Alta' if n>=3 else 'Normal',auto=False),
            dict(steps=RUN,rollback='Restaurar o estado inicial da fila simulada',cases=n),
            dict(total=n,risk='Acúmulo' if n>=3 else 'Monitorar recorrência'),
            dict(message=f'Recebemos o ticket. Total de ocorrências na fila: {n}. A equipe está verificando o serviço.',
                 faq='Preciso reenviar? Não. Aguarde a atualização do atendimento.'),
            dict(hours=n*2)][i]


def skill(i):
    name=NAMES[i]
    @skills68.handler(name+'75','Operações',DOC[i])
    def execute(x,p):return plan(i,x)
    fields=['cases','priority','cases','total','message','hours']
    values=[[1,3],['Normal','Alta'],[1,3],[1,3],['~fila: 1','~fila: 3'],[2,6]]
    return devkit68.skill(name,name+'75',DOC[i],[dict(input=dict(count=n),expect={fields[i]:v}) for n,v in zip((1,3),values[i])])


kit=area_kit.Kit('Operações','Nina','analista de operações',[skill(i) for i in range(6)],
    [area_kit.tool('simular75','Triagem 42, análise 51, texto 62 e planilha 66',dict(id='string'),dict(stage='string'))],operator='Ivo')


def manage(c,org,project,person,cmd,version,log):
    def workflow(rows,actor,op,a,me):
        if op=='list':return dict(cases=[{k:v for k,v in r.items() if k!='file'} for r in list(rows.values())[::-1][:500]])
        if op=='files':return rows[a['id']]['file']
        if op=='open':
            require(me.job=='Autoria',403,'Abertura pela autoria')
            key='sim75-'+uuid.uuid4().hex[:12]
            d=dict(id=key,env=inbox42.ENV,source='simulacao75',fingerprint=key,group=key,category='error',component='Fila local',
                   risk=False,summary='ERR_FILA',status='Recebido',receipts=1,code='')
            inbox42.route(c,project,actor,org,dict(agent='',available=True,auto=False),d,log)
            received=inbox42.config(c)[1][key]
            masked=dict(id=key,level='ERROR',instruction=False,component=d['component'],sector='Técnico',code=d['summary'])
            analysis=support51.analyze(dict(rows=[masked],incidents=[received]),'Diagnóstico')
            d=dict(id=key,stage=received['status'],analysis=analysis,timeline=[],pop=plan(0,dict(count=1)),run=plan(2,dict(count=1)))
        else:
            d=rows.get(a.get('id'))
            require(d,404,'Incidente inexistente')
            if op=='communicate':
                require(me.job=='Autoria' and d['stage']=='Triagem humana',403,'Triagem pela autoria')
                n=sum(1 for x in inbox42.config(c)[1].values() if x.get('source')=='simulacao75')
                x=dict(count=n)
                msg=plan(4,x)
                text=msg['message']
                changes=text62.review(text,text62.GUIDE)
                for change in sorted(changes,key=lambda s:s['start'],reverse=True):
                    text=text[:change['start']]+change['after']+text[change['end']:]
                require(not text62.review(text,text62.GUIDE),409,'Revisão pendente')
                d.update(stage='Comunicação revisada',notice=text,changes=len(changes),faq=msg['faq'],severity=plan(1,x))
            elif op=='execute':
                require(me.job=='QA' and d['stage']=='Comunicação revisada',403,'Verificação pela Qualidade')
                devkit68.authorize(c,org,project,'Ivo agente','simular75')
                received=inbox42.config(c)[1][d['id']]
                require(received['status']=='Triagem humana' and d['notice'] and d['severity'],409,'POP incompleto')
                queue='normal'
                checks=[]
                for step,state in zip(RUN,['isolada','isolada','normal','normal']):
                    if step==RUN[0]:queue='isolada'
                    if step==RUN[2]:queue='normal'
                    require(queue==state,409,'Restaurar fila simulada')
                    checks.append(dict(step=step,state=queue))
                d.update(stage='Contenção simulada',executor='Ivo',checks=checks,popDone=POP,restored=queue=='normal')
            elif op=='report':
                require(me.job=='Autoria' and d['stage']=='Contenção simulada',403,'Relatório após contenção')
                n=sum(1 for x in inbox42.config(c)[1].values() if x.get('source')=='simulacao75')
                approved=sum(x['stage']=='Aprovado' for x in rows.values())
                file=documents66.generate(dict(format='XLSX',values=[n]))
                require(file['checks']['cached']==plan(5,dict(count=n))['hours'],409,'Indicador divergente')
                d.update(stage='Pós-mortem',metrics=dict(**plan(3,dict(count=n)),approved=approved,hours=n*2),file=file,
                         decision='Monitorar a fila e revisar o limite antes de mudar capacidade.',
                         lessons='A fila simulada atrasou. A causa permanece em investigação. Operações deve revisar alertas no próximo exercício.')
            elif op=='approve':
                require(me.job=='Produto' and d['stage']=='Pós-mortem',403,'Aprovação de Produto')
                d.update(stage='Aprovado',approver=actor)
            else:require(False,403,'Sem correção automática')
        d['timeline'].append(dict(actor=actor,stage=d['stage'],at=datetime.now(timezone.utc).isoformat()))
        return d
    return kit.manage(c,org,project,person,cmd,version,log,workflow)
