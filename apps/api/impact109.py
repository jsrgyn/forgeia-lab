"""Etapa 109 · impacto de mudança de campo. Lê metamodelo, esquema, código, SQL, Helps e layouts como texto; nada é executado e nenhum ERP é acessado.
Cada consumidor traz o caminho e a evidência. O que não dá para provar aparece como provável ou desconhecido."""
import json,re
import evo,graph108 as graph
from catalog import digest,require

AREA='Impacto no ERP';FORMS={'metamodelo':'entidade','esquema':'tabela','consulta SQL':'consulta SQL','código':'função','Help':'Help','relatório':'relatório','exportação':'integração','API':'endpoint','tela':'tela','teste':'teste','manual':'manual'}
CHANGES=['tamanho','tipo','renomear','remover'];LAYERS=['configuração','extensão','código específico'];KEY_BYTES=3072;TYPE=re.compile(r'[A-Za-z]+(?:\(\d+(?:,\d+)?\))?')
slug=lambda t:re.sub(r'[^a-z0-9._-]+','-',str(t).casefold()).strip('-')[:70];ident=lambda s,k,n:f'erp-{slug(s)}.{k}.{slug(n)}'


# ---------- Leitura dos artefatos ----------
def schema(t):
    """Subconjunto de DDL do MySQL: colunas, chaves, índices e referências."""
    t=re.sub(r'--[^\n]*|/\*.*?\*/','',t,flags=re.S);T={}
    for m in re.finditer(r'CREATE\s+TABLE\s+`?(\w+)`?\s*\((.*?)\)\s*(?:ENGINE[^;]*)?;',t,re.S|re.I):
        cols,idx,refs={},{},[]
        for p in re.split(r',(?![^()]*\))',m[2]):
            p=' '.join(p.split());k=re.match(r'(?:(PRIMARY) KEY|(?:UNIQUE )?(?:KEY|INDEX) `?(\w+)`?) ?\(([^)]*(?:\(\d+\))?[^)]*)\)',p,re.I);f=re.search(r'FOREIGN KEY ?\(`?(\w+)`?\) REFERENCES `?(\w+)`? ?\(`?(\w+)`?\)',p,re.I)
            if f:refs.append(f.groups())
            elif k:idx[k[2] or 'PRIMARY']=re.findall(r'`?(\w+)`?(?:\((\d+)\))?',k[3])
            elif (c:=re.match(r'`?(\w+)`? ([A-Za-z]+)(?:\((\d+)(?:,\d+)?\))?',p)):
                cols[c[1].casefold()]=dict(type=c[2].upper(),width=int(c[3]) if c[3] else None)
                if re.search('PRIMARY KEY',p,re.I):idx['PRIMARY']=[(c[1],'')]
        T[m[1].casefold()]=dict(cols=cols,idx=idx,refs=refs)
    require(T,422,'Nenhum CREATE TABLE reconhecido');return T
def fixed(t,field):
    """Limite escrito junto do campo, como nome(120), nome[120], CHAR(120) ou "até 120 caracteres"."""
    m=re.search(rf'\b{re.escape(field)}\b[^\n;]{{0,40}}?(?:\((\d+)\)|\[:?(\d+)\]|até (\d+) caracteres|tamanho[ :=]+(\d+))',t,re.I);return int(next(g for g in m.groups() if g)) if m else None
def mention(text,table,field):
    """Observada: cita tabela e campo. Inferida: só o campo, ou a tabela com SELECT *. Montagem dinâmica fica sem prova."""
    has=lambda w:re.search(rf'(?<![\w]){re.escape(w)}(?![\w])',text,re.I)
    if has(table) and has(field):return 'observada',1,next((l.strip()[:160] for l in text.splitlines() if re.search(rf'\b{re.escape(field)}\b',l,re.I)),'')
    if has(table) and re.search(r'select\s+(?:\w+\.)?\*',text,re.I):return 'inferida',.7,'SELECT * inclui o campo sem citá-lo'
    if len(field)>3 and has(field):return 'inferida',.4,'Cita o campo sem citar a tabela'
