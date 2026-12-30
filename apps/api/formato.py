"""Arquivo de equipe, versão 1. Uma lista fechada de campos descreve agentes, tarefas, processo e limites; a mesma lista confere, ordena e escreve.
O arquivo é dado: nada nele é executado, e cada recusa diz a linha e o motivo."""
import json,re
from decimal import Decimal
import evo,listas
from catalog import require

VERSAO=1;TOPO=60000
APELIDO=r'[a-z][a-z0-9-]{1,39}'
VARIAVEL=re.compile(r'\$\{|\$[A-Z_]{2,}|%[A-Z_]{3,}%|\bos\.environ\b|\bprocess\.env\b|<%|\{%')
# Campo → o que aceita. A ordem é a do arquivo exportado.
t=lambda top,**k:dict(tipo='texto',max=top,**k);n=lambda a,b,**k:dict(tipo='numero',de=a,ate=b,**k);sim=dict(tipo='sim');um=lambda *o:dict(tipo='um',opcoes=o);L=lambda top,**k:dict(tipo='lista',max=top,**k);mapa=lambda c,**k:dict(tipo='mapa',campos=c,**k);mapas=lambda c,top,**k:dict(tipo='mapas',campos=c,max=top,**k)
from roster import AUTONOMY,COLORS,FORMATOS,LEVELS
IDIOMAS=('Português (Brasil)','Inglês','Espanhol')
AGENTE=dict(apelido=t(40,forma=APELIDO,exige=True),nome=t(60,exige=True),profissao=t(60),nivel=um(*LEVELS),cor=um(*COLORS),apresentacao=t(200),papel=t(200),objetivo=t(1000),historia=t(3000),persona=t(120),especialidades=L(6),
    responsabilidades=t(1000),instrucoes=t(6000),limites=t(1000),conexao=t(120),modelo=t(160),temperatura=n(0,2,decimal=True),saida=n(100,64000),voltas=n(1,100),minutos=n(1,600),pedidos_minuto=n(1,600),gasto=n(0,10**5,decimal=True),
    ferramentas=L(20),habilidades=L(20),conhecimento=L(10),documentos=L(10),memoria=sim,idioma=um(*IDIOMAS),formato_data=um(*FORMATOS),delega=sim,verboso=sim,autonomia=um(*AUTONOMY),aprovacoes=L(20))
TIPOS=('texto','markdown','json','tabela','arquivo');REGRAS=('contem','nao_contem','minimo_letras','maximo_letras','minimo_itens','preenchido','cita_fonte')
ITEM=dict(texto=t(300,exige=True),confere=um('regra','esquema','agente','pessoa'),regra=um(*REGRAS),valor=dict(tipo='valor'),campo=t(60),agente=t(40,forma=APELIDO))
SAIDA=dict(tipo=um(*TIPOS),campos=mapas(dict(nome=t(40,forma=r'[A-Za-z_]\w{0,39}',exige=True),tipo=um('texto','numero','sim_nao','lista'),descricao=t(200),opcoes=L(14)),20),arquivo=t(80,forma=r'[\w-][\w. -]{0,70}\.(txt|md|json|csv)'),itens=mapas(ITEM,20))
PESSOA=dict(quando=um('antes','durante','depois'),faz=um('aprovar','corrigir','escolher','responder'),pergunta=t(500),opcoes=L(8),funcao=t(40),horas=n(1,720),sem_resposta=um('esperar','avisar','substituto'))
TAREFA=dict(apelido=t(40,forma=APELIDO,exige=True),nome=t(80,exige=True),descricao=t(4000,exige=True),saida=mapa(SAIDA,exige=True),agente=t(40),depende=L(20),contexto=L(20),habilidades=L(5),ferramentas=L(20),ao_mesmo_tempo=sim,tentativas=n(0,10),pessoa=mapa(PESSOA),minutos=n(1,600),gasto=n(0,10**5,decimal=True),se_falhar=um('parar','pessoa','continuar'),persona=t(120),debate=mapa(dict(participantes=mapas(dict(agente=t(40,forma=APELIDO,exige=True),papel=t(500)),8,exige=True),opcoes=L(8),rodadas=n(1,5),criterio=um('todos','maioria'))),dividir=mapa(dict(entrada=t(40,exige=True),partes=n(2,10,exige=True),agentes=L(10))),ao_concluir=mapa(dict(aviso=sim,memoria=sim,ferramenta=t(120))))
ENTRADA=dict(nome=t(40,forma=r'[a-z][a-z0-9_]{0,39}',exige=True),tipo=um('texto','numero','sim_nao','data'),descricao=t(200),exemplo=t(1000),obrigatoria=sim)
EQUIPE=dict(versao=n(1,1,exige=True),nome=t(40,forma=APELIDO,exige=True),titulo=t(80),objetivo=t(1000),processo=um('sequencial','hierarquico'),gerente=t(40,forma=APELIDO),entradas=mapas(ENTRADA,20),memoria=sim,mensagens=sim,limites=mapa(dict(minutos=n(1,1440),gasto=n(0,10**5,decimal=True),tokens=n(1000,10**7),ao_mesmo_tempo=n(1,10),decisoes_gerente=n(1,50),gasto_gerente=n(0,10**5,decimal=True),profundidade=n(1,3))),agentes=mapas(AGENTE,20,exige=True),tarefas=mapas(TAREFA,40))
# Valor que, igual a este, não precisa estar no arquivo.
PADRAO_AGENTE=dict(nivel='Executor',cor='Verde',autonomia='sugerir',memoria=True,delega=False,verboso=False,limites='Sem implantação')
PADRAO_TAREFA=dict(agente='gerente',ao_mesmo_tempo=False,tentativas=3,se_falhar='parar')
PADRAO_EQUIPE=dict(processo='sequencial',memoria=True,mensagens=False)
PADRAO_LIMITES=dict(minutos=120,gasto=5,tokens=500000,ao_mesmo_tempo=3,decisoes_gerente=20,profundidade=1)


