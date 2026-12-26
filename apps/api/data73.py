"""Experimento local reproduzível. Únicos campos permitidos são inteiros e um grupo binário."""
import json,random,statistics as stats
from catalog import require,digest
import access,area_kit,bi52,databases48,devkit68,skills68

AREA='Kit de Dados'
SQL="""WITH origem AS (SELECT DISTINCT id,grupo,valor FROM jsonb_to_recordset(%s::jsonb)
 AS r(id int,grupo text,valor int) WHERE valor IS NOT NULL)
 SELECT id,grupo,valor FROM origem ORDER BY id"""
SCHEMA={'id':'inteiro sequencial','grupo':'A ou B','valor':'inteiro ou nulo'}


@skills68.handler('amostra73','Dados','Gerar medições sintéticas sem texto livre')
def generate(a,p):
    seed=a.get('seed')
    dist=a.get('distribution','Uniforme')
    n=a.get('n',120)
    require(type(seed)==int and 0<=seed<=999999 and type(n)==int and 100<=n<=500 and dist in ('Uniforme','Normal'),422,'Parâmetros fora dos limites')
    rng=random.Random(seed)
    rows=[]
    for i in range(n):
        noise=rng.randint(-10,10) if dist=='Uniforme' else round(max(-10,min(10,rng.gauss(0,4))))
        rows.append(dict(id=i,grupo='AB'[i%2],valor=100+noise+5*(i%2)))
    rows[5]['valor']=None
    rows[17]['valor']=800
    rows[82]['valor']=-400
    rows.append(dict(rows[3]))
    return dict(rows=rows,dataset=digest(rows),n=n,seed=seed,distribution=dist)


def valid(r):
    return set(r)==set(SCHEMA) and type(r['id'])==int and r['grupo'] in ('A','B') and (type(r['valor'])==int or r['valor'] is None)


@skills68.handler('perfil73','Dados','Perfil de integridade de uma amostra')
def profile(a,p):
    rows=a['rows']
    require(all(isinstance(r,dict) and valid(r) for r in rows),422,'Coluna ou valor não autorizado')
    return dict(total=len(rows),nulls=sum(x['valor'] is None for x in rows),duplicates=len(rows)-len({digest(r) for r in rows}))


kit=area_kit.Kit('Dados','Vera','analista de dados',[
 devkit68.skill('amostra-sintetica','amostra73','Gerar amostra por semente, comparar consultas e explicar anomalias.',
 [dict(input=dict(seed=i),expect=dict(rows='#121',seed=i)) for i in (1,3)]),
 devkit68.skill('perfil-sintetico','perfil73','Contar duplicatas e nulos e validar esquema fechado antes de consultar.',
 [dict(input=dict(rows=[dict(id=1,grupo='A',valor=None)]*n),expect=dict(nulls=n,duplicates=n-1)) for n in (1,2)])],
 [area_kit.tool('analise73','PostgreSQL por alias 48, fonte 52',dict(seed='integer',alias='string'),dict(dataset='string'))])


def analyze(sample,rows):
    x=[r['valor'] for r in rows]
    med=stats.median(x)
    mad=stats.median(abs(v-med) for v in x)
    outliers=[r['id'] for r in rows if abs(r['valor']-med)>6*max(1,mad)]
    groups={g:[r['valor'] for r in rows if r['grupo']==g and r['id'] not in outliers] for g in 'AB'}
    a,b=groups.values()
    difference=stats.mean(b)-stats.mean(a)
    pool=a+b
    rng=random.Random(sample['seed'])
    extreme=0
    for _ in range(999):
        rng.shuffle(pool)
        diff=sum(pool[len(a):])/len(b)-sum(pool[:len(a)])/len(a)
        extreme+=abs(diff)>=abs(difference)-1e-10
    return dict(anomalies=outliers,metrics={'Linhas limpas':len(rows),'Média':round(stats.mean(x),3),'Mediana':med,
        'Desvio padrão amostral':round(stats.stdev(x),3),'Desvio absoluto mediano':mad,
        'Média A sem anomalias':round(stats.mean(a),3),'Média B sem anomalias':round(stats.mean(b),3),
        'Diferença B menos A':round(difference,3),'Valor p bilateral':(extreme+1)/1000})


def manage(c,org,project,person,cmd,version,log):
    def workflow(records,actor,op,a,me):
        if op=='list':return dict(reports=list(records.values())[::-1][:500],schema=SCHEMA)
        require(op=='analyze',422,'Operação inválida')
        access.check(c,project,actor,'Usar conexão')
        sample=generate(a,{})
        raw=sample.pop('rows')
        quality=profile(dict(rows=raw),{})
        alias=a.get('alias')
        require(isinstance(alias,str) and alias.strip(),422,'Informe um alias')
        source=bi52.source(c,org,project,actor,alias)
        with databases48.connection(source) as db:
            db.rollback()
            db.execute("SET TRANSACTION READ ONLY")
            require(db.execute('SHOW transaction_read_only').fetchone()[0]=='on',409,'Exige transação somente leitura')
            rows=[dict(id=i,grupo=g,valor=v) for i,g,v in db.execute(SQL,(json.dumps(raw),))]
        expected={r['id']:r for r in raw if r['valor'] is not None}
        require(rows==list(expected.values()),409,'Divergência entre SQL e Python')
        result=analyze(sample,rows)
        origin=dict(alias=alias,sql=SQL,dataset=sample['dataset'],query=digest([alias,SQL,sample['dataset']]))
        return dict(id=origin['query'],quality=quality,origin=origin,**sample,**result,
                    trace={k:origin['query'] for k in [*result['metrics'],*quality,'anomalies']})
    return kit.manage(c,org,project,person,cmd,version,log,workflow)
