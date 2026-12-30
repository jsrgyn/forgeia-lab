"""Kits de trabalho: um pacote com equipe, agentes, habilidades, ferramentas, conferências e casos de avaliação, instalado conforme os modelos que a fábrica tem.
O kit é dado. Nada nele é executado, e instalar não concede nada: cada agente, habilidade e ferramenta passa pela mesma porta da tela dele."""
import base64,json
from pathlib import Path
from fastapi import HTTPException
import access,ambiente,connections,equipes,escolha,evo,ferramentas,fin112,formato,midia,model_profiles,motor,partidas,portable,profissoes,protecao,roster,skills,tarefa
from catalog import digest,require

AREA='Kits de trabalho'
PASTA=Path(__file__).parent/'kits'
CAPACIDADES=('texto','julgamento forte','contexto longo','imagem','vídeo','fala','ferramenta','saída estruturada')
MIDIA={'imagem':'imagem','vídeo':'video','fala':'fala'};LONGO=100_000      # contexto, em tokens, a partir do qual um documento grande cabe inteiro
t,n,sim,um,L,mapa,mapas=(getattr(formato,k) for k in ('t','n','sim','um','L','mapa','mapas'))
HABILIDADE=dict(apelido=t(40,forma=formato.APELIDO,exige=True),nome=t(60,exige=True),finalidade=t(300,exige=True),instrucoes=t(8000,exige=True),exemplos=t(4000,exige=True),testes=t(2000,exige=True),modelos=L(20),
    variantes=mapas(dict(provedor=t(60,exige=True),instrucoes=t(2000),contexto=n(1,2_000_000),formato=t(200),medida=t(300,exige=True)),8))
# O que é da fábrica de origem não faz parte do agente de um kit: conexão, modelo, base, documento e persona do catálogo.
AGENTE={**{k:v for k,v in formato.AGENTE.items() if k not in ('conexao','modelo','conhecimento','documentos','persona','especialidades')},'exige':L(8,exige=True),'opcional':sim,'sem':t(300)}
EQUIPE={k:v for k,v in formato.EQUIPE.items() if k not in ('versao','nome','agentes')}
KIT=dict(kit=n(1,1,exige=True),chave=t(40,forma=formato.APELIDO,exige=True),nome=t(40,exige=True),versao=n(1,9999,exige=True),area=t(60),para_que=t(600,exige=True),aviso=t(400),conhecimento=L(8),habilidades=mapas(HABILIDADE,20),agentes=mapas(AGENTE,10,exige=True),equipe=mapa(EQUIPE,exige=True),
    casos=mapas(dict(nome=t(80,exige=True),valores=mapas(dict(entrada=t(40,exige=True),valor=t(8000,exige=True)),20),confere=mapas(dict(texto=t(200,exige=True),regra={**um('contem','nao_contem','minimo_letras','minimo_itens'),'exige':True},valor=dict(tipo='valor',exige=True)),10)),6,exige=True))
texto=lambda k:'\n'.join(formato.escreve(KIT,k))+'\n'


# ---------- Pacote ----------
def canonica(d,lines=None):
    """Kit conferido por inteiro: os campos, a equipe pelas regras de equipe e cada referência entre as partes."""
    err=[];k=formato.confere(dict(tipo='mapa',campos=KIT),d,(),err);add=lambda p,v:err.append((p,v))
    if not err:
        H=[h['apelido'] for h in k.get('habilidades',[])];E=[e['nome'] for e in k['equipe'].get('entradas',[])]
        if len(set(H))<len(H):add(('habilidades',),'há apelido repetido')
        for i,a in enumerate(k['agentes']):
            for c in a['exige']:
                if c not in CAPACIDADES:add(('agentes',i,'exige'),f'a capacidade “{c}” não existe. Use: '+', '.join(CAPACIDADES))
            for h in a.get('habilidades',[]):
                if h not in H:add(('agentes',i,'habilidades'),f'a habilidade {h} não está no kit')
            if a.get('opcional') and not a.get('sem'):add(('agentes',i,'sem'),'diga o que o kit entrega sem este agente')
        dele={a['apelido']:a.get('habilidades',[]) for a in k['agentes']}
        for i,x in enumerate(k['equipe'].get('tarefas',[])):
            for h in x.get('habilidades',[]):
                if h not in (H if x.get('agente','gerente')=='gerente' else dele.get(x['agente'],[])):add(('equipe','tarefas',i,'habilidades'),f'a habilidade {h} não é do agente desta tarefa')
        for i,c in enumerate(k['casos']):
            for v in c.get('valores',[]):
                if v['entrada'] not in E:add(('casos',i,'valores'),f"a entrada {v['entrada']} não existe")
        if not k['equipe'].get('tarefas'):add(('equipe',),'o kit precisa de tarefas')
    if err:formato.recusa(sorted({(formato.linha(lines,p),v) for p,v in err})) if lines else require(False,422,'O kit não foi aceito. '+'; '.join(dict.fromkeys(v for _,v in err[:6])))
    q=formato.canonica(dict(k['equipe'],versao=1,nome=k['chave'],agentes=[{f:v for f,v in a.items() if f in formato.AGENTE} for a in k['agentes']]));k['equipe']={f:q[f] for f in EQUIPE if f in q};return {f:k[f] for f in KIT if f in k}
_casa={}
def da_casa():
    """Os kits da plataforma. O arquivo é o mesmo que a pessoa pode baixar, e é lido uma vez por processo."""
    for f in sorted(PASTA.glob('*.yaml')):
        if f.stem not in _casa:d,lines,_=formato.ler(f.read_text());k=canonica(d,lines);assert k['chave']==f.stem;_casa[f.stem]=k
    return _casa
def daqui(x):return {i['chave']:i for i in x.items('kit',AREA).values() if i.get('estado')!='Retirado'}
def todos(x):return {**{k:i['dados'] for k,i in daqui(x).items()},**da_casa()}
def acha(x,chave=''):k=todos(x).get(chave or x.text('kit',40));require(k,404,'Kit não encontrado');return k
def instalados(x):return {k:i for k,i in x.items('instalado',AREA).items() if i['estado']!='Removido'}


# ---------- Compatibilidade ----------
rotulo=lambda m,con:f"{m['model']} · {con['provider']} {con['account']}"
def modelos(x):
    R=connections.records(x.c);return {k:(m,R[m['connection']]) for k,m in model_profiles.records(x.c).items() if not m['embeddings'] and m['connection'] in R and m['profile'] in model_profiles.PROFILES[:5]}
SEM_MAOS='O modelo não chama ferramenta: o agente trabalha só com o texto recebido'
def cabe(x,a,agente=''):
    """O que a fábrica tem para este agente agora: situação, modelo e o que falta. `agente`: quando ele já existe, vale a escolha feita para ele."""
    funcao=profissoes.all_(x.c).get(a['profissao'],{}).get('funcao','') if a.get('profissao') else '';chave=(funcao,tuple(a['exige']),agente);memo=x._cache.setdefault(('kits','cabe'),{})
    if chave in memo:return memo[chave]
    E=set(a['exige']);T=motor.trabalho(funcao);limite=[];falta=[];fixa='';pede=('ferramentas',) if 'ferramenta' in E else ()
    got=escolha.eleger(x,T,'Interna',agente,pede)
    if agente and not got['modelo'] and pede and (g:=escolha.eleger(x,T,'Interna',agente))['modelo']:got=g;limite.append(SEM_MAOS)
    elif agente and not got['modelo'] and got['existe']:falta.append(got['motivo'])
    else:
        # Julgamento pede o modelo mais forte; sem modelo para o tipo de trabalho, serve outro liberado, com aviso.
        outros=[o for o in ('Raciocínio complexo','Revisão','Programação','Análise','QA') if o!=T]
        if not agente and 'julgamento forte' in E and T not in escolha.JULGAMENTO and (g:=escolha.eleger(x,'Raciocínio complexo','Interna','',pede))['modelo']:got=g;fixa=g['modelo']['id']
        elif not got['modelo'] and pede and (g:=escolha.eleger(x,T,'Interna',agente))['modelo']:got=g;limite.append(SEM_MAOS)
        elif not agente and not got['modelo']:
            for o in outros:
                if (g:=escolha.eleger(x,o,'Interna','',pede))['modelo']:got=g;fixa=g['modelo']['id'];limite.append(f'Nenhum modelo liberado para {T}. Usa o de {o}');break
    m,con=got['modelo'],got['conexao'];simulado=not m and ambiente.trial()
    if m:
        if 'julgamento forte' in E and m['profile'] not in escolha.JULGAMENTO:limite.append('Falta um modelo liberado para Raciocínio complexo. A pessoa que aprova confere com mais cuidado')
        if 'contexto longo' in E and m['context']<LONGO:limite.append(f"O modelo lê até {m['context']} tokens por vez. Divida documentos maiores")
        if 'saída estruturada' in E and not m['structured']:limite.append('O modelo não garante o formato. A plataforma confere e pede correção')
    elif not simulado and not falta:falta.append(got['motivo'])
    for c in E&set(MIDIA):
        if f:=midia.falta(x,MIDIA[c]):falta.append(f)
    out=dict(situacao='Falta' if falta else 'Atende com limite' if limite else 'Atende',modelo=rotulo(m,con) if m else 'Simulador' if simulado else 'Nenhum',item=m['id'] if m else '',fixa=fixa,porque=got['motivo'] if m else '',limite=limite,falta=falta,preco=partidas.preco(m,con) if m else {},simulado=simulado or bool(m) and con['provider']==connections.SIMULADOR);memo[chave]=out;return out
