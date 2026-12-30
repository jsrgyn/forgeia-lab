"""Três fábricas de exemplo completas, de ramos diferentes: setores com chefe, orquestrador, agentes, equipes, fluxo, padrão e trabalhos em andamento.
Tudo inventado e só na simulação. Cada fábrica nasce uma vez; o que a pessoa mudar depois fica como está."""
from sementes import only_simulation

I=lambda t:dict(texto=t)
CASAS=[
    dict(nome='Estúdio Girassol',ramo='Comunicação',sobre='Agência de exemplo que cria campanhas e textos.',gente=dict(Produto='Helena Prado',Autoria='Caetano Reis',Engenharia='Iara Nunes',QA='Otávio Lins',Operações='Selma Braga'),
        regras=dict(sistema='Toda peça tem um responsável',modulo='Texto curto, sem promessa que não se cumpre'),
        setores=[dict(nome='Criação',chefe='Engenharia',sub='Autoria',assuntos='folheto, campanha, texto, anúncio',agentes=[('Redator de campanhas','Documentador'),('Pesquisador de público','Analista')],revisor=('Revisor de textos','QA'),equipe='Texto de campanha',tarefas=[('Entender o pedido','Resuma o que se pede e para quem em: {pedido}',1),('Escrever o texto','Escreva o texto pedido em: {pedido}',0)],padrao='Diz para quem é a peça\nTraz a chamada “saiba mais”',casos=[('Com chamada','Festa da primavera. Entrada livre. Saiba mais no balcão.','passa'),('Sem chamada','Festa da primavera. Entrada livre.','barra')]),
            dict(nome='Aprovação de marca',chefe='QA',sub='Operações',assuntos='marca, logotipo, cor',agentes=[('Guardião da marca','Documentador')],revisor=('Conferente de marca','QA'),equipe='',fluxo='Conferir a marca',tarefas=[('Conferir a marca','Confira nome, cor e tom em: {pedido}',0)],padrao='Diz se a peça segue a marca')],
        trabalhos=[('Folheto da festa da primavera','Folheto de uma página para a festa da primavera, para famílias do bairro.',(0,1)),('Anúncio de vaga','Texto de anúncio para uma vaga de atendente.',(0,)),('Trocar a cor do logotipo','O cliente pediu outra cor no logotipo da fachada.',())]),
    dict(nome='Contábil Maré',ramo='Contabilidade',sobre='Escritório de exemplo que cuida de guias e dúvidas de clientes.',gente=dict(Produto='Ruth Campos',Autoria='Elias Mota',Engenharia='Nádia Ferraz',QA='Tomás Vidal',Operações='Clara Pinho'),
        regras=dict(sistema='Todo valor traz a conta que o formou',modulo='Prazo vem sempre com dia e mês'),
        setores=[dict(nome='Fiscal',chefe='Engenharia',sub='QA',assuntos='guia, imposto, nota, vencimento',agentes=[('Preparador de guias','Documentador'),('Leitor de notas','Analista')],revisor=('Conferente fiscal','QA'),equipe='Preparar resumo fiscal',tarefas=[('Ler o pedido','Liste os documentos e os valores citados em: {pedido}',1),('Escrever o resumo','Escreva o resumo fiscal de: {pedido}',0)],padrao='Mostra de onde veio cada valor\nTraz a frase “conferir com o contador”',casos=[('Completo','Total de 300 reais, soma das notas 1 e 2. Conferir com o contador.','passa'),('Sem aviso','Total de 300 reais.','barra')]),
            dict(nome='Atendimento ao cliente',chefe='Autoria',sub='Produto',assuntos='dúvida, cliente, resposta',agentes=[('Escritor de respostas','Documentador')],revisor=('Leitor de respostas','QA'),equipe='',fluxo='Responder ao cliente',tarefas=[('Responder','Escreva a resposta ao cliente com base em: {pedido}',0)],padrao='Responde ao que foi perguntado')],
        trabalhos=[('Resumo das notas de novembro','Notas 101 e 102, de 120 e 180 reais. O cliente quer saber o total e o vencimento da guia.',(0,1)),('Dúvida sobre segunda via','Cliente pergunta como pedir a segunda via da guia.',(1,)),('Pedido de reunião','Cliente quer conversar sobre abrir uma filial.',())]),
    dict(nome='Oficina Horizonte',ramo='Manutenção industrial',sobre='Oficina de exemplo que planeja consertos e cuida da segurança.',gente=dict(Produto='Vera Quintela',Autoria='Bento Salles',Engenharia='Joana Teles',QA='Raul Teixeira',Operações='Alice Moura'),
        regras=dict(sistema='Nenhum conserto começa sem plano',modulo='Todo plano diz qual energia desligar'),
        setores=[dict(nome='Planejamento de manutenção',chefe='Engenharia',sub='Operações',assuntos='motor, bomba, conserto, parada',agentes=[('Planejador de consertos','Documentador'),('Leitor de ocorrências','Analista')],revisor=('Conferente de planos','QA'),equipe='Plano de conserto',tarefas=[('Ler a ocorrência','Diga o equipamento, o sintoma e desde quando em: {pedido}',1),('Escrever o plano','Escreva o plano de conserto para: {pedido}',0)],padrao='Diz o equipamento e o sintoma\nTraz o passo “desligar a energia”',casos=[('Seguro','Bomba 2 vaza. Primeiro, desligar a energia. Depois, trocar o anel.','passa'),('Perigoso','Bomba 2 vaza. Trocar o anel.','barra')]),
            dict(nome='Segurança do trabalho',chefe='QA',sub='Engenharia',assuntos='risco, acidente, proteção',agentes=[('Analista de risco','Documentador')],revisor=('Conferente de risco','QA'),equipe='',fluxo='Avaliar o risco',tarefas=[('Avaliar o risco','Aponte os riscos e a proteção de cada um em: {pedido}',0)],padrao='Diz a proteção de cada risco')],
        trabalhos=[('Vazamento na bomba 2','A bomba 2 pinga desde ontem à tarde. A linha não pode parar por mais de uma hora.',(0,1)),('Ruído no motor da esteira','O motor da esteira faz ruído ao ligar.',(0,)),('Trocar o piso da entrada','O piso da entrada está gasto.',())])]


