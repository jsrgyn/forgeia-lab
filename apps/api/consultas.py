"""Consultas a banco de um sistema externo: o que pode ser lido, por visão montada aqui, por consulta aprovada com parâmetros ou por consulta escrita pelo agente."""
import json,re
import access,ambiente,banco,cofre,evo,sistemas as si
from catalog import require

TIPO={'inteiro':'integer','decimal':'number','texto':'string','data':'string','booleano':'boolean'}
NOME=re.compile('[A-Za-z][A-Za-z0-9_]{1,59}')
ESPERA='Espera a aprovação de outra pessoa.'


# ---------- O que pode ser lido ----------
def _banco(x):x.check('Autorizar ferramenta');s=si.pega(x);require(s['tipo']==si.BANCO,409,'Só banco tem tabelas');return s
def tabelas(x):
    """Uma tabela por linha: esquema.tabela: coluna, coluna. O que não estiver aqui não existe para o agente."""
    s=_banco(x);require(s['mapa'],409,'Confira a conta e as tabelas antes');M={(m['esquema'],m['tabela']):m['colunas'] for m in s['mapa']};T={}
    for line in filter(None,(l.strip() for l in x.text('tabelas',8000,3).splitlines())):
        p=re.fullmatch(r'([A-Za-z_]\w*)\.([A-Za-z_]\w*)\s*:\s*(.+)',line);require(p,422,'Escreva uma tabela por linha, como public.clientes: id, nome');have=M.get((p[1],p[2]));require(have,422,f'A conta não lê {p[1]}.{p[2]}');C=list(dict.fromkeys(si.lista(p[3])));bad=[c for c in C if c not in have or not banco.NOME.fullmatch(c)];require(not bad,422,f"Coluna que não existe em {p[2]}: {', '.join(bad)[:200]}. Não use *: escolha cada uma")
        a=p[2] if p[2] not in T else p[1]+'_'+p[2];require(a not in T,422,f'Tabela repetida: {a}');T[a]=dict(esquema=p[1],tabela=p[2],colunas=C)
    require(0<len(T)<=40,422,'Libere de 1 a 40 tabelas');ops={}
    for n,o in s['ops'].items():
        bad=problemas(o,T) if not o.get('livre') else [];new=o.get('livre') and o['original']!=T
        ops[n]=dict(o,liberada=False,revisar='As tabelas liberadas mudaram. Escreva a consulta de novo.') if bad else com_impressao(dict(o,original=T,liberada=False)) if new else o
    si.anota(x,s,'liberar tabelas',tabelas=T,ops=ops);return dict(situacao=f'{len(T)} tabela(s) podem ser lidas')
def com_impressao(o):return dict(o,hash=si.contrato(o))
def problemas(o,T):
    if v:=o.get('visao'):
        t=T.get(v['tabela']);return [] if t and {*v['colunas'],*v['filtros'],*filter(None,[v['ordem']])}<=set(t['colunas']) else ['A visão usa tabela ou coluna que não foi liberada']
    return banco.confere(o['sql'],T)
def _linhas(x):n=int(x.args.get('linhas') or 50);require(1<=n<=banco.LINHAS,422,f'Linhas: de 1 a {banco.LINHAS}');return n
def _nome(x,s):n=x.text('operacao',60,2);require(NOME.fullmatch(n) and not (s['ops'].get(n) or {}).get('livre'),422,'Nome da consulta: letras, números e _, começando por letra');return n
def poe(x,s,o,acao):require(len(s['ops'])<50 or o['nome'] in s['ops'],409,'O sistema já tem 50 operações');require(not (P:=problemas(o,s['tabelas'])),422,'; '.join(P));si.anota(x,s,acao,ops={**s['ops'],o['nome']:o})
def visao(x):
    s=_banco(x);t=s['tabelas'].get(x.text('tabela',130));require(t,422,'Escolha uma tabela liberada');C=si.lista(x.args.get('colunas')) or t['colunas'];W=si.lista(x.args.get('filtros'));n=_linhas(x);v=dict(tabela=x.args['tabela'],colunas=C,filtros=W,ordem=str(x.args.get('ordem') or '').strip(),linhas=n);require(len(W)<=12,422,'Use até 12 filtros')
    e=dict(type='object',properties={**{c:dict(type='string',maxLength=200) for c in W},'linhas':dict(type='integer',minimum=1,maximum=n)},additionalProperties=False);poe(x,s,si.op(_nome(x,s),x.text('rotulo',120,3),e,True,visao=v),'criar visão');return dict(situacao='Visão criada e desligada. Libere para os agentes')