def dynamic(t):return bool(re.search(r"(?i)\b(execute immediate|prepare\s+\w+\s+from)\b|(?:select|update|from)\b[^\n;]*['\"]\s*(?:\+|\|\||%|\.format)|f['\"][^'\"]*(?:select|from)\b[^'\"]*\{",t))
def system(x,name):return x.get('sistema',slug(name))
def register(x):
    """Guarda o artefato como texto. Uma mudança de conteúdo cria revisão e exige nova análise."""
    x.role('Engenharia','Produto','QA');s=slug(x.text('system',40,3));k=x.pick('form',list(FORMS));n=x.text('name',100,2);t=x.text('text',40000,5);i=digest([s,k,n])[:20];old=x.items('artefato').get(i)
    if k=='esquema':schema(t)
    if k=='metamodelo':
        try:d=json.loads(t);assert isinstance(d['entidades'],list) and all(isinstance(e['nome'],str) and isinstance(e['atributos'],list) for e in d['entidades'])
        except (ValueError,KeyError,TypeError,AssertionError):require(False,422,'Metamodelo em JSON com entidades, nome e atributos')
    require(not old or old['hash']!=digest(t),409,'Conteúdo igual ao registrado');x.save('artefato',dict(id=i,system=s,form=k,name=n,text=t,hash=digest(t),layer=x.pick('layer',LAYERS,'código específico'),depends=x.many('depends'),revision=(old or {}).get('revision',0)+1),'registrar artefato')
    if s not in x.items('sistema'):x.save('sistema',dict(id=s,name=x.text('system',40)),'cadastrar sistema')
    return dict(id=i)
def artifacts(x,s):return sorted((a for a in x.items('artefato',AREA).values() if a['system']==s),key=lambda a:(a['form'],a['name']))
def build(x,s):
    """Monta nós e relações do sistema e entrega ao grafo da 108, que atualiza só o que mudou."""
    A=artifacts(x,s);N,E={},[];T={};add=lambda k,n,name,**o:N.setdefault(ident(s,k,n),dict(id=ident(s,k,n),kind=o.pop('kind'),name=name,**o))['id'];rel=lambda a,r,b,ev,how='observada',c=1:E.append({'from':a,'rel':r,'to':b,'how':how,'confidence':c,'evidence':ev})
    for a in A:
        if a['form']=='esquema':T.update(schema(a['text']))
    for t,d in T.items():
        i=add('tab',t,t,kind='tabela')
        for c,v in d['cols'].items():rel(add('campo',t+'.'+c,t+'.'+c,kind='campo',width=v['width'],note=v['type']),'pertence a',i,f"{c} {v['type']}"+(f"({v['width']})" if v['width'] else ''))
        for n,C in d['idx'].items():
            j=add('idx',t+'.'+n,f'{t} · {n}',kind='índice')
            for c,_ in C:
                if c.casefold() in d['cols']:rel(j,'usa',ident(s,'campo',t+'.'+c),'Índice do esquema')
    for t,d in T.items():
        for c,o,oc in d['refs']:
            if o.casefold() in T and oc.casefold() in T[o.casefold()]['cols'] and c.casefold() in d['cols']:rel(ident(s,'campo',t+'.'+c),'referencia',ident(s,'campo',o+'.'+oc),'Chave estrangeira')
    for a in A:
        if a['form']=='metamodelo':
            for e in json.loads(a['text'])['entidades']:
                i=add('ent',e['nome'],e['nome'],kind='entidade');t=str(e.get('tabela') or e['nome']).casefold()
                if t in T:rel(i,'representa',ident(s,'tab',t),'Metamodelo')
                for f in e['atributos']:
                    c=ident(s,'campo',f"{t}.{f.get('coluna') or f['nome']}")
                    if c in N:rel(add('atr',e['nome']+'.'+f['nome'],e['nome']+'.'+f['nome'],kind='domínio',note=str(f.get('dominio',''))),'representa',c,'Atributo do metamodelo')
        elif a['form']!='esquema':
            i=add('art',a['form']+'.'+a['name'],a['name'],kind=FORMS[a['form']]);W={}
            for t,d in T.items():
                for c in d['cols']:
                    m=mention(a['text'],t,c)
                    if m:W[t+'.'+c]=m
            sure={k.split('.')[1] for k,m in W.items() if m[0]=='observada'}
            for k,(h,c,ev) in W.items():
                # Campo de mesmo nome em outra tabela não vira hipótese quando já há citação completa.
                if h=='observada' or c>.5 or k.split('.')[1] not in sure:rel(i,'usa',ident(s,'campo',k),ev,h,c)
    names={a['name'].casefold():ident(s,'art',a['form']+'.'+a['name']) for a in A}
    for a in A:
        for d in a['depends']:
            if d.casefold() in names and names[d.casefold()]!=names[a['name'].casefold()]:rel(names[a['name'].casefold()],'usa' if a['form'] not in ('teste','manual') else 'verifica' if a['form']=='teste' else 'documenta',names[d.casefold()],'Dependência declarada no artefato')
    U={digest([e['from'],e['rel'],e['to']]):e for e in E};r=graph.sync(x,'erp:'+s,digest([a['hash'] for a in A])[:12],list(N.values()),list(U.values()));return T,A,r


