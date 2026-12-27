"""Data analysts and BI. SQL through etapa 48 aliases, independent recomputation, contracts for BI vendors.

Rows never leave this process for external models. BI operations are request contracts; nothing is sent.
"""
import os,re
from datetime import date
from uuid import uuid4
from catalog import require,digest
import access,roster,databases48,bi52job
import ambiente

AREA='Analistas e BI'
ENV=os.getenv('FORGEIA_ENV')
DATA_SECTORS=('Técnico','QA','Implantação')
ROW_POLICY={'Produto':('Técnico','QA'),'QA':('QA',),'Autoria':('Técnico',),'Engenharia':('Técnico',),'Operações':DATA_SECTORS}
METRICS={
    'Taxa de retrabalho':dict(numerator='Demandas concluídas no período com uma ou mais devoluções',
        denominator='Demandas concluídas no período com devoluções conhecidas (nulos excluídos e contados)',
        filter='Setor permitido ao perfil. Última linha por demanda (duplicadas descartadas)',period='approved_at no intervalo [início, fim)',
        zero='Denominador zero resulta em indefinido, nunca 0%'),
    'Tempo de aprovação':dict(numerator='Soma das horas entre submitted_at e approved_at',denominator='Demandas concluídas e aprovadas no período',
        filter='Setor permitido ao perfil. Última linha por demanda',period='approved_at no intervalo [início, fim)',zero='Sem aprovações resulta em indefinido')}
PROVENANCE=dict(source='Banco do setor (PostgreSQL) · tabela sintética work_items',refresh='Consulta somente leitura, feita quando você pede',
    rows='Por setor conforme o papel',columns='a coluna do responsável é vedada à leitura e nunca é consultada')
SQL="""WITH d AS (SELECT DISTINCT ON (demand) id,demand,returns,submitted_at,approved_at,state FROM work_items
      WHERE sector=%(sector)s ORDER BY demand,id DESC),
 p AS (SELECT * FROM d WHERE state='Concluída' AND approved_at>=%(start)s AND approved_at<%(end)s)
SELECT count(*) FILTER (WHERE returns>0) numerator, count(returns) denominator,
 round((count(*) FILTER (WHERE returns>0))::numeric/nullif(count(returns),0),4) rate,
 count(*) approvals, round(avg(extract(epoch FROM approved_at-submitted_at)/3600)::numeric,4) hours,
 count(*) FILTER (WHERE returns IS NULL) nulls FROM p"""
RAW='SELECT id,sector,demand,returns,submitted_at,approved_at,state FROM work_items WHERE sector=ANY(%s) ORDER BY id LIMIT 500'
PLATFORMS={
    'Power BI':dict(edition='Pro, Premium por usuário ou capacidade Fabric/Premium',api='REST v1.0',
        read='POST /v1.0/myorg/groups/{groupId}/datasets/{datasetId}/executeQueries',
        refresh='POST /v1.0/myorg/groups/{groupId}/datasets/{datasetId}/refreshes',
        publish='POST /v1.0/myorg/groups/{groupId}/imports',auth='Microsoft Entra ID (OAuth 2)',
        alternative='CSV ou relatório Markdown local importado no Power BI Desktop',source='https://learn.microsoft.com/rest/api/power-bi/'),
    'Tableau':dict(edition='Tableau Cloud ou Tableau Server',api='REST API',
        read='GET /api/{version}/sites/{site-id}/views/{view-id}/data',
        refresh='POST /api/{version}/sites/{site-id}/datasources/{datasource-id}/refresh',
        publish='POST /api/{version}/sites/{site-id}/datasources',auth='Personal Access Token ou Connected App',
        alternative='CSV para Tableau Desktop. Tableau Public publica dados abertamente e não deve receber dados privados',
        source='https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api.htm'),
    'Looker':dict(edition='Looker (Google Cloud core) ou Looker original',api='API 4.0',
        read='POST /api/4.0/queries/run/{result_format}',refresh='Regeneração de tabela derivada persistente pela API 4.0. Endpoint a confirmar na versão instalada',
        publish='LookML versionado em Git, sem publicação pela API neste ciclo',auth='client_id e client_secret da API',
        alternative='CSV local e modelo LookML revisado',source='https://cloud.google.com/looker/docs/reference/looker-api/latest'),
    'Qlik':dict(edition='Qlik Cloud ou Qlik Sense Enterprise client-managed',api='REST e Engine API',
        read='Engine API (JSON-RPC sobre WebSocket)',refresh='Cloud: POST /api/v1/reloads · client-managed: POST /qrs/app/{id}/reload',
        publish='Importação de app pela API REST. Endpoint a confirmar na edição',auth='Chave de API (Cloud) ou certificado (client-managed)',
        alternative='CSV ou QVD gerado fora do ForgeIA',source='https://qlik.dev/apis/rest/reloads/')}