def confronta(x,k,inst=None):
    """Um agente por linha. É recalculado a cada leitura: mudou a conexão, mudou a resposta."""
    ids={a:i['id'] for a,i in (inst or {}).get('agentes',{}).items()};vivos=equipes.pool(x);quantas=[u.get('agente') for u in k['equipe']['tarefas']];out=[]
    for a in k['agentes']:
        c=cabe(x,a,ids[a['apelido']] if ids.get(a['apelido']) in vivos else '');q=quantas.count(a['apelido']);out.append(dict(c,apelido=a['apelido'],nome=a['nome'],opcional=bool(a.get('opcional')),sem=a.get('sem',''),tarefas=q,exige=a['exige'],custo={m:v*q for m,v in c['preco'].items()}))
    return out
def dinheiro(L,simulado):
    tot={}
    for c in L:fin112.add(tot,c)
    return 'zero, porque é simulado' if simulado else fin112.shown({k:round(v,4) for k,v in tot.items()}) if tot else 'sem estimativa'
def reduz(k,fora):
    """O kit sem os agentes que ficam de fora: as tarefas deles saem, e quem esperava por elas segue sem."""
    if not fora:return k
    k=json.loads(json.dumps(k));T=k['equipe']['tarefas'];saem={u['apelido'] for u in T if u.get('agente') in fora};k['agentes']=[a for a in k['agentes'] if a['apelido'] not in fora];k['equipe']['tarefas']=[{c:([i for i in v if i not in saem] if c in ('contexto','depende') else v) for c,v in u.items()} for u in T if u['apelido'] not in saem]
    usa={h for a in k['agentes'] for h in a.get('habilidades',[])};k['habilidades']=[h for h in k.get('habilidades',[]) if h['apelido'] in usa];return canonica(k)
def de_fora(x,k,C=None):return [c['apelido'] for c in C or confronta(x,k) if c['opcional'] and c['situacao']=='Falta']


# ---------- Partes instaladas ----------
def nome_h(k,h):return f"{k['nome']}: {h['nome']}"[:80]
def ligadas(x,k):
    """(ferramentas do kit em uso na fábrica, as que esperam liberação), pelo nome."""
    T={i['name'].casefold():i for i in ferramentas.do_cadastro(x.c).values()};quer=list(dict.fromkeys(f for a in k['agentes'] for f in a.get('ferramentas',[])));return [f for f in quer if T.get(f.casefold(),{}).get('status')=='Publicado'],[f for f in quer if T.get(f.casefold(),{}).get('status')!='Publicado']
def recebem(k):return [f"{a['nome']}: {', '.join(a['ferramentas'])}" for a in k['agentes'] if a.get('ferramentas')]
def tarefas_daqui(k,tem):
    """As tarefas com o nome que as habilidades têm aqui, só com ferramenta que já está em uso."""
    H={h['apelido']:nome_h(k,h) for h in k.get('habilidades',[])};out=[]
    for u in k['equipe']['tarefas']:
        u=dict(u,**({'habilidades':[H[h] for h in u['habilidades']]} if u.get('habilidades') else {}))
        if 'ferramentas' in u:u['ferramentas']=[f for f in u['ferramentas'] if f in tem]
        out.append({c:v for c,v in u.items() if v!=[]})
    return out
def grava_h(x,k,h):
    """Rascunho da habilidade no cadastro de sempre. A que já existe igual é aproveitada."""
    d=dict(name=nome_h(k,h),purpose=h['finalidade'],instructions=h['instrucoes'],examples=h['exemplos'],tests=h['testes'],variables='demanda,projeto',sources='Kit '+k['nome'],contracts='A entrega da tarefa em que ela é usada',scope='Perfil',target='kit-'+k['chave'],variantes=h.get('variantes',[]),modelos=h.get('modelos',[]))
    igual=next((s for s in skills.records(x.c).values() if s['status'] in ('Ativa','Aprovada','Rascunho') and all((s.get(c) or [])==v if c in ('variantes','modelos') else s.get(c)==v for c,v in d.items() if c!='variantes') and [{a:b for a,b in v.items() if b} for v in s.get('variantes') or []]==d['variantes']),None)
    return igual['id'] if igual else evo.delegate(x,skills.AREA,'draft',d)['id']
def cadastro(x,a,**mais):
    """Os campos do agente como o cadastro os guarda. Habilidade e ferramenta entram depois de aprovadas."""
    err=[];d=equipes.do_cadastro(x,{c:v for c,v in a.items() if c in formato.AGENTE and c not in ('apelido','habilidades','ferramentas')},(),err);require(not err,409,'; '.join(v for _,v in err));return {**{c:v for c,v in d.items() if v not in ('',[],{})},**mais}
def livre(x,nome):
    usados={r['name'].casefold() for r in equipes.pool(x).values()};n=2;novo=nome
    while novo.casefold() in usados:novo=f'{nome[:50]} {n}';n+=1
    return novo
def retrato(x,inst):
    """Como o kit está agora nesta fábrica, nos campos do pacote: é o que diz se alguém ajustou algo."""
    x._pool=None;e=x.get('equipe',inst['equipe'],equipes.AREA);q=equipes.monta(x,e);S=skills.records(x.c);H={}
    for ap,i in inst['habilidades'].items():
        if s:=S.get(i):s=max((o for o in S.values() if o['name']==s['name'] and o['status'] in ('Ativa','Aprovada','Rascunho')),key=lambda o:o['version'],default=s);H[ap]=dict(finalidade=s['purpose'],instrucoes=s['instructions'],exemplos=s['examples'],testes=s['tests'])
    return dict(agentes={a['apelido']:{c:v for c,v in a.items() if c in AGENTE and c not in ('habilidades','ferramentas')} for a in q['agentes']},habilidades=H,tarefas={u['apelido']:u for u in q['tarefas']},equipe={c:q[c] for c in EQUIPE if c in q and c!='tarefas'})


# ---------- Instalar ----------
def novo_agente(x,k,a,setor,motor_=''):
    casa=roster.home(x.c,x.org,x.project);r=dict(cadastro(x,a,name=livre(x,a['nome'])),node=setor,superior=casa.get('superior',''),human=x.actor)
    if motor_:r['engine']=motor_
    return (a['apelido'],None,r)
def chefia(x,setor):
    """Agente executor responde a um chefe. Fábrica nova pode ainda não ter nenhum."""
    if roster.home(x.c,x.org,x.project):return ''
    r=evo.delegate(x,roster.AREA,'create',dict(name=livre(x,'Coordenação'),profession='orquestrador',level='Orquestrador',role='Coordenação dos agentes',goal='Distribuir o trabalho e receber o que os agentes entregam',duties='Distribui o trabalho entre os agentes do setor e confere o que eles entregam',node=setor,human=x.actor,ativar=True));x._pool=None;return r['id']
def escolhas(x,k,M=None):
    """Modelo por agente: vazio é a escolha da plataforma, refeita a cada trabalho."""
    M=modelos(x) if M is None else M;out={}
    for a in k['agentes']:
        v=str(x.args.get('m_'+a['apelido'].replace('-','_')) or '');require(not v or v in M,422,f"Escolha um modelo da lista para {a['nome']}");out[a['apelido']]=v
    return out