def consulta(x):
    s=_banco(x);sql=x.text('sql',8000,8);import sqltext85;P=sqltext85.params(sql);T={}
    for line in filter(None,(l.strip() for l in str(x.args.get('parametros') or '').splitlines())):
        p=re.fullmatch(r'(\w+)\s*:\s*('+'|'.join(TIPO)+')',line);require(p,422,'Parâmetros: um por linha, como cidade: texto. Tipos: '+', '.join(TIPO));T[p[1]]=p[2]
    require(set(T)==set(P),422,'Declare o tipo de cada parâmetro: '+(', '.join(sorted(set(T)^set(P)))));n=_linhas(x)
    e=dict(type='object',properties={k:dict(type=TIPO[v],**({'maxLength':200} if TIPO[v]=='string' else {})) for k,v in T.items()},required=list(T),additionalProperties=False);poe(x,s,dict(si.op(_nome(x,s),x.text('rotulo',120,3),e,True,sql=sql,tipos=T,linhas=n),revisar=ESPERA,autor=x.actor),'escrever consulta');return dict(situacao='Consulta gravada. Outra pessoa precisa aprovar')
def aprovar(x):
    """Outra pessoa lê o texto da consulta. A aprovação vale para este texto."""
    x.check('Editar');s=si.pega(x);o=si._op(x,s);require(o.get('revisar')==ESPERA,409,'Esta consulta não espera aprovação');alone=access.people.alone(x.c);require(alone or not (why:=access.sem_revisao(x.project,x.actor,o['autor'],'escreveu a consulta não aprova')),403,'' if alone else why);r=x.pick('resultado',['aprovar','recusar'])
    si.anota(x,s,r+' consulta'+(' sem segunda pessoa' if alone else ''),ops={**s['ops'],o['nome']:dict(o,revisar='' if r=='aprovar' else 'A consulta foi recusada: '+x.text('motivo',300,3),aprovou=x.actor,parecer=x.text('motivo',300,3))});return dict(situacao='Aprovada. Libere para os agentes' if r=='aprovar' else 'Recusada')
def livre(x):
    s=_banco(x);require(s['tabelas'],409,'Libere as tabelas antes');n=_linhas(x);e=dict(type='object',properties=dict(sql=dict(type='string',minLength=8,maxLength=4000)),required=['sql'],additionalProperties=False);o=com_impressao(dict(si.op('consultar','Consulta escrita pelo agente',e,True,linhas=n,livre=True,original=s['tabelas']),pessoa=True));si.anota(x,s,'permitir consulta do agente',ops={**s['ops'],'consultar':o});return dict(situacao='Criada e desligada. Cada consulta vai esperar uma pessoa, a não ser que você dispense ao liberar')


# ---------- Execução ----------
def pedido(s,o,a):
    import ferramentas as fe
    base=dict(segundos=banco.SEGUNDOS)
    if o.get('livre'):
        if P:=banco.confere(a['sql'],s['tabelas']):raise fe.Negada('A consulta não pode ser feita. '+'; '.join(P[:4])+'.','Consulta fora do permitido','argumentos')
        import sqltext85
        if sqltext85.params(a['sql']):raise fe.Negada('Escreva os valores na própria consulta, sem parâmetro.','','argumentos')
        return dict(base,sql=banco.tipada(a['sql'],{}),valores={},tabelas=s['tabelas'],linhas=o['linhas'])
    try:
        if o.get('visao'):q,v,n=banco.visao(o['visao'],a)
        else:q,v,n=banco.tipada(o['sql'],o['tipos']),{k:a[k] for k in o['tipos']},o['linhas']
    except banco.Recusa as e:raise fe.Negada(str(e)+'.') from None
    return dict(base,sql=q,valores=v,tabelas=s['tabelas'],linhas=n)