RUNTIMES={'Python':'Execução isolada sem rede (bi52job.py, biblioteca padrão)','R':'Indisponível. Nenhuma imagem R instalada ou baixada'}
OPERATIONS={'read':'Usar conexão','refresh':'Executar','publish':'Autorizar ferramenta'}


def records(c,project):
    out=dict(report={},consent={},review={})
    for x in c.execute('SELECT info FROM admin_log WHERE area=%s ORDER BY seq',(AREA,)):
        d=x['info']
        if d.get('env')==ENV and d.get('project')==project and d.get('kind') in out:out[d['kind']][d['id']]=d
    return out


def period(a):
    start,end=str(a.get('start','')),str(a.get('end',''))
    require(re.fullmatch(r'\d{4}-\d{2}-\d{2}',start) and re.fullmatch(r'\d{4}-\d{2}-\d{2}',end),422,'Período inválido')
    require(0<(date.fromisoformat(end)-date.fromisoformat(start)).days<=92,422,'Período de 1 a 92 dias')
    return start,end


def source(c,org,project,actor,alias):
    """Resolve the actor's sector alias exactly as etapa 48 does. The password stays in the secret file."""
    seat=access.row(c,project,actor)
    rows=[x['info'] for x in c.execute("SELECT info FROM admin_log WHERE area=%s AND action IN ('register','revoke') ORDER BY seq",(databases48.AREA,))]
    latest={}
    for r in rows:
        if r['env']==ENV and r['sector']==seat['sector']:latest[r['id']]=r
    row=databases48.resolve(latest.values(),alias,seat['sector'])
    require(row['engine']=='PostgreSQL',409,'Métricas exigem alias PostgreSQL')
    return databases48.Profile.model_validate({k:row[k] for k in databases48.Profile.model_fields})


def compute(c,org,project,actor,a):
    role=access.jobs(project)[actor]
    sectors=a.get('sectors')
    require(type(sectors) is list and sectors and set(sectors)<=set(DATA_SECTORS),422)
    require(set(sectors)<=set(ROW_POLICY.get(role,())),403,'Setor de dados fora da restrição de linhas')
    start,end=period(a)
    p=source(c,org,project,actor,a.get('alias',''))
    with databases48.connection(p) as db:
        sql=[]
        for s in sectors:
            r=db.execute(SQL,dict(sector=s,start=start,end=end)).fetchone()
            sql.append(dict(sector=s,numerator=r[0],denominator=r[1],rate=None if r[2] is None else float(r[2]),
                            approvals=r[3],hours=None if r[4] is None else float(r[4]),nulls=r[5]))
        cur=db.execute(RAW,(sectors,))
        names=[x[0] for x in cur.description]
        rows=[dict(zip(names,x)) for x in cur.fetchall()]
    require('responsible' not in names)
    job=bi52job.run(dict(rows=rows,sectors=sectors,start=start,end=end))
    comparison=[]
    for s,j in zip(sql,job['results']):
        comparison.append(dict(sector=s['sector'],sql=dict(rate=s['rate'],hours=s['hours']),python=dict(rate=j['rework']['value'],hours=j['approval']['hours']),
            match=s['rate']==j['rework']['value'] and s['hours']==j['approval']['hours'] and s['numerator']==j['rework']['numerator']
                  and s['denominator']==j['rework']['denominator'] and s['nulls']==j['excluded_null_returns']))
    return dict(sql=sql,python=job['results'],comparison=comparison,quality=job['quality'],dataset=job['dataset'],
                svg=job['svg'],report=job['report'],period=dict(start=start,end=end),provenance=PROVENANCE,rows=rows)