def instalar(x):
    """Cria tudo como rascunho, no setor escolhido. O que falta é dito e não é fingido."""
    x.check('Gerenciar modelo');inteiro=acha(x);setor=x.pick('setor',[s['id'] for s in equipes.setores(x)]);require(not any(i['kit']==inteiro['chave'] for i in instalados(x).values()),409,'Este kit já está instalado. Use Atualizar ou Remover')
    C=confronta(x,inteiro);fora=de_fora(x,inteiro,C);k=reduz(inteiro,fora);usa=escolhas(x,k);chefe=chefia(x,setor);H={h['apelido']:grava_h(x,k,h) for h in k.get('habilidades',[])};tem,_=ligadas(x,k);A=equipes.equipes(x).values()
    titulo=k['equipe'].get('titulo') or k['nome'];q=formato.canonica({**k['equipe'],'versao':1,'titulo':titulo,'nome':formato.apelido('kit-'+k['chave'],[e['nome'] for e in A]),'tarefas':tarefas_daqui(k,tem),'agentes':[{c:v for c,v in a.items() if c in formato.AGENTE} for a in k['agentes']]})
    plan=[];nomes=set()
    for a in k['agentes']:
        ap,_,r=novo_agente(x,k,a,setor,usa[a['apelido']])
        while r['name'].casefold() in nomes:r['name']+=' 2'
        nomes.add(r['name'].casefold());plan.append((ap,None,r))
    s=equipes.guarda(x.of(equipes.AREA),q,plan,None,'instalar kit',setor=setor,responsavel=x.actor)
    inst=dict(kit=k['chave'],nome=k['nome'],versao=k['versao'],setor=setor,equipe=s['id'],estado='Rascunho',origem=k,fora=fora,habilidades=H,agentes={a['apelido']:dict(id=a['id']) for a in s['agentes']},chefe=chefe);inst['retrato']=retrato(x,inst);i=x.save('instalado',inst,'instalar kit')
    return dict(id=i['id'],kit=k['nome'],situacao='Rascunho. Os agentes do kit ainda não estão em uso',**(dict(orquestrador='Coordenação foi criado e já está ativo: os agentes do kit respondem a ele') if chefe else {}),agentes=[r['name'] for _,_,r in plan],habilidades=len(H),ficou_de_fora=[f"{c['nome']}: {'; '.join(c['falta'])}. {c['sem']}" for c in C if c['apelido'] in fora] or 'Nada',proximo='Outra pessoa, da Engenharia e com perfil de Curador, aprova as habilidades no cartão do kit.' if H else 'Escolha Preparar agentes.')
def dele(x):
    i=x.get('instalado',x.text('id',20));require(i['estado']!='Removido',409,'Este kit já foi removido')
    if 'base' in x.args:require(str(x.args['base'])==i['at'],409,'Outra pessoa mudou este kit enquanto você olhava. Atualize a tela')
    return i
def novas_h(x,inst):
    """Versões do kit que ainda não estão em uso: (rascunhos, aprovadas)."""
    S=skills.records(x.c);V=[S[i] for i in inst['habilidades'].values() if i in S];return [s for s in V if s['status']=='Rascunho'],[s for s in V if s['status']=='Aprovada']
def aprovar(x):
    """Quem escreveu ou instalou não aprova: a regra é a do cadastro de habilidades."""
    i=dele(x);R,_=novas_h(x,i);require(R,409,'Não há habilidade esperando aprovação')
    for s in R:evo.delegate(x,skills.AREA,'review',dict(id=s['id']))
    x.save('instalado',i,'aprovar habilidades');return dict(aprovadas=[s['name'] for s in R],proximo='Escolha Preparar agentes.')
def preparar(x):
    """Põe em uso as habilidades aprovadas, entrega a cada agente o que o kit pede e faz o exercício do cadastro."""
    x.check('Gerenciar modelo');i=dele(x);k=i['origem'];R,V=novas_h(x,i);require(not R,409,'Falta outra pessoa aprovar as habilidades');libera=x.args.get('liberar') is True;S=skills.records(x.c)
    for s in V:
        for o in S.values():
            if o['status']=='Ativa' and o['id']!=s['id'] and all(o[c]==s[c] for c in ('purpose','scope','target')) or o['status']=='Ativa' and o['name']==s['name']:evo.delegate(x,skills.AREA,'disable',dict(id=o['id']))
        evo.delegate(x,skills.AREA,'activate',dict(id=s['id']))
    tem,espera=ligadas(x,k)
    if libera:
        T={f['name'].casefold():f['id'] for f in ferramentas.do_cadastro(x.c).values()}
        for f in espera:
            if f.casefold() in T:evo.delegate(x,ferramentas.AREA,'liberar',dict(ferramenta=T[f.casefold()]))
        tem,espera=ligadas(x,k)
    T={f['name'].casefold():f['id'] for f in ferramentas.do_cadastro(x.c).values()};P=equipes.pool(x);feitos=[];falta=[];dados_={a:list(v) for a,v in i.get('entregues',{}).items()}
    for a in k['agentes']:
        d=i['agentes'].get(a['apelido'])
        if not d or d['id'] not in P:continue
        # Só entra ferramenta que este kit ainda não entregou: a que alguém tirou daqui não volta. A que saiu do kit sai do agente.
        ja=dados_.get(a['apelido'],[]);pede=[T[f.casefold()] for f in a.get('ferramentas',[]) if f.casefold() in T];novas=[T[f.casefold()] for f in a.get('ferramentas',[]) if f in tem and T[f.casefold()] not in ja]
        r=roster.ahead(P[d['id']]);H=[i['habilidades'][h] for h in a.get('habilidades',[])];S=skills.records(x.c);dakit={s['name'] for h in i['habilidades'].values() if (s:=S.get(h))};quer=dict(skill_ids=[s for s in r['skill_ids'] if (S.get(s) or {}).get('name') not in dakit]+H,tools=list(dict.fromkeys([*[t for t in r['tools'] if t not in ja or t in pede],*novas])));muda={c:v for c,v in quer.items() if v!=r[c]}
        try:
            with x.c.connection.transaction():
                if muda:evo.delegate(x,roster.AREA,'edit',dict(muda,id=d['id']))
                if muda or P[d['id']]['next'] or P[d['id']]['status']!='Ativo' or not P[d['id']]['validated']:evo.delegate(x,roster.AREA,'activate',dict(id=d['id'],conferir=True));feitos.append(r['name'])
            dados_[a['apelido']]=[t for t in ja if t in pede]+novas
        except HTTPException as err:falta.append(f"{r['name']}: {err.detail if isinstance(err.detail,str) else json.dumps(err.detail,ensure_ascii=False)}"[:300])
        x._pool=x._mundo=None
    # Ferramenta liberada depois da instalação volta para a tarefa que a pedia.
    e=x.get('equipe',i['equipe'],equipes.AREA);q=equipes.monta(x,e);K={u['apelido']:u for u in tarefas_daqui(k,tem)};mudou=False
    for u in q['tarefas']:
        quer=K.get(u['apelido'],{}).get('ferramentas');era=i['retrato']['tarefas'].get(u['apelido'],{}).get('ferramentas')
        if quer and u.get('ferramentas')==era and quer!=era:u['ferramentas']=quer;mudou=True
    if mudou:
        P=equipes.pool(x);equipes.guarda(x.of(equipes.AREA),formato.canonica(q),[(g['apelido'],P[g['id']],{}) for g in e['agentes']],e,'ligar ferramenta do kit')
        for u in q['tarefas']:
            if u['apelido'] in i['retrato']['tarefas'] and u.get('ferramentas'):i['retrato']['tarefas'][u['apelido']]['ferramentas']=u['ferramentas']
    i['entregues']=dados_;x.save('instalado',i,'preparar kit');return dict(em_uso=feitos or 'Nenhum agente novo',falta=falta or 'Nada. O kit pode ser avaliado',ferramentas_sem_liberacao=espera or 'Nenhuma',proximo='Escolha Avaliar.' if not falta else 'Resolva o que falta e prepare de novo.')


# ---------- Avaliar ----------
def rodadas(x,inst):
    """A última execução de cada caso, da mais nova para a mais antiga."""
    out={}
    for r in x.c.execute("SELECT * FROM team_runs WHERE equipe=%s AND origem->>'kit'=%s ORDER BY id DESC LIMIT 60",(inst['equipe'],inst['id'])).fetchall():out.setdefault(r['origem']['caso'],r)
    return out