def ler(text):
    """(dado, linhas, comentários). O texto é lido no contêiner isolado, sem rede e sem banco."""
    import tech67
    require(isinstance(text,str) and text.strip(),422,'O arquivo está vazio');require(len(text)<=TOPO,413,'O arquivo passa de 60 mil letras')
    for i,l in enumerate(text.splitlines(),1):
        if evo.SECRET.search(l):recusa([(i,'há um texto com cara de senha ou chave. Use o apelido da conexão')])
        if VARIAVEL.search(l):recusa([(i,'variável de ambiente e trecho de código não são aceitos')])
    require('\t' not in re.sub(r'(?m)(?<=\S).*$','',text),422,'Troque as tabulações do começo da linha por espaços')
    try:r=tech67.sidecar('Equipe',text)
    except OSError:require(False,503,'A leitura de arquivo precisa do serviço de ferramentas técnicas, que está fora do ar')
    if r['erro']:recusa([(r['erro']['linha'],r['erro']['texto'])])
    if not isinstance(r['data'],dict):recusa([(1,'o arquivo precisa começar com campos, como “versao: 1”')])
    return r['data'],r['linhas'],r['comentarios']
def recusa(errors):require(False,422,'O arquivo não foi aceito. '+'; '.join(f'Linha {i}: {t}' for i,t in errors[:8])+(f'; e mais {len(errors)-8}' if len(errors)>8 else '')+'.')
def linha(lines,path):
    """Linha do campo; o que falta é apontado no pai."""
    p=[str(i) for i in path]
    while p and '/'.join(p) not in lines:p.pop()
    return lines.get('/'.join(p),1)