def manage(c,org,project,actor,cmd,version,log):
    ambiente.gate(AREA)
    access.check(c,project,actor,'Usar conexão')
    role=access.jobs(project)[actor]
    s=records(c,project)
    if cmd.op=='list':
        team=[dict(name=r['label'],function=r['function'],status=r['status']) for r in roster.roster(c,org,project).values()
              if r['function'] in ('Analista de dados','Revisor de dados')]
        return dict(version=version,role=role,self=actor,sectors=ROW_POLICY.get(role,()),metrics=METRICS,provenance=PROVENANCE,platforms=PLATFORMS,
            runtimes=RUNTIMES,operations=OPERATIONS,team=team,reports=[dict(x,review=next((r for r in s['review'].values() if r['report']==x['id']),None)) for x in s['report'].values()],consents=list(s['consent'].values()),
            reviews=list(s['review'].values()),
            audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    op,a=cmd.op,cmd.args
    def save(kind,d):
        d.update(kind=kind,env=ENV,project=project)
        log(c,org,actor,AREA,op,d)
        return d
    if op=='compute':
        r=compute(c,org,project,actor,a)
        log(c,org,actor,AREA,'compute',dict(env=ENV,project=project,kind='query',dataset=r['dataset'],sectors=a['sectors'],match=all(x['match'] for x in r['comparison'])))
        r.pop('rows')
        return r
    if op=='export':
        r=compute(c,org,project,actor,a)
        log(c,org,actor,AREA,'export',dict(env=ENV,project=project,kind='query',dataset=r['dataset'],count=len(r['rows'])))
        return dict(job=dict(rows=r['rows'],sectors=a['sectors'],start=r['period']['start'],end=r['period']['end']),dataset=r['dataset'])
    if op=='ai':
        require(not set(a)-{'metric','aggregates'},403,'Linhas privadas não são enviadas a modelos externos')
        require(type(a.get('aggregates')) is dict and all(type(v) in (int,float,type(None)) for v in a['aggregates'].values()),403,'Somente agregados numéricos')
        return dict(status='Somente agregados aceitos. Modelo externo desativado no laboratório; nada foi enviado.',sent=False)
    require(cmd.expected==version,409,'Atualize o módulo')
    if op=='report':
        require(role in ('Produto','Operações','Autoria','Engenharia'),403,'Relatório pelo analista')
        r=compute(c,org,project,actor,a)
        require(all(x['match'] for x in r['comparison']),409,'SQL e cálculo independente divergem')
        d=dict(id=str(uuid4()),author=actor,dataset=r['dataset'],period=r['period'],sectors=a['sectors'],markdown=r['report'],svg=r['svg'],
               comparison=r['comparison'],quality=r['quality'],provenance=PROVENANCE,hash=digest([r['report']]))
        return dict(id=save('report',d)['id'],hash=d['hash'])
    if op=='review':
        report=s['report'].get(a.get('id'))
        require(report,404)
        require(role=='QA' and actor!=report['author'],403,'Revisão por revisor de dados diferente do autor')
        require(a.get('decision') in ('Aprovado','Devolvido'),422)
        save('review',dict(id=report['id'],report=report['id'],hash=report['hash'],decision=a['decision'],note=str(a.get('note',''))[:200],actor=actor))
        return dict(decision=a['decision'])
    if op=='consent':
        require(role=='Produto',403,'Consentimento do responsável de Produto')
        require(a.get('platform') in PLATFORMS and a.get('operation') in ('refresh','publish'),422)
        key=digest([a['platform'],a['operation'],a.get('report','')])
        save('consent',dict(id=key,platform=a['platform'],operation=a['operation'],report=a.get('report',''),actor=actor,
                            cost=str(a.get('cost','Sem custo no laboratório'))[:100]))
        return dict(id=key)
    if op=='bi':
        name,operation=a.get('platform'),a.get('operation')
        require(name in PLATFORMS and operation in OPERATIONS,422)
        access.check(c,project,actor,OPERATIONS[operation])
        if operation!='read':
            require(digest([name,operation,a.get('report','')]) in s['consent'],403,'Consentimento do responsável ausente')
        if operation=='publish':
            review=s['review'].get(a.get('report',''))
            require(review and review['decision']=='Aprovado',409,'Relatório sem revisão aprovada')
        return dict(platform=name,operation=operation,request=PLATFORMS[name][operation],edition=PLATFORMS[name]['edition'],
                    status='Contrato local. Integração externa não verificada; nada foi enviado.')
    require(False,404,'Operação inexistente')