def nota(x,k,r):
    """O que um caso mostrou, por modelo: tarefas aceitas sem correção, conferências do caso, custo e tempo."""
    M={};T=[u for u in partidas.tarefas(x,r['id']) if not u['mae'] and not partidas.gerente.dele(u) and u['entrega']];J={u['tarefa']:x.c.execute('SELECT id FROM jobs WHERE payload->\'tarefa\'->>\'partida\'=%s AND tarefa=%s',(str(r['id']),u['tarefa'])).fetchall() for u in T};ids=[j['id'] for L_ in J.values() for j in L_];G=partidas.gastos(x,ids);S={s['job']:s['s'] for s in x.c.execute("SELECT job,coalesce(sum((info->>'ms')::numeric),0)::float8/1000 s FROM agent_turns WHERE job=ANY(%s) GROUP BY job",(ids,)).fetchall()}
    for u in T:
        e=u['entrega'];m=M.setdefault(f"{e['modelo']} · {e['conexao']}",dict(tarefas=0,limpas=0,money={},segundos=0,simulado=e['simulado']));m['tarefas']+=1;m['limpas']+=(e.get('voltas') or 1)==1 and all(i['ok'] is not False for i in e['itens'])
        for j in J[u['tarefa']]:fin112.add(m['money'],G[j['id']]['money']);m['segundos']+=S.get(j['id'],0)
    caso=next((c for c in k['casos'] if c['nome']==r['origem']['caso']),None);fim=T[-1] if T else None;D=[]
    for c in (caso or {}).get('confere',[]):v=fim['entrega']['conteudo'] if fim else '';w=c['valor'];txt=tarefa.legivel(fim['spec'],v) if fim else '';D.append(dict(texto=c['texto'],ok={'contem':lambda:str(w).casefold() in txt.casefold(),'nao_contem':lambda:str(w).casefold() not in txt.casefold(),'minimo_letras':lambda:len(txt)>=w,'minimo_itens':lambda:tarefa.quantos(fim['spec'],v)>=w if fim else False}[c['regra']]()))
    return dict(modelos=M,confere=D,ok=r['estado']=='Concluída' and all(d['ok'] for d in D))
def usa(x,inst):return {c['apelido']:c['modelo'] for c in confronta(x,inst['origem'],inst)}
def pendente(x,inst,e=None):
    """(casos que faltam avaliar, frase). Vale para a versão atual da equipe, dos agentes e das habilidades, e para os modelos de agora."""
    k=inst['origem'];e=e or x.get('equipe',inst['equipe'],equipes.AREA);R=rodadas(x,inst);agora=usa(x,inst);hoje=partidas.feitio(x,e);nomes={a['apelido']:a['nome'] for a in k['agentes']};falta=[];why=[]
    for c in k['casos']:
        r=R.get(c['nome'])
        if not r or r['fixo']['hash']!=e['hash']:falta.append((c,None,None));why.append(f"{c['nome']}: "+('ainda não foi avaliado' if not r else 'a equipe mudou depois da avaliação'));continue
        era=r['origem']['modelos'];rodou=r['fixo'].get('feitio') or {};mudou=[a for a in agora if agora[a]!=era.get(a) or hoje.get(a)!=rodou.get(a)]
        if mudou:falta.append((c,r,mudou));why.append(f"{c['nome']}: "+', '.join(f"{nomes[a]} passou de {era.get(a,'nenhum')} para {agora[a]}" if agora[a]!=era.get(a) else f"{nomes[a]} mudou depois da avaliação" for a in mudou))
        elif r['estado'] in partidas.VIVAS:why.append(f"{c['nome']}: em avaliação, partida {r['code']}")
        elif not (z:=nota(x,k,r))['ok']:falta.append((c,None,None));why.append(f"{c['nome']}: "+(r['motivo'] if r['estado']!='Concluída' else 'não cumpriu '+', '.join(d['texto'] for d in z['confere'] if not d['ok'])))
    return falta,why
def avaliar(x):
    """Roda os casos do kit com os modelos desta fábrica, em execução de teste. Se a equipe é a mesma e só um agente ou modelo mudou, aproveita o que veio antes do primeiro agente afetado."""
    x.check('Gerenciar modelo');i=dele(x);e=x.get('equipe',i['equipe'],equipes.AREA);C=confronta(x,i['origem'],i);ruim=[c for c in C if c['situacao']=='Falta'];require(not ruim,409,'Ainda não dá para avaliar. '+' '.join(f"{c['nome']}: {'; '.join(c['falta'])}." for c in ruim));falta,_=pendente(x,i,e)
    vivos={r['origem']['caso'] for r in rodadas(x,i).values() if r['estado'] in partidas.VIVAS};falta=[f for f in falta if f[0]['nome'] not in vivos or f[1]];require(falta,409,'Todos os casos já foram avaliados com os modelos de agora, ou estão em avaliação');out=[];M={c['apelido']:c['modelo'] for c in C}
    for c,old,mudou in falta:
        # Quem avaliava com o modelo antigo não termina: a resposta não valeria mais.
        if old and old['estado'] in partidas.VIVAS:partidas.solta(x,old,'O modelo mudou durante a avaliação',x.actor);partidas.encerra(x,old,'Cancelada','O modelo mudou durante a avaliação',x.actor);old=None
        run,_=partidas.inicia(x,e,{v['entrada']:v['valor'] for v in c.get('valores',[])},dict(de='teste',kit=i['id'],caso=c['nome'],modelos=M),teste=True);n=0
        if old and old['estado']=='Concluída':
            V=[u for u in partidas.tarefas(x,old['id']) if not u['mae'] and not partidas.gerente.dele(u)];alvo=next((u for u in V if u['spec']['agente'] in mudou),None)
            if alvo:n=partidas.aproveita(x,run,old,V,alvo)
        out.append(f"{c['nome']}: partida {run['code']}"+(f', com {n} entrega(s) aproveitada(s)' if n else ''))
    x.save('instalado',i,'avaliar kit');return dict(casos=out,limite='Cada caso para em 1 na moeda da conexão ou 30 minutos. Nada sai da plataforma.',proximo='Quando a tarefa final pedir uma pessoa, ela aparece em Minhas atividades. Quem pediu não aprova.')
def do_kit(x,e):return next((i for i in instalados(x.of(AREA)).values() if i['equipe']==e['id']),None)
def trava(x,e):
    """Equipe de kit só entra em uso com os casos avaliados nos modelos de agora."""
    i=do_kit(x,e)
    if i:_,why=pendente(x.of(AREA),i,e);require(not why,409,'Avalie o kit antes de ativar. '+'; '.join(why[:4]))
def ativar(x):
    i=dele(x);trava(x,x.get('equipe',i['equipe'],equipes.AREA));r=evo.delegate(x,equipes.AREA,'ativar',dict(id=i['equipe']));x.save('instalado',dict(i,estado='Em uso'),'ativar kit');return dict(kit=i['nome'],situacao='Em uso',versao=r['versao'],proximo='Comece uma partida em Equipes de IA.')
def ajustar(x):
    """Troca o modelo de cada agente do kit. A avaliação do que mudou é pedida de novo."""
    x.check('Gerenciar modelo');i=dele(x);k=i['origem'];U=escolhas(x,k);P=equipes.pool(x);n=[]
    for a in k['agentes']:
        d=i['agentes'].get(a['apelido'])
        if d and d['id'] in P and roster.ahead(P[d['id']])['engine']!=U[a['apelido']]:
            evo.delegate(x,roster.AREA,'edit',dict(id=d['id'],engine=U[a['apelido']]));n.append(P[d['id']]['name'])
            if P[d['id']]['status']=='Ativo':evo.delegate(x,roster.AREA,'activate',dict(id=d['id'],conferir=True))
    require(n,409,'Nada mudou');x._pool=None;x.save('instalado',i,'trocar modelo do kit');return dict(mudou=n,proximo='Avalie de novo o que mudou. O modelo novo já vale para as próximas partidas.')