def seed():
    """Cria o que falta e retoma a que parou no meio. Devolve os nomes das fábricas terminadas agora."""
    only_simulation()
    return [k['nome'] for k in CASAS if monta(k)]


def monta(k):
    import access,catalog,equipes,evo,fluxo,fluxos,formato,partidas,people,percurso,roster,trabalhos
    from catalog import connect,dict_row
    def tx(fn,p=None,w=None):
        with connect() as db:
            c=db.cursor(row_factory=dict_row)
            if p:people.enter(c,p,w)
            return fn(c)
    pronta=next((p for p,f in people.everywhere().items() if f.name==k['nome']),None)
    if pronta:
        # Os trabalhos são o último passo: com todos lá, não há o que refazer.
        dona=people.pick(people.everywhere()[pronta],'Produto')
        if tx(lambda c:access.aberta(c,lambda:c.execute('SELECT count(*) n FROM sector_works').fetchone()['n']),pronta,dona)>=len(k['trabalhos']):return False
    chefe=next((r['person'] for f in people.everywhere().values() for r in f.rows if r['responsibility']=='Produto' and tx(lambda c:c.execute('SELECT lab_instance() ok').fetchone()['ok'],f.project,r['person'])),None)
    if not chefe:print('fábricas de exemplo: ninguém administra esta instância');return False
    def nasce(c):
        F=people.create_factory(c,chefe,k['nome'],k['ramo'],None,k['sobre'],k['ramo'])
        for f,n in k['gente'].items():people.link(c,F,people.add_person(c,F,n),f,lead=True)
        return F
    F=pronta or tx(nasce);P={r['responsibility']:r['person'] for r in people.everywhere()[F].rows if r['responsibility']}
    # Quem monta a fábrica é a administração da instância. As pessoas ficam com o perfil de quem trabalha nela.
    dona=chefe;go=lambda area,op,who=dona,**a:evo.call(F,who,area,op,a);W=lambda area,fn,who=dona:evo.within(F,who,area,fn)
    # As seis regras, escritas por uma pessoa e aprovadas por outra.
    def regra(who,**a):
        def fn(c):people.enter(c,F,P[who]);return catalog.run(c,F,P[who],catalog.Action(**a))
        return tx(fn)
    feitas=tx(lambda c:c.execute("SELECT count(*) n FROM ledger WHERE kind='approval'").fetchone()['n'],F,P['Produto'])
    if not feitas:
      for a,t in {'global':'Responder em português simples','metamodelo':'pedido','fisico':'item.id → pedido.id','codigo':'Validar antes de gravar',**k['regras']}.items():regra('QA',op='approve',id=regra('Produto',op='start',first=a,lines=t)['id'],text='Conferido para o exemplo')
    U=tx(lambda c:str(c.execute("SELECT id FROM nodes WHERE kind='Unidade' AND NOT archived ORDER BY id LIMIT 1").fetchone()['id']),F,dona);lugares=[]
    # A estrutura inicial traz setores genéricos: aqui ficam só os do ramo.
    velhos=tx(lambda c:[str(r['id']) for r in c.execute("SELECT id FROM nodes WHERE kind='Setor' AND NOT archived AND name<>ALL(%s)",([s['nome'] for s in k['setores']],)).fetchall()],F,dona)
    tem=lambda area,tipo,nome:next((i['id'] for i in W(area,lambda x:list(x.items(tipo).values())) if (i.get('spec') or i).get('titulo')==nome or i['nome']==nome),None)
    setor=lambda nome:tx(lambda c:(c.execute("SELECT id::text id FROM nodes WHERE kind='Setor' AND name=%s",(nome,)).fetchone() or {}).get('id'),F,dona)
    for s in k['setores']:
        if not setor(s['nome']):go('Estrutura','create',kind='Setor',parent=U,name=s['nome'],owner=P[s['chefe']],substitute=P[s['sub']])
        sid=setor(s['nome']);lugares.append(sid);ja=W(roster.AREA,lambda x:{r['name']:a for a,r in roster.roster(x.c,x.org,x.project).items()})
        novo=lambda nome,funcao,nivel='Executor',boss='':ja.get(nome) or go(roster.AREA,'create',name=nome,function=funcao,level=nivel,human=P[s['chefe']],superior=boss,node=sid,duties='Trabalhar no setor '+s['nome'],limits='Não publica nem altera sistemas',skills='Exemplo',ativar=True)['id']
        boss=novo('Coordenação de '+s['nome'],'Líder técnico','Orquestrador');A=[novo(n,f,boss=boss) for n,f in s['agentes']];rev=novo(*s['revisor'],boss=boss)
        E=[dict(nome='pedido',descricao='O pedido')];forma=dict(tipo='texto',itens=[dict(texto='mínimo de letras: 20',confere='regra',regra='minimo_letras',valor=20)])
        def equipe(x):
            r=equipes.pool(x);q=dict(versao=1,nome=formato.apelido(s['equipe']),titulo=s['equipe'],objetivo=s['nome']+': '+s['equipe'].lower(),entradas=E,agentes=[equipes.do_agente(x,roster.ahead(r[a]),f'agente-{n}') for n,a in enumerate(A,1)],tarefas=[dict(apelido=formato.apelido(n)[:40],nome=n,descricao=d,agente=f'agente-{a+1}',saida=forma,**(dict(contexto=[formato.apelido(s['tarefas'][i-1][0])[:40]]) if i else {})) for i,(n,d,a) in enumerate(s['tarefas'])]);return formato.texto(formato.canonica(q))
        if s['equipe'] and not tem(equipes.AREA,'equipe',s['equipe']):
            i=go(equipes.AREA,'importar',yaml=W(equipes.AREA,equipe),reusar=True)['id']
            # O exemplo já nasce em uso. Numa fábrica de verdade, a equipe só entra em uso depois de um teste.
            W(equipes.AREA,lambda x:(e:=x.get('equipe',i)) and x.save('equipe',dict(e,estado='Ativa',setor=sid,responsavel=P[s['chefe']],ativo={a:e[a] for a in ('version','spec','agentes','hash','nome')}),'ativar equipe'))
        if s.get('fluxo') and not tem(fluxos.AREA,'fluxo',s['fluxo']):
            n,d,a=s['tarefas'][0];q=dict(versao=1,nome=formato.apelido(s['fluxo']),titulo=s['fluxo'],campos=[dict(nome='pedido',descricao='O pedido',entrada=True),dict(nome='texto',descricao='Texto pronto')],nos=[dict(id='inicio',tipo='inicio',nome='Início',gatilhos=['manual']),dict(id='fazer',tipo='tarefa',nome=n,agente=A[a],descricao=d,le=['pedido'],escreve=['texto'],depois=['inicio'],saida=forma),dict(id='fim',tipo='fim',nome='Fim',depois=['fazer'])],casos=[dict(nome='Caminho comum',entradas=[dict(nome='pedido',valor='Pedido de exemplo')],passa_por=['fazer','fim'])])
            i=go(fluxos.AREA,'salvar',yaml=fluxo.texto(fluxo.canonica(q)))['id'];go(fluxos.AREA,'publicar',id=i,base=1);W(fluxos.AREA,lambda x:x.save('fluxo',dict(x.get('fluxo',i),setor=sid,responsavel=P[s['chefe']]),'mudar setor'))
        if W(percurso.AREA,lambda x:sid in x.items('padrao')):continue
        go(percurso.AREA,'padrao',setor=sid,itens=s['padrao'],desejaveis='',tolerancia=0,voltas=2,revisores=[rev],horas=48,aceite='pessoa',risco='Médio',orquestrador=boss,assuntos=s['assuntos'])
        for n,t,e in s.get('casos',[]):go(percurso.AREA,'caso',setor=sid,nome=n,texto=t,espera=e)
    for i in velhos:
        try:go('Estrutura','archive',id=i)
        except Exception as e:print('exemplo: setor inicial continua',getattr(e,'detail',e))
    if not W(percurso.AREA,lambda x:x.items('regra')):go(percurso.AREA,'regra',nome='Pedidos do portal para '+k['setores'][0]['nome'],de='portal',contem=k['setores'][0]['assuntos'],setor=lugares[0],confirma=False)
    feitos=tx(lambda c:[r['titulo'] for r in access.aberta(c,lambda:c.execute('SELECT titulo FROM sector_works').fetchall())],F,dona)
    for t,x_,rota in k['trabalhos']:
        if t not in feitos:go(percurso.AREA,'novo',who=P['Produto'],titulo=t,texto=x_,**dict(zip(('setor','depois','fim'),[lugares[r] for r in rota])))
    return True
