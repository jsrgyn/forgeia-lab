"""Visão geral e execuções calculadas no servidor. A tela recebe os números e uma página de cada setor, nunca todas as demandas."""
from datetime import date,timedelta
import filas,listas,people
from backlog import Z
from catalog import require

SETORES=dict(Produto=('Análise','Especificação em revisão','Documentação','Cancelada','Rejeitada'),Engenharia=('Viabilidade','Plano em revisão','Desenvolvimento','Revisão de código','Integração'),
    Qualidade=('QA','Versão congelada','Validação final'),**{'Operações':('Elegível','Autorização de implantação',Z)},Suporte=('Falha',))
DECISOES=('Aprovar','Devolver','Rejeitar')
CAMPOS={'busca','de','ate','prioridade','responsavel','setor','pagina'}
PAGINA=10


def setor(e):
    fase=e['origem'] if e['estado'] in ('Bloqueada','Devolvida') else e['estado']
    return next((k for k,v in SETORES.items() if fase in v),'Produto')
def segunda(dia):
    d=date.fromisoformat(dia);return (d-timedelta(days=d.weekday())).isoformat()


def resumo(itens,defeitos,minhas=(),falhas=(),publicadas=(),de='',ate=''):
    """`itens`: código → acontecimentos em ordem, o último com regras e dependências. Tempo em segundos, dia no fuso da fábrica."""
    dentro=lambda x:(not de or x['dia']>=de) and (not ate or x['dia']<=ate)
    por={}
    for d in defeitos:
        if d['code'] in itens and dentro(d):por.setdefault(d['code'],[]).append(d)
    linhas=[]
    for code,eventos in itens.items():
        ativos=[e for e in eventos if dentro(e)];ruins=por.get(code,[])
        if not ativos and not ruins:continue
        ultimo=eventos[-1];decisoes=[e for e in ativos if e['acao'] in DECISOES];saiu=next((e for e in ativos if e['estado']==Z),None)
        linhas.append(dict(code=code,version=ultimo['version'],setor=setor(ultimo),estado=ultimo['estado'],minha=code in minhas,defeitos=len(ruins),decisoes=len(decisoes),
            alerta=bool(ultimo['estado'] in filas.STOPPED or not ultimo['regras'] or any(x not in publicadas for x in ultimo['dependencias']) or (code,ultimo['version']) in falhas or ruins),
            qa=[e['acao'] for e in decisoes if e['papel']=='QA'],espera=sum(e['t']-eventos[e['version']-2]['t'] for e in decisoes),semana=saiu and segunda(saiu['dia']),ciclo=saiu and saiu['t']-eventos[0]['t'],t=ultimo['t']))
    cartoes=[]
    def cartao(rotulo,lista,valor=None,tipo='numero',n=None,nota='demandas'):cartoes.append(dict(rotulo=rotulo,valor=len(lista) if valor is None and tipo=='numero' else valor,tipo=tipo,n=len(lista) if n is None else n,nota=nota))
    media=lambda lista,k:sum(r[k] for r in lista)/len(lista) if lista else None
    saidas=[r for r in linhas if r['ciclo'] is not None];esperas=[r for r in linhas if r['decisoes']];avaliadas=[r for r in linhas if r['qa']];voltaram=[r for r in avaliadas if 'Devolver' in r['qa']];afetadas=[r for r in linhas if r['defeitos']]
    cartao('Com atividade',linhas);cartao('Na minha fila',[r for r in linhas if r['minha']]);cartao('Bloqueadas',[r for r in linhas if r['estado']=='Bloqueada']);cartao('Com alertas',[r for r in linhas if r['alerta']])
    cartao('Criação até publicação',saidas,media(saidas,'ciclo'),'duracao',nota='publicadas · média');cartao('Espera por aprovação',esperas,media(esperas,'espera'),'duracao',nota='demandas · média acumulada')
    cartao('Retrabalho de QA',voltaram,len(voltaram)/len(avaliadas) if avaliadas else None,'parte',len(avaliadas),f'avaliadas · {len(voltaram)} devolvidas');cartao('Avaliadas por QA',avaliadas)
    cartao('Defeitos pós-versão',afetadas,sum(r['defeitos'] for r in afetadas),n=len(afetadas),nota='demandas afetadas')
    semanas=sorted({r['semana'] for r in saidas},reverse=True)
    for s in semanas[:26]:cartao('Semana de '+'/'.join(reversed(s.split('-'))),[r for r in saidas if r['semana']==s])
    if not semanas:cartao('Concluídas por semana',[],None,'duracao')
    return linhas,cartoes