# ---------- Atualizar e remover ----------
CAMPO=dict(nome='Nome',papel='Papel',objetivo='Objetivo',historia='História',responsabilidades='Responsabilidades',instrucoes='Instruções',finalidade='Finalidade',exemplos='Exemplos',testes='Testes',descricao='O que fazer',saida='Saída e itens',titulo='Título',entradas='Entradas',limites='Limites',pessoa='Pessoa',contexto='Recebe a entrega de',habilidades='Habilidades',ferramentas='Ferramentas')
def junta(x,inst):
    """Três lados: o kit como foi instalado, como está aqui e a versão nova. Só entra o que o kit mudou e ninguém ajustou."""
    alvo=acha(x,inst['kit']);velho=inst['origem'];novo=reduz(alvo,de_fora(x,alvo));tem,_=ligadas(x,novo);vale,foto=retrato(x,inst),inst['retrato'];D=[];pega=dict(agentes={},habilidades={},tarefas={},equipe={});say=lambda v:'Vazio' if v in (None,'',[],{}) else v[:160] if isinstance(v,str) else 'Sim' if v is True else str(v) if isinstance(v,(int,float)) else ', '.join(v)[:160] if isinstance(v,list) and all(isinstance(i,str) for i in v) else f'{len(v)} item(ns)'
    lados=dict(agentes=('Agente',lambda k:{a['apelido']:a for a in k['agentes']},[c for c in AGENTE if c not in ('apelido','exige','opcional','sem')]),habilidades=('Habilidade',lambda k:{h['apelido']:h for h in k.get('habilidades',[])},['finalidade','instrucoes','exemplos','testes','variantes','modelos']),tarefas=('Tarefa',lambda k:{u['apelido']:u for u in tarefas_daqui(k,tem)},[c for c in formato.TAREFA if c!='apelido']),equipe=('Equipe',lambda k:{'':{c:v for c,v in k['equipe'].items() if c!='tarefas'}},[c for c in EQUIPE if c!='tarefas']))
    for lado,(rot,abre,campos) in lados.items():
        A,B=abre(velho),abre(novo)
        for ap in dict.fromkeys([*A,*B]):
            onde=f'{rot} {ap}'.strip()
            if ap not in B:D.append(dict(onde=onde,campo='Sai do kit',antes=A[ap].get('nome',ap),depois='',decisao='fica no cadastro' if lado=='habilidades' else 'sai da equipe, com o ajuste que você fez' if vale[lado].get(ap,{})!=foto[lado].get(ap,{}) else 'sai da equipe'));continue
            if ap not in A:D.append(dict(onde=onde,campo='Novo no kit',antes='',depois=B[ap].get('nome',ap),decisao='volta, com o seu ajuste' if lado=='agentes' and ap in inst.get('guardados',{}) else 'entra'));pega[lado][ap]=None;continue
            daqui_=vale[lado] if lado=='equipe' else vale[lado].get(ap);foto_=foto[lado] if lado=='equipe' else foto[lado].get(ap,{})
            if daqui_ is None:D.append(dict(onde=onde,campo='Fora da equipe',antes='',depois='',decisao='continua fora, como você deixou'));continue
            for c in campos:
                if A[ap].get(c)==B[ap].get(c):continue
                ajustou=daqui_.get(c)!=foto_.get(c);D.append(dict(onde=onde,campo=CAMPO.get(c,c),antes=say(daqui_.get(c)),depois=say(B[ap].get(c)),decisao='fica o seu ajuste' if ajustou else 'muda'))
                if not ajustou:pega[lado].setdefault(ap,{})[c]=B[ap].get(c)
    return novo,D,pega,vale
def mudancas(x):
    i=dele(x);k=acha(x,i['kit']);novo,D,_,_=junta(x,i);return dict(kit=i['nome'],de=i['versao'],para=k['versao'],diferencas=[f"{d['onde']}, {d['campo']}: {d['decisao']}"+(f". Hoje: {d['antes']}. No kit: {d['depois']}" if d['depois'] or d['antes'] else '') for d in D] or 'Nenhuma')
def atualizar(x):
    """Aplica a versão nova sem tocar no que foi ajustado aqui. A equipe em uso continua na versão ativa até a nova ser avaliada."""
    x.check('Gerenciar modelo');i=dele(x);novo,D,pega,vale=junta(x,i);require(D,409,'Este kit já está na versão mais nova');e=x.get('equipe',i['equipe'],equipes.AREA);q=equipes.monta(x,e);P=equipes.pool(x);H=dict(i['habilidades']);NA={a['apelido']:a for a in novo['agentes']};NH={h['apelido']:h for h in novo.get('habilidades',[])}
    for ap,m in pega['habilidades'].items():
        h=NH[ap] if m is None else {**NH[ap],**{c:v for c,v in vale['habilidades'][ap].items() if c not in m}}
        if m is None or m:H[ap]=grava_h(x,novo,h)
    H={a:h for a,h in H.items() if a in NH};ids={g['apelido']:g['id'] for g in e['agentes']};plan=[];entram=[];saiu=set(a['apelido'] for a in i['origem']['agentes'])-set(NA)
    # Quem sai fica guardado, com o ajuste daqui: se voltar ao kit, é o mesmo agente. Remover o kit também o desativa.
    G=dict(i.get('guardados',{}));foto_=i['retrato'];voltam={ap:G[ap] for ap in NA if ap in G and ap not in ids and G[ap]['id'] in P}
    for ap in saiu&set(ids):L_={u['apelido']:u for u in q['tarefas'] if u.get('agente')==ap};G[ap]=dict(id=ids[ap],tarefas=L_,foto=dict(agente=foto_['agentes'].get(ap,{}),tarefas={k_:foto_['tarefas'].get(k_,{}) for k_ in L_}))
    for ap,g in voltam.items():vale['agentes'][ap]={c:v for c,v in equipes.do_agente(x,roster.ahead(P[g['id']]),ap).items() if c in AGENTE and c not in ('habilidades','ferramentas')};foto_['agentes'][ap]=g['foto']['agente']
    def ajusta(ap,m):
        """Os campos do cadastro que mudam, a partir dos campos do kit."""
        m={c:v for c,v in m.items() if c not in ('habilidades','ferramentas')};mudar={}
        if m:
            d=cadastro(x,{**vale['agentes'][ap],**{c:v for c,v in m.items() if v is not None}});campos={'profissao':'profession',**equipes.DIRETO}
            for c in m:
                if c in equipes.AJUSTES:mudar['settings']=d.get('settings',{})
                elif c!='nome':mudar[campos[c]]=d.get(campos[c],'')
        return mudar
    for ap,g in ids.items():
        if ap in saiu:continue
        plan.append((ap,P[g],ajusta(ap,pega['agentes'].get(ap) or {})))
    for ap,m in pega['agentes'].items():
        if m is None and ap not in ids:
            if g:=voltam.get(ap):now,f_=vale['agentes'][ap],g['foto']['agente'];plan.append((ap,P[g['id']],ajusta(ap,{c:NA[ap].get(c) for c in AGENTE if c not in ('apelido','nome','exige','opcional','sem') and now.get(c)==f_.get(c)!=NA[ap].get(c)})))
            else:plan.append(novo_agente(x,novo,NA[ap],i['setor']))
            entram.append(ap)
    tem,_=ligadas(x,novo);NT={u['apelido']:u for u in tarefas_daqui(novo,tem)};VT={u['apelido'] for u in i['origem']['equipe']['tarefas']};T=[]
    aqui={u['apelido']:u for u in q['tarefas']}
    for u in NT.values():
        if u['apelido'] in aqui:T.append({c:v for c,v in {**aqui[u['apelido']],**(pega['tarefas'].get(u['apelido']) or {})}.items() if v is not None})
        elif u['apelido'] not in VT:
            g=voltam.get(u.get('agente'),{});era,f_=g.get('tarefas',{}).get(u['apelido']),g.get('foto',{}).get('tarefas',{}).get(u['apelido'],{})
            if era:vale['tarefas'][u['apelido']]=era;foto_['tarefas'][u['apelido']]=f_;u={c:v for c in formato.TAREFA if (v:=era.get(c) if era.get(c)!=f_.get(c) and c not in ('contexto','depende') else u.get(c)) is not None}
            T.append(u)
    T+=[u for u in q['tarefas'] if u['apelido'] not in NT and u['apelido'] not in VT];q.update({c:v for c,v in (pega['equipe'].get('') or {}).items()});q['tarefas']=T;q['agentes']=[a for a in q['agentes'] if a['apelido'] not in saiu]+[{c:v for c,v in (vale['agentes'][ap] if ap in voltam else NA[ap]).items() if c in formato.AGENTE} for ap in entram]
    s=equipes.guarda(x.of(equipes.AREA),formato.canonica({c:v for c,v in q.items() if v not in (None,'',[],{})}),plan,e,'atualizar kit');i=dict(i,guardados={a:g for a,g in G.items() if a not in voltam},versao=novo['versao'],origem=novo,fora=[a['apelido'] for a in acha(x,i['kit'])['agentes'] if a['apelido'] not in NA],habilidades=H,agentes={**{a:g for a,g in i['agentes'].items() if a not in saiu},**{a['apelido']:dict(id=a['id']) for a in s['agentes'] if a['apelido'] in entram}})
    # O retrato novo parte do que o kit entregou; o ajuste daqui continua marcado como ajuste.
    foto=retrato(x,i)
    for lado in ('agentes','habilidades','tarefas'):
        for ap,v in vale[lado].items():
            for c in set(v)|set(i['retrato'][lado].get(ap,{})):
                if v.get(c)!=i['retrato'][lado].get(ap,{}).get(c) and ap in foto[lado]:foto[lado][ap][c]=i['retrato'][lado].get(ap,{}).get(c)
    for c in set(vale['equipe'])|set(i['retrato']['equipe']):
        if vale['equipe'].get(c)!=i['retrato']['equipe'].get(c):foto['equipe'][c]=i['retrato']['equipe'].get(c)
    x.save('instalado',dict(i,retrato=foto),'atualizar kit');return dict(versao=novo['versao'],mudou=sum(d['decisao'].startswith(('muda','entra','volta','sai da equipe')) for d in D),ajustes_mantidos=sum(d['decisao']=='fica o seu ajuste' for d in D),proximo='Aprove as habilidades novas, prepare os agentes e avalie de novo. A equipe em uso continua na versão anterior até lá.')