def confere(spec,v,path,err):
    """Valor limpo, ou None. Cada problema entra em `err` com o caminho."""
    k=spec['tipo'];bad=lambda t:err.append((path,t))
    if k=='texto':
        if type(v) in (int,float) and not isinstance(v,bool):v=str(v)
        if not isinstance(v,str):return bad('precisa ser um texto')
        v=v.strip()
        if len(v)>spec['max']:return bad(f"passa de {spec['max']} letras")
        if spec.get('exige') and not v:return bad('não pode ficar vazio')
        if v and spec.get('forma') and not re.fullmatch(spec['forma'],v):return bad('use só letras minúsculas, números e hífen, começando por letra' if spec['forma']==APELIDO else 'está fora do formato aceito')
        if re.search(r'[\x00-\x08\x0b-\x1f\x7f]',v):return bad('tem um caractere que não é aceito')
        return v
    if k=='numero':
        if type(v) not in ((int,float) if spec.get('decimal') else (int,)) or not spec['de']<=v<=spec['ate']:return bad(f"use um número{'' if spec.get('decimal') else ' inteiro'} de {spec['de']} a {spec['ate']}")
        return int(v) if v==int(v) else v
    if k=='sim':return v if type(v) is bool else bad('use true ou false')
    if k=='um':return v if v in spec['opcoes'] else bad('use uma destas opções: '+', '.join(spec['opcoes']))
    if k=='valor':return v if type(v) in (int,float,str) and len(str(v))<=300 else bad('use um texto curto ou um número')
    if k=='lista':
        if isinstance(v,str):v=[v]
        if not isinstance(v,list) or not all(isinstance(i,str) and 0<len(i.strip())<=300 for i in v):return bad('precisa ser uma lista de textos')
        v=list(dict.fromkeys(i.strip() for i in v));return v if len(v)<=spec['max'] else bad(f"aceita até {spec['max']}")
    if k=='mapa':
        if not isinstance(v,dict):return bad('precisa ter campos próprios')
        for f in v:
            if f not in spec['campos']:err.append(((*path,f),f'o campo “{f}” não existe no formato'))
        out={}
        for f,s in spec['campos'].items():
            if v.get(f) is None:
                if s.get('exige'):err.append(((*path,f),f'falta o campo “{f}”'))
                continue
            got=confere(s,v[f],(*path,f),err)
            if got is not None and got!='' and got!=[] and got!={}:out[f]=got
        return out
    if not isinstance(v,list):return bad('precisa ser uma lista')
    if len(v)>spec['max'] or spec.get('exige') and not v:return bad(f"use de 1 a {spec['max']}")
    return [confere(dict(tipo='mapa',campos=spec['campos']),i,(*path,j),err) or {} for j,i in enumerate(v)]
def canonica(d,lines=None):
    """Equipe conferida, sem o que é igual ao padrão. Recusa com linha e motivo."""
    import colaborar
    d=colaborar.completa(d);err=[];q=confere(dict(tipo='mapa',campos=EQUIPE),d,(),err);add=lambda path,t:err.append((path,t))
    if not err:
        names=[a['apelido'] for a in q['agentes']];tasks=[a['apelido'] for a in q.get('tarefas',[])]
        for k,L_ in (('agentes',names),('tarefas',tasks)):
            for i,x in enumerate(L_):
                if x in L_[:i]:add((k,i,'apelido'),f'o apelido {x} está repetido')
        if 'gerente' in names:add(('agentes',names.index('gerente'),'apelido'),'“gerente” é reservado: escolha outro apelido')
        chefe=q.get('gerente')
        if chefe and chefe not in names:add(('gerente',),f'o agente {chefe} não está na equipe')
        if q.get('processo')=='hierarquico' and not chefe:add(('processo',),'no modo hierárquico, diga quem é o gerente')
        given=[e['nome'] for e in q.get('entradas',[])]
        if len(set(given))<len(given):add(('entradas',),'há entrada repetida')
        for i,a in enumerate(q['agentes']):
            if a.get('conexao') and not a.get('modelo'):add(('agentes',i,'conexao'),'diga também o modelo')
        for i,x in enumerate(q.get('tarefas',[])):
            at=lambda *p:('tarefas',i,*p);who=x.get('agente','gerente')
            if who!='gerente' and who not in names:add(at('agente'),f'o agente {who} não está na equipe')
            if who=='gerente' and q.get('processo')!='hierarquico':add(at('agente'),'na sequência, cada tarefa precisa de um agente. “gerente” só vale no modo hierárquico')
            for k in ('depende','contexto'):
                for y in x.get(k,[]):
                    if y not in tasks or y==x['apelido']:add(at(k),f'a tarefa {y} não existe nesta equipe' if y not in tasks else 'uma tarefa não depende dela mesma')
            tarefa(x,at,add,names);colaborar.confere(x,at,add,names,given)
            for nome in re.findall(r'\{([a-z][a-z0-9_]*)\}',x['descricao']):
                if nome not in given:add(at('descricao'),f'a entrada {{{nome}}} não está em “entradas”')
        if not err:
            from graphlib import CycleError,TopologicalSorter
            try:tuple(TopologicalSorter({x['apelido']:[*x.get('depende',[]),*x.get('contexto',[])] for x in q.get('tarefas',[])}).static_order())
            except CycleError as e:add(('tarefas',tasks.index(e.args[1][0])),'as tarefas dependem umas das outras em círculo: '+' → '.join(e.args[1][::-1]))
    if err:recusa(sorted({(linha(lines,p),(f'“{p[-1]}”: ' if p and isinstance(p[-1],str) and p[-1] not in t else '')+t) for p,t in err})) if lines else require(False,422,'; '.join(dict.fromkeys(t[0].upper()+t[1:] for _,t in err[:6])))
    enxuta=lambda d_,padrao:{k:v for k,v in d_.items() if k not in padrao or v!=padrao[k]}
    q=enxuta(q,PADRAO_EQUIPE);q['agentes']=[enxuta(a,PADRAO_AGENTE) for a in q['agentes']]
    if q.get('tarefas'):q['tarefas']=[enxuta(a,PADRAO_TAREFA) for a in q['tarefas']]
    if lim:=enxuta(q.pop('limites',{}),PADRAO_LIMITES):q['limites']=lim
    return {k:q[k] for k in EQUIPE if k in q}
