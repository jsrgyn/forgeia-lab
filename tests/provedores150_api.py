# Parte de tests/provedores150.py que roda dentro da API.
from pathlib import Path
V=op('list');assert V['records']==[] and [f['id'] for f in V['fichas'] if not f.get('local')][-1]=='Compatível' and len([f for f in V['fichas'] if not f.get('local')])==11 and [f['id'] for f in V['fichas'] if f.get('local')]==['llama.cpp','LM Studio','Ollama'] and 'Simulador' not in str(V['fichas']) and 'Antigravity' not in json.dumps(V) and [p['nome'] for p in V['pessoais']]==['Codex com ChatGPT','Claude Code']
no(422,'Escolha um provedor',lambda:nova('Simulador'));no(422,'teto por mês',lambda:nova('OpenAI',teto=None));no(422,'validade precisa ser futura',lambda:nova('OpenAI',expires='2020-01-01'));no(422,'destino deste provedor é fixo',lambda:nova('OpenAI',nome='x.exemplo.com'))
no(422,'provedor OpenAI',lambda:nova('Compatível',nome='api.openai.com'))
TODOS=[f['id'] for f in V['fichas'] if not f.get('local')]
FRASE=dict(credencial='recusou a chave',permissao='não tem permissão',saldo='sem saldo',limite='pediu para esperar',indisponivel='não atendeu',lento='tempo limite',formato='lista de modelos');EST=dict(credencial='Recusada',permissao='Recusada',saldo='Sem saldo',limite='Limite atingido',indisponivel='Fora do ar',lento='Fora do ar',formato='Fora do ar')
done={}
def um(p):
    good=nova(p);r=op('conferir',id=good)
    if p==TODOS[0]:assert not r['ok'] and 'sem aprovação' in r['texto'],r
    aprova(good);r=op('conferir',id=good);v=item(good)
    if p=='Cohere':assert not r['ok'] and 'não oferece conferência sem custo' in r['texto'] and v['situacao']=='Não verificada',r
    else:assert r['ok'] and v['situacao']=='Verificada' and v['catalogo']['total']>=1,(p,r)
    # Resposta de verdade, com custo lançado.
    if p!='ElevenLabs':
        m='casa/contrato-1' if p=='OpenRouter' else 'contrato-1';no(404,'Libere o modelo',lambda:op('provar',id=good,modelo=m));op('liberar',id=good,modelo=m,trabalhos=['Análise'],contexto=9000,saida=900,preco_entrada=1,preco_saida=2,preco_cache=.1,fonte='Ensaio');r=op('provar',id=good,modelo=m);v=item(good)
        assert r['ok'] and 'Resposta de ensaio' in r['resposta'] and '100 tokens de entrada e 20 de saída' in r['texto'] and v['situacao']=='Verificada' and v['chamadas']==1 and v['impede']=='',(p,r,v);done[p]=v['gasto'];assert abs(v['gasto']-round((90+10*.1+20*2)/1e6,4))<1e-9
    for caso in FRASE:
        if caso=='lento':continue   # provado para todos, ao mesmo tempo, no fim
        i=nova(p,caso);r=op('conferir',id=i);v=item(i)
        if p=='Cohere':
            op('liberar',id=i,modelo='contrato-1',trabalhos=['Análise'],preco_entrada=1,preco_saida=2,fonte='Ensaio');r=op('provar',id=i,modelo='contrato-1');v=item(i)
        assert not r['ok'] and (FRASE[caso] in r['texto'] or p=='Cohere') and v['situacao']==EST[caso] and r['fazer'] and not (caso=='limite' and p!='Cohere' and '7 segundos' not in r['texto']),(p,caso,r,v['situacao'])
        if caso in ('credencial','saldo'):
            assert v['impede'];x=tx(lambda c:evo.Ctx(c,c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'],A,OWNER,CON,{},0,admin.log) and connections.blocked(evo.Ctx(c,None,A,OWNER,CON,{},0,admin.log),connections.get(c,i),''),A,OWNER);assert 'chave' in x or 'saldo' in x or 'verificada' in x,x
for p in TODOS:um(p);ok(p+': sucesso, 401, 403, saldo, 429 com espera, 5xx, formato inesperado')

def demora(p):
    i=nova(p,'lento')
    if p!='Cohere':o,a='conferir',dict(id=i)
    else:op('liberar',id=i,modelo='contrato-1',trabalhos=['Análise'],preco_entrada=1,preco_saida=2,fonte='Ensaio');op('ajustar',id=i,tempo=5);o,a='provar',dict(id=i,modelo='contrato-1')
    return i,tx(lambda c:admin.manage(c,A,OWNER,admin.Operation(area=CON,op=o,args=a,expected=access.version(c))),A,OWNER)
wait=[(p,*demora(p)) for p in TODOS];T=[threading.Thread(target=evo.finish,args=(r,)) for _,_,r in wait];[t.start() for t in T];[t.join(60) for t in T]
for p,i,_ in wait:v=item(i);assert v['situacao']=='Fora do ar' and 'tempo limite' in v['last'],(p,v['situacao'],v['last'])
ok('Demora: os 11 param no tempo limite, com a mensagem certa')

# Lista de modelos: desligado some, com data avisa, preço da lista entra sozinho.
i=nova('OpenAI');op('conferir',id=i);L=op('modelos',id=i,busca='')['itens'];assert [m['id'] for m in L]==['contrato-1','contrato-fim'];no(409,'já desligou',lambda:op('liberar',id=i,modelo='contrato-velho',trabalhos=['QA']));no(422,'não está na lista',lambda:op('liberar',id=i,modelo='inventado',trabalhos=['QA']))
op('liberar',id=i,modelo='contrato-fim',trabalhos=['QA']);v=item(i);assert 'desliga este modelo em 10/02/2027' in v['modelos'][0]['aviso'] and v['modelos'][0]['preco'].startswith('Custo desconhecido');r=op('provar',id=i,modelo='contrato-fim');assert not r['ok'] and 'desconhecido' in r['texto'],r
no(422,'de onde veio o preço',lambda:op('liberar',id=i,modelo='contrato-1',trabalhos=['QA'],preco_entrada=1,preco_saida=2))
i=nova('OpenRouter');op('conferir',id=i);op('liberar',id=i,modelo='casa/contrato-1',trabalhos=['QA']);assert 'USD 0.5 de entrada e 1.5 de saída' in item(i)['modelos'][0]['preco'];k=item(i)['modelos'][0]['id'];op('retirar',id=i,perfil=k);assert item(i)['modelos']==[];ok('Modelos: desligado não aparece, desligamento avisado, sem preço o teto barra, preço da lista do provedor aproveitado')

# Sem teto, sem termos ou com chave recusada, agente não usa.
def why(i,agent=''):
    def go(c):o=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'];return connections.blocked(evo.Ctx(c,o,A,OWNER,CON,{},0,admin.log),connections.get(c,i),agent)
    return tx(go,A,OWNER)
B,RB=crew('Fábrica Barco');j=nova('Groq',F=B);assert 'sem aprovação' in item(j,B)['impede'] and item(j,B)['fornecedor']['estado']=='Em revisão' and not item(j,B)['fornecedor']['decide']
no(403,'Função exigida',lambda:op('termos',F=B,id=j,result='aprovar',note='Eu mesma'));op('termos',F=B,who=RB,id=j,result='aprovar',note='Lido');assert 'não verificada' in item(j,B)['impede'];op('conferir',F=B,id=j);assert item(j,B)['impede']==''
def semteto(c):r=connections.get(c,i);r['teto']=None;admin.log(c,c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'],OWNER,CON,'ensaio',dict(item=r))
tx(semteto,A,OWNER);assert why(i)=='Defina o teto por mês desta conexão'
# Alcance por agente e lugar.
def gente(c):
    import escopos;o=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'];return [x['id'] for x in connections.places(c,o,A)]
P=tx(gente,A,OWNER);lugar=next(x for x in P if x.startswith('Lugar:'));op('ajustar',id=nova('Groq'),alcance=[lugar],teto='12,5',tempo=60);g=next(r for r in op('list')['records'] if r['alcance']);assert g['teto']==12.5 and g['ajustes']['tempo']==60 and g['alcance_texto']!='toda a fábrica';op('conferir',id=g['id']);assert 'fora do alcance' in why(g['id'],'');no(422,'Tempo limite',lambda:op('ajustar',id=g['id'],tempo=9999));no(422,'Lugar indisponível',lambda:op('ajustar',id=g['id'],alcance=['Lugar:x']));ok('Agente não usa conexão sem teto, sem termos, recusada ou fora do alcance')
# Exceção de pessoa única: explicada e registrada.
real=people.alone;people.alone=lambda c:True;C,_=crew('Fábrica Solo');j=nova('Mistral',F=C);f=item(j,C)['fornecedor'];assert f['decide'] and 'única pessoa' in f['excecao'];op('termos',F=C,id=j,result='aprovar',note='Li os termos');people.alone=real
x=tx(lambda c:c.execute("SELECT action,info FROM admin_log WHERE area=%s AND tipo='fornecedor' ORDER BY seq DESC LIMIT 1",(SEC,)).fetchone(),C,OWNER);assert 'sem segunda pessoa' in x['action'] and x['info']['excecao'];assert tx(people.alone) is False;ok('Pessoa única: a tela explica, e o registro guarda a exceção')
# Avisos em 50, 80 e 100% e parada no teto.
i=pronta('DeepSeek',teto=.001);op('conferir',id=i)
def aviso(c):return sorted(a['info']['at_pct'] for a in c.execute("SELECT info FROM admin_log WHERE area=%s AND tipo='alerta' AND info->>'title' LIKE %s",(fin112.AREA,'Conexão DeepSeek%')) )
Q=conversa.Pedido('contrato-1','',[dict(papel='pessoa',texto='oi')],teto=200);fim=''
for _ in range(9):
    try:chamada.chamar(A,OWNER,i,Q,{},'Interna')
    except chamada.Recusa as e:fim=str(e);break
assert 'passaria do teto' in fim and item(i)['gasto']<=.001,(fim,item(i)['gasto']);a=tx(aviso,A,OWNER);assert a==[50,80,100],a;ok(f'Teto: avisos em {a}% e nenhuma chamada além dele')
# Provedor novo só com a ficha.
Path('/tmp/f').mkdir(exist_ok=True);Path('/tmp/f/pomar.json').write_text(json.dumps(dict(id='pomar',nome='Pomar',versao=1,destino=dict(nome='api.pomar.test',caminhos=dict(modelos='/v2/catalogo',conversa='/v2/conversa')),modelos=dict(lista='itens',id='codigo',contexto='janela'),dados=dict(treino='Inventado',guarda='Inventada',treina='não'),termos='https://pomar.test/termos',conferido=dict(em='2026-12-29',paginas=['https://pomar.test/api'],por='Ensaio'))))
fichas.FICHAS.update(fichas.load('/tmp/f'));um('Pomar');ok('Provedor inventado entrou só com a ficha e passou nos mesmos casos')
for bad in (dict(familia='x'),dict(erros=dict(codigos=dict(a='b'))),dict(conferido={})):
    Path('/tmp/f/pomar.json').write_text(json.dumps({**dict(id='pomar',nome='Pomar',destino=dict(nome='api.pomar.test'),dados={},termos='',conferido=dict(em='2026-12-29',paginas=['x'])),**bad}))
    try:fichas.load('/tmp/f');raise SystemExit('ficha errada aceita')
    except ValueError:pass
print('DADOS'+json.dumps(dict(A=A,done=done)));print('api OK')