def remover(x):
    """Tira o kit de uso. Partidas, entregas, arquivos e memórias ficam."""
    x.check('Gerenciar modelo');i=dele(x);motivo=x.text('motivo',300,3);e=x.get('equipe',i['equipe'],equipes.AREA);feito=[];ficou=[]
    V=x.c.execute("SELECT * FROM team_runs WHERE equipe=%s AND estado IN ('Executando','Pausada')",(e['id'],)).fetchall();vivas=[r['code'] for r in V if not r['origem'].get('kit')];require(not vivas,409,'Espere terminar ou cancele a partida '+', '.join(vivas[:3])+' antes de remover')
    for r in V:partidas.solta(x,r,'O kit foi removido',x.actor);partidas.encerra(x,r,'Cancelada','O kit foi removido',x.actor)
    if e['estado']!='Encerrada':evo.delegate(x,equipes.AREA,'situacao',dict(id=e['id'],acao='encerrar'));feito.append('Equipe encerrada')
    outras={a['id'] for o in x.items('equipe',equipes.AREA).values() if o['estado']!='Encerrada' for a in o['agentes']}
    def tenta(nome,area,op,args):
        try:
            with x.c.connection.transaction():evo.delegate(x,area,op,args)
            feito.append(nome)
        except HTTPException as err:ficou.append(f'{nome}: {err.detail}'[:200])
    for d in [*i['agentes'].values(),*i.get('guardados',{}).values()]:
        r=roster.roster(x.c,x.org,x.project).get(d['id'])
        if not r or r['status']=='Inativo':continue
        if d['id'] in outras:ficou.append(f"{r['name']}: trabalha em outra equipe")
        else:tenta(r['name'],roster.AREA,'disable',dict(id=d['id']))
    if i.get('chefe') and (r:=(Q:=roster.roster(x.c,x.org,x.project)).get(i['chefe'])) and r['status']!='Inativo':
        if i['chefe'] in outras or any(o['superior']==i['chefe'] and o['status']!='Inativo' for o in Q.values()):ficou.append(f"{r['name']}: outro agente responde a ele")
        else:tenta(r['name'],roster.AREA,'disable',dict(id=i['chefe']))
    S=skills.records(x.c);usadas={s['name'] for r in roster.roster(x.c,x.org,x.project).values() if r['status']!='Inativo' for h in r['skill_ids'] if (s:=S.get(h))}
    for h in i['habilidades'].values():
        s=S.get(h)
        if s and s['status']=='Ativa':
            if s['name'] in usadas:ficou.append(f"{s['name']}: outro agente usa")
            else:tenta(s['name'],skills.AREA,'disable',dict(id=h))
    x._pool=None;x.save('instalado',dict(i,estado='Removido',motivo=motivo),'remover kit');return dict(kit=i['nome'],saiu_de_uso=feito,continua=ficou or 'Nada',guardado='Partidas, entregas, arquivos e memórias continuam onde estavam')


# ---------- Kit próprio, exportar e importar ----------
def criar(x):
    """Kit a partir de uma equipe em uso. Fica de fora o que é desta fábrica: conexão, modelo, base, documento, memória e exemplo digitado."""
    x.check('Gerenciar modelo');e=x.get('equipe',x.text('equipe',20),equipes.AREA);P=equipes.pool(x);require(e['estado']=='Ativa' and e['ativo']['version']==e['version'],409,'Use uma equipe com a versão mais nova em uso: ela passou por um teste');muda_=[P[a['id']]['name'] for a in e['agentes'] if a['id'] in P and P[a['id']]['next']];require(not muda_,409,'Há mudança que ainda não entrou em uso: '+', '.join(muda_)+'. Ative ou descarte antes');nome=x.text('nome',40,3);q=equipes.monta(x,e);S=skills.records(x.c);P=equipes.pool(x);por={a['apelido']:P[a['id']] for a in e['agentes']};fora=[];H={};A=[];prontas={f.rotulo.casefold() for f in ferramentas.PRONTAS}
    for a in q['agentes']:
        r=roster.ahead(por[a['apelido']]);mine=[]
        for h in r['skill_ids']:
            if s:=skills.serving(S,h):ap=next((k for k,v in H.items() if v['_']==s['id']),None) or formato.apelido(s['name'].split(': ')[-1],H);H[ap]=dict(_=s['id'],apelido=ap,nome=s['name'].split(': ')[-1][:60],finalidade=s['purpose'][:300],instrucoes=s['instructions'],exemplos=s['examples'],testes=s['tests'],variantes=[{c:v for c,v in w.items() if v} for w in s.get('variantes') or []],modelos=s.get('modelos') or []);mine.append(ap)
        F=[f for f in a.get('ferramentas',[]) if f.casefold() in prontas];fora+=[f"{a['nome']}: ferramenta {f}, que é só daqui" for f in a.get('ferramentas',[]) if f not in F]
        for c,rot in (('modelo','modelo escolhido'),('conhecimento','bases'),('documentos','documentos'),('especialidades','especialidades')):
            if a.get(c):fora.append(f"{a['nome']}: {rot}")
        d={c:v for c,v in a.items() if c in AGENTE and c not in ('habilidades','ferramentas')}
        if a.get('persona'):
            jeito=motor.persona(x,r['persona'],r);d['instrucoes']=(d.get('instrucoes','')+'\n\n'+jeito).strip()
            if len(d['instrucoes'])>6000:d['instrucoes']=a.get('instrucoes','');fora.append(f"{a['nome']}: persona {a['persona']}, que não coube")
        dele_=[u for u in q['tarefas'] if u.get('agente')==a['apelido']];exige=['texto',*(['julgamento forte'] if motor.trabalho(r['function']) in escolha.JULGAMENTO else []),*(['ferramenta'] if F else []),*(['saída estruturada'] if any(u['saida'].get('tipo') in ('json','tabela') for u in dele_) else [])];A.append({**d,**({'habilidades':mine} if mine else {}),**({'ferramentas':F} if F else {}),'exige':exige})
    nomes={S[v['_']]['name'].casefold():ap for ap,v in H.items()};T=[]
    for u in q['tarefas']:
        u=dict(u)
        if 'habilidades' in u:u['habilidades']=[nomes[h.casefold()] for h in u['habilidades'] if h.casefold() in nomes]
        if 'ferramentas' in u:u['ferramentas']=[f for f in u['ferramentas'] if f.casefold() in prontas]
        if u.get('ao_concluir',{}).get('ferramenta','').casefold() not in ('',*prontas):u['ao_concluir']={c:v for c,v in u['ao_concluir'].items() if c!='ferramenta'}
        T.append({c:v for c,v in u.items() if v not in ([],{})})
    E=[{c:v for c,v in n_.items() if c!='exemplo'} for n_ in q.get('entradas',[])];V=[]
    for n_ in E:V.append(dict(entrada=n_['nome'],valor=caso_de(x,n_)))
    chave=formato.apelido(nome);old=daqui(x).get(chave);require(chave not in da_casa(),409,'Já existe um kit da plataforma com este nome. Use outro')
    k=canonica(dict(kit=1,chave=chave,nome=nome,versao=(old['dados']['versao']+1) if old else 1,para_que=x.text('para_que',600,10),aviso=str(x.args.get('aviso') or '').strip()[:400] or None,habilidades=[{c:v for c,v in h.items() if c!='_' and v not in ([],'')} for h in H.values()],agentes=A,equipe={**{c:v for c,v in q.items() if c in EQUIPE},'entradas':E,'tarefas':T},casos=[dict(nome='Caso de avaliação',valores=V)]))
    limpo(k);x.save('kit',dict(old or {},chave=chave,dados=k,origem='Desta fábrica'),'criar kit');return dict(kit=nome,versao=k['versao'],agentes=len(A),habilidades=len(H),ficou_de_fora=fora or 'Nada')