def tarefa(x,at,add,names):
    """Coerência de uma tarefa: tipo de saída, itens e pessoa."""
    s=x['saida'];kind=s.get('tipo','texto');fields=[c['nome'] for c in s.get('campos',[])]
    if not s.get('itens'):add(at('saida'),'diga o que a entrega precisa ter, em “itens”')
    if kind in ('json','tabela') and not fields:add(at('saida','campos'),f'a saída {kind} precisa dos campos')
    if kind not in ('json','tabela') and fields:add(at('saida','campos'),'campos só valem para json e tabela')
    if (kind=='arquivo')!=bool(s.get('arquivo')):add(at('saida','arquivo'),'diga o nome do arquivo' if kind=='arquivo' else 'só a saída do tipo arquivo tem nome de arquivo')
    if len(set(fields))<len(fields):add(at('saida','campos'),'há campo repetido')
    for j,i in enumerate(s.get('itens',[])):
        como=i.get('confere','agente');p=lambda *k:at('saida','itens',j,*k)
        if como=='regra':
            r=i.get('regra')
            if not r:add(p('regra'),'escolha a regra: '+', '.join(REGRAS));continue
            v=i.get('valor')
            if r in ('contem','nao_contem') and not isinstance(v,str) or r in ('minimo_letras','maximo_letras','minimo_itens') and (type(v) is not int or v<1):add(p('valor'),f'a regra {r} precisa de um valor')
            if r=='preenchido' and i.get('campo') not in fields:add(p('campo'),'diga qual campo da saída')
        elif i.get('regra') or i.get('valor') is not None:add(p('regra'),'regra e valor só valem quando “confere” é regra')
        if como=='esquema' and kind not in ('json','tabela'):add(p('confere'),'conferir por esquema pede saída json ou tabela')
        if i.get('agente') and (como!='agente' or i['agente'] not in names):add(p('agente'),'escolha um agente da equipe para conferir')
        if i.get('agente') and i['agente']==x.get('agente'):add(p('agente'),'quem faz não confere')
        if como in ('agente','pessoa') and (why:=vago(i['texto'])):add(p('texto'),why)
    h=x.get('pessoa')
    if h:
        if not h.get('faz') or not h.get('quando'):add(at('pessoa'),'diga quando a pessoa entra e o que ela faz')
        if h.get('faz')=='escolher' and len(h.get('opcoes',[]))<2:add(at('pessoa','opcoes'),'dê ao menos duas opções')
        if h.get('faz') in ('responder','escolher') and not h.get('pergunta'):add(at('pessoa','pergunta'),'escreva a pergunta')
        if h.get('faz') in ('corrigir',) and h.get('quando')=='antes':add(at('pessoa','faz'),'antes de começar não há o que corrigir')
VAGO=re.compile(r'(?i)^\W*(?:(?:um|uma|o|a|os|as|ser|estar|ficar|ter|com|e|muito|bem|bom|boa|bons|boas|ótim[oa]s?|excelentes?|completo?a?s?|clar[oa]s?|adequad[oa]s?|corret[oa]s?|profissional|profissionais|detalhad[oa]s?|qualidade|de|relatório|texto|resultado|resumo|documento|análise|entrega|feit[oa]|escrit[oa]|lista|good|nice|report)\W*)+$')
def vago(text):
    """Critério sem nada que se possa conferir."""
    if len(text.split())<3 or VAGO.match(text):return 'este item não dá para conferir. Diga o que precisa aparecer, por exemplo “cita a fonte de cada número”'
    return ''


