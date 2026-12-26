"""Trilha de registros da fábrica: quem fez o quê, em que módulo e quando. Lê e exporta; não grava nem mostra o conteúdo do registro."""
import base64,re
from datetime import date,timedelta
import evo,filas,people
from catalog import require

AREA='Trilha de registros';READS=('export',);STAGE=125;MOST=20000
COLUMNS=['numero','quando','pessoa','nome','modulo','acao']


def period(x):
    """Filtros conferidos. Sem escolha, os últimos 30 dias."""
    out=[]
    for name,default in (('since',date.today()-timedelta(30)),('until',date.today())):
        v=x.args.get(name) or default.isoformat();require(isinstance(v,str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}',v),422,'Use uma data válida')
        try:out.append(date.fromisoformat(v))
        except ValueError:require(False,422,'Use uma data válida')
    require(out[0]<=out[1],422,'A data inicial deve vir antes da final');require((out[1]-out[0]).days<=366,422,'Escolha até um ano por vez')
    who=str(x.args.get('person') or '');area=str(x.args.get('module') or '');require(len(who)<=60 and len(area)<=80,422,'Filtro inválido');return *out,who,area


def rows(x,limit):
    since,until,who,area=period(x)
    where=f"created>=%s::date::timestamp AT TIME ZONE {filas.ZONE} AND created<(%s::date+1)::timestamp AT TIME ZONE {filas.ZONE} AND (%s='' OR actor=%s) AND (%s='' OR area=%s)";args=(since,until,who,who,area,area)
    total=x.c.execute('SELECT count(*) n FROM admin_log WHERE '+where,args).fetchone()['n']
    found=x.c.execute("SELECT seq,to_char(created AT TIME ZONE "+filas.ZONE+",'YYYY-MM-DD HH24:MI:SS') at,actor,area,action FROM admin_log WHERE "+where+' ORDER BY seq DESC LIMIT %s',(*args,limit)).fetchall()
    return total,[[r['seq'],r['at'],r['actor'],people.label(x.project,r['actor']),r['area'],r['action']] for r in found],(since,until,who,area)


def fields(x,since,until,who,area):
    F=evo.field;import matriz
    return [F('since','De','date',value=since.isoformat()),F('until','Até','date',value=until.isoformat()),F('person','Pessoa','text',[dict(id=p,name=people.label(x.project,p)) for p in people.names(x.project)],who,optional=True),
        F('module','Módulo','text',sorted(matriz.AREA),area,optional=True)]


def export(x):
    x.check('Exportar');total,found,_=rows(x,MOST)
    return dict(name='trilha.csv',content=base64.b64encode(evo.to_csv(COLUMNS,found).encode()).decode(),info=dict(registros=len(found),aviso='' if total<=MOST else f'O período tem {total} registros. O arquivo traz os {MOST} mais recentes: reduza o período para o restante'))


def view(x):
    total,found,chosen=rows(x,50)
    return dict(title=AREA,intro='Quem fez o quê, em que módulo e quando. O conteúdo de cada registro fica no próprio módulo.',sections=[
        evo.section('Consultar',forms=[evo.form('list','Filtrar',*fields(x,*chosen))]),
        evo.section('Registros',f'{total} no período. A tabela mostra os 50 mais recentes.',table=evo.table(COLUMNS,found,'Registros do período')),
        *([evo.section('Exportar',forms=[evo.form('export','Exportar CSV',*fields(x,*chosen))])] if x.can('Exportar') else [])])


OPS=dict(export=export)