# ---------- Análise ----------
def advice(a,change,old,new):
    """Preferência: configuração, depois extensão, depois código específico."""
    if a['form']=='Help':return 'Ajustar a configuração do Help'
    if a['form'] in ('teste','manual'):return 'Atualizar junto com a mudança'
    return {'configuração':'Ajustar configuração','extensão':'Ajustar o ponto de extensão','código específico':'Alterar código só se não houver configuração ou extensão'}[a['layer']]
def analyse(x,s,table,field,change,new):
    # O caminho todo provado prevalece sobre um atalho apenas inferido.
    T,A,_=build(x,s);table,field=table.casefold(),field.casefold();require(table in T and field in T[table]['cols'],404,'Campo inexistente no esquema registrado');col=T[table]['cols'][field];old=col['width'];start=ident(s,'campo',f'{table}.{field}');N,S=graph.walk(x,start,'entra',8);S.update(graph.walk(x,start,'entra',8,observed=True)[1]);by={ident(s,'art',a['form']+'.'+a['name']):a for a in A};out=[];gaps=[]
    for i,p in S.items():
        if not p:continue
        a=by.get(i);n=N[i];sure=all(e['how']=='observada' for e in p);w=a and change=='tamanho' and fixed(a['text'],field);why=''
        if w and new.isdigit():why=f'Limite fixo de {w}: corta valores acima disso' if w<int(new) else f'Limite de {w} comporta o novo tamanho'
        out.append(dict(consumidor=n['name'],tipo=a['form'] if a else n['kind_'],alcance='direto' if len(p)==1 else 'indireto',impacto='confirmado' if sure else 'provável',caminho=' ← '.join([N[start]['name'],*[N[e['from']]['name'] for e in p]]),evidencia=p[-1]['evidence'] or p[-1]['origin'],efeito=why or {'renomear':'Referência deixa de existir','remover':'Referência deixa de existir','tipo':'Conferir conversão'}.get(change,'Conferir exibição e validação'),acao=advice(a,change,old,new) if a else 'Conferir no banco',revisao=n['revision']))
    seen={i for i in S}
    for i,a in by.items():
        if a['form'] in ('esquema','metamodelo') or i in seen:continue
        if dynamic(a['text']):gaps.append(dict(ponto=a['name'],motivo='SQL montado em execução: não dá para provar quais campos usa'))
        for d in a['depends']:
            if d.casefold() not in {k['name'].casefold() for k in A}:gaps.append(dict(ponto=a['name'],motivo='Depende de artefato não registrado: '+d))
    for i in seen:
        for d in (by[i]['depends'] if i in by else []):
            if d.casefold() not in {k['name'].casefold() for k in A}:gaps.append(dict(ponto=by[i]['name'],motivo='Depende de artefato não registrado: '+d))
    forms={o['tipo'] for o in out}
    for f in ('teste','manual'):
        if f not in forms:gaps.append(dict(ponto=f'{table}.{field}',motivo=f'Nenhum {f} ligado a este campo'))
    if change=='tamanho' and new.isdigit():
        for n,C in T[table]['idx'].items():
            if field in [c.casefold() for c,_ in C]:
                b=sum(4*(int(p) if p else int(new) if c.casefold()==field else T[table]['cols'].get(c.casefold(),{}).get('width') or 2) for c,p in C)
                if b>KEY_BYTES:gaps.append(dict(ponto=n,motivo=f'Índice teria até {b} bytes em utf8mb4; o limite do InnoDB com DYNAMIC é {KEY_BYTES}'))
    return col,sorted(out,key=lambda o:(o['impacto']!='confirmado',o['alcance']!='direto',o['tipo'],o['consumidor'])),gaps