# ---------- Escrita ----------
def escalar(v,fundo):
    if isinstance(v,bool):return 'true' if v else 'false'
    # Número pequeno sairia como 1e-06, que a leitura entende como texto.
    if isinstance(v,(int,float)):return format(Decimal(str(v)),'f') if 'e-' in str(v) else str(v)
    if '\n' in v and not re.search(r'[ \t]\n|\n[ \t]*$|[ \t]$|^\s|\t|\x85|\u2028|\u2029',v):return '|-\n'+'\n'.join(' '*fundo+l if l else '' for l in v.split('\n'))
    if re.fullmatch(r"[A-Za-zÀ-ÿ_](?:[\wÀ-ÿ/.() -]*[\wÀ-ÿ/.)])?",v) and len(v)<=120 and v.casefold() not in ('true','false','yes','no','null','on','off','y','n'):return v
    return json.dumps(v,ensure_ascii=False).replace('\x85','\\N').replace('\u2028','\\L').replace('\u2029','\\P')
def escreve(campos,d,fundo=0):
    pad=' '*fundo;out=[]
    for k,s in campos.items():
        if k not in d or d[k] is None or d[k]=='' or d[k]==[] or d[k]=={}:continue
        v=d[k]
        if s['tipo']=='mapa':out+=[f'{pad}{k}:',*escreve(s['campos'],v,fundo+2)]
        elif s['tipo']=='mapas':
            out.append(f'{pad}{k}:')
            for i in v:
                body=escreve(s['campos'],i,fundo+4);out+=[pad+'  - '+body[0].lstrip(' '),*body[1:]]
        elif s['tipo']=='lista':out+=[f'{pad}{k}:',*[f'{pad}  - {escalar(i,fundo+6)}' for i in v]]
        else:out.append(f'{pad}{k}: {escalar(v,fundo+2)}')
    return out
def texto(q):
    """Forma única: a mesma equipe gera sempre o mesmo arquivo."""
    return '\n'.join(escreve(EQUIPE,q))+'\n'


# ---------- Projeto CrewAI ----------
CREW_AGENTE=dict(role='papel',goal='objetivo',backstory='historia',max_iter='voltas',max_rpm='pedidos_minuto',allow_delegation='delega',verbose='verboso')
CREW_TAREFA=dict(description='descricao',agent='agente',max_retries='tentativas',guardrail_max_retries='tentativas')
def apelido(v,usados=()):
    base=re.sub(r'-+','-',re.sub('[^a-z0-9]','-',listas.folded(str(v)))).strip('-')[:34].strip('-') or 'item'
    if not base[0].isalpha():base='x-'+base
    if len(base)<2 or base=='gerente':base+='-1'
    k=base;i=2
    while k in usados:k=f'{base}-{i}';i+=1
    return k