def caso_de(x,n_):
    """Valor do caso de avaliação, escrito por quem cria o kit: uma linha por entrada, com o nome dela."""
    for l in str(x.args.get('caso') or '')[:20000].split('\n'):
        a,_,b=l.partition(':')
        if formato.apelido(a).replace('-','_')==n_['nome'] and b.strip():return b.strip()
    require(False,422,f"Escreva no caso de avaliação um exemplo inventado para a entrada {n_['nome']}, assim: {n_['nome']}: valor")
def textos(v):
    """Todo texto do kit, em qualquer campo."""
    if isinstance(v,str):yield v
    elif isinstance(v,(dict,list)):
        for i in v.values() if isinstance(v,dict) else v:yield from textos(i)
def limpo(v):
    """O mesmo filtro da portabilidade: nada com cara de senha, conta ou dado pessoal entra num pacote."""
    if isinstance(v,dict):
        for i in v.values():limpo(i)
    elif isinstance(v,list):
        for i in v:limpo(i)
    elif isinstance(v,str):
        m=portable.SUSPECT.search(v);require(not m,422,m and f'O kit não pode levar “{m.group(0)[:30]}”, que parece senha, conta ou dado pessoal. Mude o texto na equipe e tente de novo')
def exportar(x):
    """Pacote assinado, no mesmo formato da portabilidade. Sem chave, memória, base nem conexão. O texto da equipe vai como está."""
    x.check('Exportar');k=acha(x);limpo(k);require(Path('/run/secrets/export_key').exists(),403,'Este ambiente não assina pacotes. Exporte pela simulação ou pela homologação')
    i='obj-'+digest(['Kit',k['chave'],k['versao']])[:24];raw=portable.package({i:dict(id=i,type='Templates',version=k['versao'],label='Kit '+k['nome'],data=dict(kit=json.dumps(k,ensure_ascii=False,sort_keys=True)),requires=[],sensitivity='Interna')},'Kit',[i])
    x.log(x.c,x.org,x.actor,AREA,'exportar kit',dict(kit=k['chave'],versao=k['versao'],project=x.project,hash=digest([base64.b64encode(raw).decode()])));return dict(name=f"kit-{k['chave']}-v{k['versao']}.zip",content=base64.b64encode(raw).decode(),info=dict(kit=k['nome'],versao=k['versao'],assinado='Sim'))
def retirar(x):
    """Tira da lista um kit próprio ou importado. O que já foi instalado a partir dele continua."""
    x.check('Gerenciar modelo');k=daqui(x).get(x.text('kit',40));require(k,404,'Kit não encontrado');x.save('kit',dict(k,estado='Retirado'),'tirar kit da lista');return dict(kit=k['dados']['nome'],situacao='Fora da lista. O que já foi instalado continua')
def baixar(x):k=acha(x);return equipes.arquivo('kit-'+k['chave'],texto(k),versao=k['versao'])
def importar(x):
    """Só abre pacote assinado por uma instalação que esta conhece. O kit entra na lista; instalar é outra decisão."""
    import promotion
    x.check('Gerenciar modelo');raw=x.args.get('arquivo');require(isinstance(raw,str) and raw,422,'Escolha o arquivo do kit')
    try:items,m=promotion.archive(base64.b64decode(raw,validate=True))
    except HTTPException:raise HTTPException(422,'O pacote não foi aceito: está alterado, ou foi assinado por uma instalação que esta não conhece')
    except Exception:raise HTTPException(422,'O arquivo não é um pacote de kit, ou está danificado')
    L_=[i for i in items.values() if i['type']=='Templates' and set(i['data'])=={'kit'}];require(len(L_)==1,422,'O pacote não traz um kit')
    try:d=json.loads(L_[0]['data']['kit'])
    except (ValueError,TypeError):raise HTTPException(422,'O pacote não traz um kit')
    k=canonica(d);limpo(k)
    for h in k.get('habilidades',[]):
        w=next((w for t in [*[h[c] for c in ('finalidade','instrucoes','exemplos','testes')],*[v.get(c) or '' for v in h.get('variantes',[]) for c in ('instrucoes','formato')]] if (w:=skills.UNSAFE.search(t))),None);require(not w,422,w and f"A habilidade {h['nome']} traz “{w.group(0)[:30]}”: habilidade não contorna regra nem leva código")
    # Ninguém mais confere o texto de tarefa e de agente: ordem para contornar regra não entra.
    ruim=next((t for t in textos(k) if protecao.sinais(t)),None);require(not ruim,422,ruim and f'O kit traz um texto que tenta contornar as regras: “{ruim[:80]}”')
    require(k['chave'] not in da_casa(),409,'Já existe um kit da plataforma com este nome');old=daqui(x).get(k['chave']);require(not old or k['versao']>old['dados']['versao'],409,f"Esta fábrica já tem a versão {old['dados']['versao'] if old else ''} deste kit")
    x.save('kit',dict(old or {},chave=k['chave'],dados=k,origem='Importado de '+m['origin']['environment']),'importar kit');return dict(kit=k['nome'],versao=k['versao'],situacao='Na lista. Confira o que falta e instale',agentes=[a['nome'] for a in k['agentes']])
def conferir(x):
    """O que o kit traz e o que falta aqui, sem gravar."""
    k=acha(x);C=confronta(x,k);tem,espera=ligadas(x,k);return dict(kit=k['nome'],versao=k['versao'],para_que=k['para_que'],agentes=[{c:v for c,v in a.items() if c in ('nome','situacao','modelo','porque','limite','falta','sem','exige')} for a in C],fora=de_fora(x,k,C),custo=dinheiro([c['custo'] for c in C],any(c['simulado'] for c in C)),ferramentas_que_os_agentes_recebem=recebem(k) or 'Nenhuma',ferramentas_a_liberar=espera,habilidades=[h['nome'] for h in k.get('habilidades',[])],casos=[c['nome'] for c in k['casos']])