def sketch(table,field,change,col,new):
    """Texto para revisão humana. O módulo não abre conexão nem executa."""
    was=col['type']+(f"({col['width']})" if col['width'] else '');now=f"{col['type']}({new})" if change=='tamanho' else new
    if change in ('tamanho','tipo'):
        grow=change=='tamanho' and int(new)>=(col['width'] or 0);check=f"SELECT COUNT(*) FROM {table} WHERE CHAR_LENGTH({field}) > {col['width'] if grow else new};" if change=='tamanho' else f'-- Conferir amostra de conversão de {was} para {new}'
        return dict(antes=['Cópia recuperável conferida','Homologação com volume parecido',*([] if grow else ['Zero linhas acima do novo limite: '+check])],aplicar=f'ALTER TABLE {table} MODIFY {field} {now};',retorno=f'ALTER TABLE {table} MODIFY {field} {was};',cuidado_no_retorno='Voltar corta dados novos. Antes, exigir zero em: '+check if grow else 'Voltar não recupera texto já cortado; usar a cópia',atencao='MODIFY precisa repetir NOT NULL, DEFAULT, charset e comentário atuais da coluna')
    if change=='renomear':return dict(antes=['Listar consumidores confirmados'],aplicar=f'ALTER TABLE {table} RENAME COLUMN {field} TO {new};',retorno=f'ALTER TABLE {table} RENAME COLUMN {new} TO {field};',cuidado_no_retorno='Publicar aplicação e banco na mesma janela',atencao='RENAME COLUMN exige MySQL 8.0; na 5.7 use CHANGE com a definição completa')
    return dict(antes=['Provar ausência de uso por um ciclo completo','Cópia da coluna'],aplicar=f'ALTER TABLE {table} DROP COLUMN {field};',retorno='Recriar a coluna e recuperar os valores da cópia',cuidado_no_retorno='Sem cópia não há retorno',atencao='Remoção é irreversível sem cópia')
def propose(x):
    x.check('Editar');s=system(x,x.text('system',40))['id'];t,f=x.text('table',64),x.text('field',64);c=x.pick('change',CHANGES);new=str(x.args.get('new') or '').strip();require(re.fullmatch(r'\w+',t) and re.fullmatch(r'\w+',f),422,'Tabela e campo com letras, números e sublinhado')
    require(c=='remover' or (new.isdigit() and 0<int(new)<=65535 if c=='tamanho' else TYPE.fullmatch(new) if c=='tipo' else re.fullmatch(r'\w{1,64}',new)),422,'Valor novo inválido para esta mudança');col,L,G=analyse(x,s,t,f,c,new)
    p=x.save('plano',dict(system=s,table=t.casefold(),field=f.casefold(),change=c,new=new,reason=x.text('reason',400,5),impacts=L,gaps=G,accepted={},sql=sketch(t.casefold(),f.casefold(),c,col,new),tests=[f"Testar {o['consumidor']} com valor no limite novo e no antigo" for o in L if o['tipo'] in FORMS and o['tipo'] not in ('teste','manual')],docs=[o['consumidor'] for o in L if o['tipo'] in ('manual','Help')],base=digest([a['hash'] for a in artifacts(x,s)]),state='Em revisão'),'propor mudança');return brief(p)
def brief(p):return dict(plano=p['id'],situacao=p['state'],confirmados=sum(o['impacto']=='confirmado' for o in p['impacts']),provaveis=sum(o['impacto']=='provável' for o in p['impacts']),desconhecidos=len(p['gaps']),impactos=p['impacts'],pontos_sem_prova=p['gaps'] or 'nenhum')
def compare(x):
    """Confere com o gabarito. A falta de um consumidor esperado é o dado mais importante."""
    p=x.get('plano',x.text('id',20));W={w.casefold():w for w in x.many('expected',limit=100)};require(W,422,'Informe os consumidores esperados');H={o['consumidor'].casefold():o['consumidor'] for o in p['impacts'] if o['tipo'] in FORMS};lost=[W[k] for k in W if k not in H];x.save('conferencia',dict(plan=p['id'],missing=lost,total=len(W)),'conferir com gabarito');return dict(encontrados=f'{len(W)-len(lost)}/{len(W)}',ausentes=lost or 'nenhum',alem_do_gabarito=[H[k] for k in H if k not in W] or 'nenhum')
def accept(x):
    """Cada ponto sem prova precisa de uma pessoa que o investigue e registre o que achou."""
    x.role('Engenharia','QA');p=x.get('plano',x.text('id',20));require(p['state']=='Em revisão',409);x.independent(p);require(p['gaps'],409,'Não há ponto sem prova');n=int(x.pick('gap',[str(i) for i in range(1,len(p['gaps'])+1)]+list(range(1,len(p['gaps'])+1))));x.save('plano',dict(p,accepted={**p['accepted'],str(n):dict(by=x.actor,note=x.text('note',400,10))}),'investigar ponto sem prova')