def do_crewai(agentes,tarefas,nome='equipe-importada'):
    """Traduz `agents.yaml` e `tasks.yaml` do CrewAI. Devolve o texto no formato da casa e o que ficou de fora. Nada é executado."""
    A,la,ca=ler(agentes);T,lt,ct=ler(tarefas) if tarefas and tarefas.strip() else ({},{},0);fora=[];nota=lambda arq,l,oque,porque:fora.append(dict(arquivo=arq,linha=l,campo=oque,motivo=porque));ids={};tids={}
    for c,f in ((ca,'agents.yaml'),(ct,'tasks.yaml')):
        if c:nota(f,1,f'{c} comentário(s)','Comentário não faz parte da equipe')
    q=dict(versao=1,nome=apelido(nome),agentes=[],tarefas=[]);inputs=[]
    for k,v in A.items():
        if not isinstance(v,dict):recusa([(linha(la,(k,)),f'“{k}” precisa ter role, goal e backstory')])
        i=ids[k]=apelido(k,ids.values());a=dict(apelido=i,nome=re.sub(r"[^\w .'’-]",' ',k.replace('_',' ')).strip().capitalize()[:60] or 'Agente')
        for f,x in v.items():
            at=linha(la,(k,f));x=x.strip() if isinstance(x,str) else x
            if x is None:continue
            if f in CREW_AGENTE:a[CREW_AGENTE[f]]=x
            elif f=='max_execution_time' and type(x) in (int,float):
                a['minutos']=max(1,min(600,-(-int(x)//60)));
                if x%60:nota('agents.yaml',at,f'{k}.{f}',f'{x} segundos viraram {a["minutos"]} minuto(s), para cima')
            elif f=='llm':nota('agents.yaml',at,f'{k}.llm',f'“{str(x)[:80]}” precisa ser escolhido entre os modelos liberados nesta fábrica')
            elif f=='tools':nota('agents.yaml',at,f'{k}.tools','Ferramenta de código não vem no arquivo. Escolha entre as liberadas: '+', '.join(map(str,x if isinstance(x,list) else [x]))[:200])
            else:nota('agents.yaml',at,f'{k}.{f}','Sem equivalente nesta plataforma')
        q['agentes'].append(a)
    for k,v in T.items():
        if not isinstance(v,dict):recusa([(linha(lt,(k,)),f'“{k}” precisa ter description e expected_output')])
        tids[k]=apelido(k,tids.values())
    for k,v in T.items():
        x=dict(apelido=tids[k],nome=k.replace('_',' ').strip().capitalize()[:80]);s=dict(tipo='texto')
        for f,y in v.items():
            at=linha(lt,(k,f));y=y.strip() if isinstance(y,str) else y
            if y is None:continue
            if f=='agent':
                if y not in ids:recusa([(at,f'a tarefa {k} usa o agente {y}, que não está em agents.yaml')])
                x['agente']=ids[y]
            elif f=='context':
                y=y if isinstance(y,list) else [y]
                for z in y:
                    if z not in tids:recusa([(at,f'a tarefa {k} usa a saída de {z}, que não existe')])
                x['contexto']=[tids[z] for z in y]
            elif f=='expected_output':
                parts=[p.strip(' -*•\t') for p in re.split(r'\n+|(?<=[.;])\s+',str(y)) if p.strip(' -*•\t')];good=[p[:300] for p in parts if not vago(p)][:20];s['itens']=[dict(texto=p) for p in good]
                for p in parts:
                    if vago(p):nota('tasks.yaml',at,f'{k}.expected_output',f'“{p[:80]}” é vago e não dá para conferir')
                if not good:s['itens']=[dict(texto='Traz o resultado pedido na descrição da tarefa')];nota('tasks.yaml',at,f'{k}.expected_output','Escreva o que a entrega precisa ter. Um item provisório entrou no lugar')
            elif f=='output_file':
                name=re.sub(r'[^\w. -]','',str(y).split('/')[-1])
                if re.fullmatch(SAIDA['arquivo']['forma'],name):s.update(tipo='arquivo',arquivo=name)
                if name!=y or 'arquivo' not in s:nota('tasks.yaml',at,f'{k}.output_file','A pasta não é usada: a entrega fica em Arquivos produzidos' if 'arquivo' in s else 'Tipo de arquivo não aceito')
            elif f=='markdown' and y is True:s['tipo']='markdown' if s['tipo']=='texto' else s['tipo']
            elif f=='async_execution':
                if y is True:x['ao_mesmo_tempo']=True
            elif f=='human_input':
                if y is True:x['pessoa']=dict(quando='depois',faz='aprovar',pergunta='A entrega está certa?')
            elif f in CREW_TAREFA:x[CREW_TAREFA[f]]=y
            else:nota('tasks.yaml',at,f'{k}.{f}',{'tools':'Ferramenta de código não vem no arquivo. Escolha entre as liberadas','output_json':'Modelo de dados em código. Monte os campos da saída na tela','output_pydantic':'Modelo de dados em código. Monte os campos da saída na tela','callback':'Código não é importado. Use “ao concluir”','guardrail':'Código não é importado. Escreva o critério em itens'}.get(f,'Sem equivalente nesta plataforma'))
        if 'itens' not in s:s['itens']=[dict(texto='Traz o resultado pedido na descrição da tarefa')];nota('tasks.yaml',linha(lt,(k,)),f'{k}.expected_output','Falta no arquivo de origem. Um item provisório entrou no lugar')
        x['saida']=s
        if 'agente' not in x:x['agente']=q['agentes'][0]['apelido'];nota('tasks.yaml',linha(lt,(k,)),f'{k}.agent','Falta no arquivo de origem. O primeiro agente ficou com a tarefa')
        q['tarefas'].append(x)
    # {tema} é uma entrada do caso; o mesmo texto fora da descrição fica como está e é avisado.
    for x in q['tarefas']:
        for m in re.findall(r'\{([A-Za-z_]\w*)\}',x.get('descricao') or ''):
            k=m.lower()[:40];x['descricao']=x['descricao'].replace('{'+m+'}','{'+k+'}')
            if re.fullmatch('[a-z][a-z0-9_]*',k) and k not in inputs:inputs.append(k)
    if inputs:q['entradas']=[dict(nome=k) for k in inputs]
    for a in q['agentes']:
        for f in ('papel','objetivo','historia'):
            if m:=re.findall(r'\{([A-Za-z_]\w*)\}',a.get(f) or ''):nota('agents.yaml',linha(la,()),f"{a['apelido']}.{f}",'A entrada {'+m[0]+'} só é preenchida na descrição das tarefas')
    q=canonica(q);return texto(q),fora