# ---------- Tela ----------
def tabela(C,nome):return evo.table(['Agente','Precisa de','Situação','Modelo sugerido','Custo por partida','O que muda'],[[c['nome']+(' (opcional)' if c['opcional'] else ''),', '.join(c['exige']),c['situacao'],c['modelo'],dinheiro([c['custo']],c['simulado']) if c['situacao']!='Falta' else 'Sem estimativa','; '.join(c['falta']+c['limite'])+('. '+c['sem'] if c['falta'] and c['sem'] else '') or c['porque'] or 'Nada'] for c in C],nome)
def view(x):
    F=evo.field;gere=x.can('Gerenciar modelo');casa=bool(roster.home(x.c,x.org,x.project));M=modelos(x);S=equipes.setores(x);I=evo.novos(instalados(x).values());postos=[];livres=[];meus=[];E=equipes.equipes(x)
    def campos(k,C,agora=None):
        ops=[dict(id=i,name=rotulo(m,con)+', '+m['profile']) for i,(m,con) in M.items()];return [F('m_'+c['apelido'].replace('-','_'),'Modelo de '+c['nome'],'text',ops,value=(agora or {}).get(c['apelido'],c['fixa']),optional=True,help='Vazio: a plataforma escolhe a cada trabalho. Hoje, '+c['modelo']+'.') for c in C if c['situacao']!='Falta' or agora is not None] if ops else []
    for i in I:
        k=i['origem'];C=confronta(x,k,i);b=dict(id=i['id'],base=i['at']);e=E.get(i['equipe']);P=equipes.pool(x);R,V=novas_h(x,i);tem,espera=ligadas(x,k);A=[];forms=[];linhas=[];crus=[a for a in i['agentes'].values() if a['id'] in P and (P[a['id']]['next'] or not (P[a['id']]['status']=='Ativo' and P[a['id']]['validated']))];novo=todos(x).get(i['kit']);dentro=bool(e) and all(a['id'] in P for a in e['agentes'])
        falta,why=pendente(x,i,e) if dentro else ([],[]);ruim=any(c['situacao']=='Falta' for c in C);muda_=bool(novo) and (novo['versao']>i['versao'] or set(i['fora'])!=set(de_fora(x,novo)));ja=(e or {}).get('ativo') or {};avaliada=ja.get('version')!=e['version'] or ja.get('fixa')!=partidas.feitio(x,e) if dentro else False
        passo='Outra pessoa, da Engenharia e com perfil de Curador, aprova as habilidades' if R else 'Preparar os agentes' if V or crus else 'Resolver o que falta na coluna Situação' if ruim else ('Avaliar de novo o que mudou' if any(f[1] for f in falta) else 'Avaliar os casos') if falta else 'Esperar a avaliação terminar' if why else 'Ativar' if avaliada else 'Nenhum. O kit está em uso'
        for caso,r in rodadas(x,i).items():
            z=nota(x,k,r)
            casos=f", {sum(d['ok'] for d in z['confere'])} de {len(z['confere'])} conferência(s) do caso" if z['confere'] else ''
            for nome,m in z['modelos'].items():
                custo='zero, porque é simulado' if m['simulado'] else fin112.shown(m['money']);tempo=f"{m['segundos']:.1f}".replace('.',',')
                linhas.append(f"Avaliação com {nome}: {m['limpas']} de {m['tarefas']} tarefa(s) sem correção{casos}. Custo: {custo}. Tempo: {tempo} s. {caso}, partida {r['code']}, {r['estado'].lower()}")
        if R and not access.sem_revisao(x.project,x.actor,R[0]['author'],'instalou não aprova'):A.append(evo.action('aprovar','Aprovar habilidades',confirm='Leia antes cada uma em Ferramentas e habilidades. Quem instalou não aprova.',**b))
        if gere:
            if not R and (V or crus or espera):forms.append(evo.form('preparar','Preparar agentes',*([F('liberar','Liberar nesta fábrica: '+', '.join(espera),'checkbox',value=False,help='Sem marcar, o agente trabalha sem essa ferramenta.')] if espera else []),extra=b))
            if not R and not V and not crus and falta and not ruim:A.append(evo.action('avaliar','Avaliar de novo o que mudou' if all(f[1] for f in falta) else 'Avaliar',confirm='Roda os casos do kit com os modelos desta fábrica. Cada caso para em 1 na moeda da conexão.',**b))
            if not why and avaliada and not R and not V and not crus:A.append(evo.action('ativar','Ativar',confirm='A equipe do kit passa a aceitar partidas.',**b))
            if M:forms.append(evo.form('ajustar','Trocar modelos',*campos(k,C,{a:roster.ahead(P[d['id']])['engine'] for a,d in i['agentes'].items() if d['id'] in P}),extra=b))
            if muda_:A.append(evo.action('mudancas','Ver o que muda na versão '+str(novo['versao']),id=i['id']));A.append(evo.action('atualizar','Atualizar o kit',confirm='Entra só o que o kit mudou e você não ajustou.',**b))
            forms.append(evo.form('remover','Remover',F('motivo','Motivo'),extra=b,confirm='O kit sai de uso. O que ele produziu continua guardado.'))
        postos.append(evo.card(i['nome'],k['para_que'],f"Versão {i['versao']}. Setor: {next((s['name'] for s in S if s['id']==i['setor']),'fora do seu alcance')}",'Próximo passo: '+passo,*[w for w in why],*([k['aviso']] if k.get('aviso') else []),*([f"Trabalha sem {', '.join(a['nome'] for a in novo['agentes'] if a['apelido'] in i['fora'])}: "+' '.join(a.get('sem','') for a in novo['agentes'] if a['apelido'] in i['fora'])] if novo and i['fora'] else []),*(['Ferramentas que os agentes recebem: '+'; '.join(recebem(k))] if recebem(k) and (V or crus or espera) else []),*(['Ferramenta sem liberação: '+', '.join(espera)] if espera else []),*linhas,badge='Avaliar de novo' if i['estado']=='Em uso' and why else i['estado'],key=i['id'],actions=A,forms=forms,table=tabela(C,'Agentes do kit '+i['nome'])))
    tidos={i['kit'] for i in I};D=daqui(x)
    for chave,k in todos(x).items():
        C=confronta(x,k);fora=de_fora(x,k,C);acoes=[evo.action('baixar','Baixar em YAML',kit=chave)];tem,espera=ligadas(x,k)
        if x.can('Exportar'):acoes.append(evo.action('exportar','Exportar assinado',kit=chave))
        if gere and chave in D:acoes.append(evo.action('retirar','Tirar da lista',confirm='O kit sai da lista. O que foi instalado a partir dele continua.',kit=chave))
        L_=([k['aviso']] if k.get('aviso') else [])+['Habilidades: '+', '.join(h['nome'] for h in k.get('habilidades',[])) if k.get('habilidades') else '',f"{len(k['equipe']['tarefas'])} tarefas, {len(k['casos'])} caso(s) de avaliação. Custo por partida: {dinheiro([c['custo'] for c in C],any(c['simulado'] for c in C))}",'Ferramentas que os agentes recebem: '+'; '.join(recebem(k)) if recebem(k) else '','Ferramentas a liberar: '+', '.join(espera) if espera else '','Ajuda ter em base: '+', '.join(k['conhecimento']) if k.get('conhecimento') else '','Sem '+', '.join(c['nome'] for c in C if c['apelido'] in fora)+' por enquanto. '+' '.join(c['sem'] for c in C if c['apelido'] in fora) if fora else '']
        card=evo.card(k['nome'],k['para_que'],*L_,badge='Instalado' if chave in tidos else 'Falta' if any(c['situacao']=='Falta' and not c['opcional'] for c in C) else 'Atende com limite' if fora or any(c['situacao']=='Atende com limite' for c in C) else 'Atende',key='kit-'+chave,actions=acoes,table=tabela(C,'O que a fábrica tem para o kit '+k['nome']),
            forms=[evo.form('instalar','Instalar',F('setor','Setor','text',S),*campos(k,C),extra=dict(kit=chave),confirm='Entra como rascunho. Os agentes do kit não ficam em uso agora.'+('' if casa else ' Esta fábrica não tem orquestrador: a Coordenação é criada e já fica ativa.'))] if gere and chave not in tidos and S else [])
        (meus if chave in D else livres).append(dict(card,lines=[f"Versão {k['versao']}. {D[chave]['origem']}",*card['lines']]) if chave in D else card)
    ativas=[dict(id=e['id'],name=e['spec'].get('titulo') or e['nome']) for e in E.values() if e['estado']=='Ativa'];novas=[]
    if gere:novas=[evo.section('Criar um kit','Parte de uma equipe que já está em uso. Conexão, modelo, base, documento, memória e exemplo ficam aqui.',open=False,forms=[evo.form('criar','Criar kit',F('equipe','Equipe','text',ativas),F('nome','Nome do kit'),F('para_que','Para que serve','textarea'),F('caso','Caso de avaliação','textarea',help='Uma linha por entrada da equipe, com dado inventado. Exemplo: pedido: Cadastrar clientes sem repetir.'),F('aviso','Aviso para quem usa',optional=True))] if ativas else []) if ativas else evo.section('Criar um kit','Ainda não há equipe em uso para virar kit.',open=False),
        evo.section('Trazer um kit','Aceita pacote assinado por uma instalação que esta conhece.',open=False,forms=[evo.form('importar','Importar kit',F('arquivo','Pacote do kit','file',accept='.zip'))])]
    return dict(title=AREA,intro='Um kit traz equipe, agentes e habilidades prontos. A tela mostra o que os seus modelos atendem antes de instalar.',sections=[*([evo.section(f'Instalados · {len(postos)}',cards=postos)] if postos else []),*([evo.section(f'Kits desta fábrica · {len(meus)}',cards=meus)] if meus else []),evo.section(f'Prontos para instalar · {len(livres)}','Cada kit entra como rascunho. Você confere, avalia e só então ativa.',cards=livres),*novas])


OPS=dict(conferir=conferir,instalar=instalar,aprovar=aprovar,preparar=preparar,avaliar=avaliar,ativar=ativar,ajustar=ajustar,mudancas=mudancas,atualizar=atualizar,remover=remover,criar=criar,exportar=exportar,baixar=baixar,retirar=retirar,importar=importar)
READS=('conferir','mudancas','baixar')