def corre(x,s,o,p,quem,mostra):
    """Devolve o que roda fora da transação: serviço de saída, ou a base de ensaio na simulação."""
    if si.exemplo(s):
        def sim():
            from fastapi import HTTPException
            import databases48
            si.ensaiado(s)
            try:
                with databases48.connection(databases48.Profile(alias='ensaio',sector='x',default=False,agents=[],**databases48.template('PostgreSQL'))) as db:return banco.roda(db,p),200,0
            except banco.Recusa as e:raise si.Falha(str(e)+'.','Recusado') from None
            except HTTPException:raise si.Falha('O banco não respondeu.','Fora do ar') from None
        return sim
    par=si.bilhete(x,s,o,mostra,quem,caminho='/'+s['acesso']['banco'],metodo='POST',corpo=json.dumps(p,ensure_ascii=False),segundos=banco.SEGUNDOS+12)
    def go():_,raw=si.fora(par,False);return json.loads(raw),200,len(raw)
    return go
def prepara(x,s,o,a,quem):return corre(x,s,o,pedido(s,o,a),quem,a)
def conferir(x,s):
    """Prova certificado, conta só leitura e transação, e traz o mapa do que a conta alcança."""
    P,W,go=x.project,x.actor,corre(x,s,dict(nome='conferir'),dict(mapa=True,linhas=1,segundos=10),dict(classe='Pública'),'conferência da conta')
    def roda():
        v=None;frase=''
        try:v=go()[0]
        except si.Falha as e:frase=str(e)
        def grava(y):
            h=si.todos(y)[s['id']];si.uso(y,s,dict(nome='conferir',le=True),{},'Feita' if v else 'Falhou',http=0,bytes=0,ms=0,teste=True)
            if h['versao']==s['versao']:si.anota(y,h,'conferir sistema',**(dict(mapa=v['mapa'],conferido=dict(em=evo.now(),por=W),falha='') if v else dict(conferido=None,falha=frase)))
        evo.within(P,W,si.AREA,grava);return dict(_mostrar=dict(situacao='A conta só lê e a conexão é segura' if v else 'Não passou',**(dict(tabelas=len(v['mapa'])) if v else dict(motivo=frase))))
    x.after.append(roda);return {}
def formularios(s,eid,x):
    F=evo.field;T=[dict(id=k,name=k) for k in s['tabelas']];out=[];linhas=F('linhas','Máximo de linhas','number',value=50,min=1,max=banco.LINHAS)
    if s['mapa']:out.append(evo.form('tabelas','Escolher tabelas e colunas',F('tabelas','Tabelas e colunas que podem ser lidas','textarea',rows=6,value='\n'.join(f"{t['esquema']}.{t['tabela']}: {', '.join(t['colunas'])}" for t in (s['tabelas'].values() or s['mapa'][:30])),help='Uma tabela por linha. Apague o que o agente não deve ver, coluna por coluna.'),extra=eid))
    if T:
        out+=[evo.form('visao','Criar visão',F('operacao','Nome','text',help='Como clientesDaCidade'),F('rotulo','O que ela mostra'),F('tabela','Tabela','text',T),F('colunas','Colunas','text',optional=True,help='Vazio usa todas as liberadas.'),F('filtros','Filtros que o agente pode usar','text',optional=True,help='Colunas, separadas por vírgula.'),F('ordem','Ordenar por','text',optional=True),linhas,extra=eid),
            evo.form('consulta','Escrever consulta com parâmetros',F('operacao','Nome'),F('rotulo','O que ela mostra'),F('sql','Consulta','textarea',help='Um SELECT sobre as tabelas liberadas, sem o esquema. Parâmetro com dois-pontos, como :cidade.'),F('parametros','Parâmetros','textarea',optional=True,rows=2,help='Um por linha, como cidade: texto. Tipos: '+', '.join(TIPO)+'.'),linhas,extra=eid),
            evo.form('livre','Permitir consulta escrita pelo agente',linhas,extra=eid)]
    return out
def decisao(x,s,eid):
    """Formulário de quem aprova. A pessoa pode não ter como mudar o cadastro."""
    F=evo.field
    W=[dict(id=o['nome'],name=o['nome']+' · '+o['rotulo']) for o in s['ops'].values() if o.get('revisar')==ESPERA and (access.people.alone(x.c) or not access.sem_revisao(x.project,x.actor,o['autor'],''))]
    return [evo.form('aprovar_consulta','Decidir sobre consulta',F('operacao','Consulta','text',W),F('resultado','Decisão','text',['aprovar','recusar'],'aprovar'),F('motivo','O que você conferiu'),extra=eid)] if W else []