def painel(c,project,person,role,can,args):
    require(set(args)<=CAMPOS and args.get('setor','Produto') in SETORES,422,'Verifique os campos do painel')
    pagina=args.get('pagina',1);require(type(pagina) is int and pagina>=1,422,'Página inválida')
    p=listas.Pedido(dict(busca=args.get('busca',''),filtros={k:args.get(k) or '' for k in ('de','ate','prioridade','responsavel')}),filas.ORDERS,dict(prioridade=('Alta','Média','Baixa'),responsavel=None,de=date,ate=date))
    de,ate=p.filters.get('de',''),p.filters.get('ate','');require(not (de and ate) or de<=ate,422,'A data inicial deve vir antes da final')
    onde,valores=['true'],[]
    if p.search:onde.append(listas.PLAIN.format('texto')+' LIKE %s');valores.append(listas.like(p.search))
    for k in ('prioridade','responsavel'):
        if k in p.filters:onde.append(k+'=%s');valores.append(p.filters[k])
    base={r['code']:r for r in c.execute(f"SELECT code,version,problema,estado,prioridade,responsavel,peso,event FROM ({filas.BASE}) base WHERE {' AND '.join(onde)}",valores)}
    itens={}
    for e in c.execute(f"""SELECT d.code,d.version,d.event->>'action' acao,d.event->>'role' papel,d.event->>'state' estado,d.event->>'source' origem,{filas.DAY}::text dia,extract(epoch FROM (d.event->>'utc')::timestamptz)::float8 t FROM demand_events d WHERE d.code=ANY(%s) ORDER BY d.code,d.version""",(list(base),)):
        itens.setdefault(e['code'],[]).append(e)
    for k,v in itens.items():v[-1].update(regras=base[k]['event']['content']['regras'],dependencias=base[k]['event']['content']['dependencias'])
    defeitos=c.execute(f"SELECT x.code,{filas.DEFECT}::text dia FROM defects x").fetchall()
    publicadas={r['code'] for r in c.execute(f"SELECT code FROM ({filas.LAST}) u WHERE event->>'state'=%s",(Z,))}
    falhas={(r['code'],r['version']) for r in c.execute("SELECT code,version FROM jobs WHERE state='falhas'")}
    texto,mais=filas.cut(c,'na-minha-fila',role,filas.chosen(c),can);minhas={r['code'] for r in c.execute(f"SELECT code FROM ({filas.BASE}) base WHERE {texto}",mais)}
    linhas,cartoes=resumo(itens,defeitos,minhas,falhas,publicadas,de,ate);setores=[]
    for nome in SETORES:
        todas=sorted((r for r in linhas if r['setor']==nome),key=lambda r:(base[r['code']]['peso'],r['t'],r['code']));paginas=max(1,-(-len(todas)//PAGINA))
        if args.get('setor',nome)!=nome:continue
        n=min(pagina if args.get('setor') else 1,paginas);rows=[base[r['code']] for r in todas[(n-1)*PAGINA:n*PAGINA]];filas.warnings(c,rows)
        setores.append(dict(nome=nome,total=len(todas),pagina=n,paginas=paginas,itens=[dict(id=r['code'],versao=r['version'],problema=r['problema'],estado=r['estado'],prioridade=r['prioridade'],responsavel=people.label(project,r['responsavel']),desde=r['desde'],avisos=r['avisos']) for r in rows]))
    if args.get('setor'):return dict(setores=setores)
    return dict(total=len(linhas),cartoes=cartoes,setores=setores,responsaveis=filas.owners(c,project))


TRABALHOS="""SELECT id,code,version,state,specialty,attempts,emergency,(COALESCE(result->'duracao_ms',audit->-1->'duracao_ms'))::text::float8 AS duracao,octet_length((result->'saida')::text) AS bytes,
    ARRAY(SELECT left(entry->>'erro',300) FROM jsonb_array_elements(audit) entry WHERE entry->>'erro' IS NOT NULL LIMIT 5) AS erros,code||' '||specialty||' '||state texto FROM jobs"""
def execucoes(c,args):
    """Trabalhos dos agentes, do mais novo ao mais antigo."""
    p=listas.Pedido(args,dict(recentes='id'),dict(state=None,specialty=None),'-recentes')
    out=listas.consulta(c,p,TRABALHOS,[],'id',dict(recentes='id'),('texto',),[(k+'=%s',[v]) for k,v in p.filters.items()])
    for r in out['itens']:r.pop('texto')
    return dict(out,opcoes={k:[r['v'] for r in c.execute(f'SELECT DISTINCT {k} v FROM jobs ORDER BY v LIMIT 100')] for k in ('state','specialty')})