def decide(x):
    x.role('Engenharia');p=x.get('plano',x.text('id',20));x.independent(p);require(p['state']=='Em revisão',409,'Plano já decidido');ok=x.pick('result',['liberar','devolver'])=='liberar'
    if ok:
        require(p['base']==digest([a['hash'] for a in artifacts(x,p['system'])]),409,'Os artefatos mudaram depois da análise. Refaça a proposta');left=[str(n) for n in range(1,len(p['gaps'])+1) if str(n) not in p['accepted']];require(not left,409,'Investigue os pontos sem prova antes de liberar: '+', '.join(left))
        last=next((c for c in reversed(list(x.items('conferencia').values())) if c['plan']==p['id']),None);require(not last or not last['missing'],409,'O gabarito aponta dependência ausente: '+', '.join(last['missing'] if last else []))
    x.save('plano',dict(p,state='Liberado para implementação' if ok else 'Devolvido',decided=x.actor,note=x.text('note',400,5)),'decidir plano')


def view(x):
    F=evo.field;S=[dict(id=s['id'],name=s['name']) for s in x.items('sistema').values()];team=x.job in ('Engenharia','Produto','QA');cards=[]
    for p in sorted(x.items('plano').values(),key=lambda p:p['created'],reverse=True)[:500]:
        f=[]
        if p['state']=='Em revisão':
            if team:f.append(evo.form('compare','Conferir com gabarito',F('expected','Consumidores esperados, separados por vírgula','textarea'),extra=dict(id=p['id'])))
            if p['author']!=x.actor and x.job in ('Engenharia','QA') and p['gaps']:f.append(evo.form('accept','Registrar investigação',F('gap','Ponto','text',[dict(id=str(n),name=f"{n}. {g['ponto']}: {g['motivo'][:70]}") for n,g in enumerate(p['gaps'],1) if str(n) not in p['accepted']]),F('note','O que foi conferido','textarea'),extra=dict(id=p['id'])))
            if p['author']!=x.actor and x.job=='Engenharia':f.append(evo.form('decide','Decidir plano',F('result','Decisão','text',['liberar','devolver']),F('note','Motivo'),extra=dict(id=p['id'])))
        q=p['sql'];cards.append(evo.card(f"{p['table']}.{p['field']} · {p['change']} {p['new']}",p['reason'],f"Proposta por {p['author']}",*[f"Sem prova {n}: {g['ponto']}. {g['motivo']}"+(' · investigado' if str(n) in p['accepted'] else '') for n,g in enumerate(p['gaps'],1)],'Testes: '+('; '.join(p['tests']) or 'nenhum consumidor a testar'),'Documentos: '+(', '.join(p['docs']) or 'nenhum ligado'),badge=p['state'],key=p['id'],code='\n'.join(['-- Texto para revisão. O módulo não executa.',*['-- Antes: '+a for a in q['antes']],q['aplicar'],'-- '+q['atencao'],'-- Retorno: '+q['retorno'],'-- '+q['cuidado_no_retorno']]),table=evo.table(['Consumidor','Tipo','Alcance','Impacto','Caminho','Evidência','Efeito','Ação'],[[o[k] for k in ('consumidor','tipo','alcance','impacto','caminho','evidencia','efeito','acao')] for o in p['impacts']],'Consumidores'),forms=f))
    return dict(title=AREA,intro='A análise lê textos registrados. Não executa consultas e não se conecta ao ERP.',sections=[
        evo.section('Planos',cards=cards,forms=[evo.form('propose','Analisar mudança de campo',F('system','Sistema','text',S),F('table','Tabela'),F('field','Campo'),F('change','Mudança','text',CHANGES),F('new','Valor novo',optional=True),F('reason','Motivo'))]),
        evo.section('Artefatos',open=False,table=evo.table(['Sistema','Tipo','Nome','Camada','Revisão','Depende de'],[[a['system'],a['form'],a['name'],a['layer'],a['revision'],', '.join(a['depends'])] for a in x.items('artefato').values()]),forms=[evo.form('register','Registrar artefato',F('system','Sistema'),F('form','Tipo','text',list(FORMS)),F('name','Nome'),F('layer','Camada','text',LAYERS,'código específico'),F('depends','Depende de, separado por vírgula',optional=True),F('text','Conteúdo','textarea',rows=8))] if team else [])])


OPS={k:globals()[k] for k in ('register','propose','compare','accept','decide')}
READS=()
