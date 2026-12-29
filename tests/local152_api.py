# Dentro da API: os três servidores do Mac, o mesmo caminho dos provedores.
import escolha,local_ai
def local(prov,**k):return op('create',provider=prov,account=f'mac {uuid.uuid4().hex[:4]}',expires='2030-01-01',**k)['id']
def libera(i,m,jobs=('Análise',),**k):return op('liberar',id=i,modelo=m,trabalhos=list(jobs),origem='Página do modelo',licenca='Apache-2.0',lido=True,**k)
def prova(i,m):
    v=op('provar',id=i,modelo=m);assert 'Conferindo' in v['texto']
    for _ in range(60):
        time.sleep(.5);r=item(i)
        if 'Conferindo' not in (r['last'] or ''):return r
    raise AssertionError(r['last'])
VER={'Ollama':'0.9.9-contrato','LM Studio':'','llama.cpp':'b1-contrato'};CTX={'Ollama':40960,'LM Studio':40960,'llama.cpp':8192};I={}
F1=[dict(nome='somar',descricao='Soma',parametros=dict(type='object',properties=dict(a=dict(type='integer')),required=['a'])),dict(nome='buscar',descricao='Busca',parametros=dict(type='object',properties=dict(termo=dict(type='string')),required=['termo']))]
SX=dict(type='object',properties=dict(titulo=dict(type='string'),nota=dict(type='integer')),required=['titulo','nota'],additionalProperties=False)
go=lambda i,p,**k:chamada.chamar(A,OWNER,i,p,{},k.pop('klass','Interna'),**k)
P=lambda m,t,**k:conversa.Pedido(m,'Você ajuda no ensaio.',[dict(papel='pessoa',texto=t)],**{'teto':200,**k})
if FASE=='ligado':
    for prov in VER:
        i=I[prov]=local(prov);v=op('conferir',id=i);assert v['ok'],v;r=item(i);assert r['local'] and r['versao']==VER[prov] and r['teto'] is None and r['situacao']=='Verificada' and '7 modelo' in v['texto'],r
        L={m['id']:m for m in op('modelos',id=i)['itens']};b=L['bom:8b'];assert b['contexto']==CTX[prov] and b['tamanho']==5200000000 and b['cabe']['situacao']=='cabe',b
        if prov!='llama.cpp':assert b['capacidades']['ferramentas'] and not b['capacidades']['imagem'] and L['olho:8b']['capacidades']['imagem'] and L['vetor:567m']['capacidades']['embedding']
        if prov=='Ollama':assert b['licenca']=='Apache License 2.0'
        no(409,'origem e a licença',lambda:op('liberar',id=i,modelo='bom:8b',trabalhos=['Análise']));no(409,'aceita o risco',lambda:libera(i,'gigante:70b'));no(422,'não está na lista',lambda:libera(i,'outro'))
        libera(i,'bom:8b',contexto=8000);libera(i,'vetor:567m',('Embeddings',));libera(i,'lento:8b',('QA',));libera(i,'calmo:8b',('Revisão',));libera(i,'sumiu:8b',('Programação',));libera(i,'gigante:70b',('Raciocínio complexo',),risco=True)
        r=prova(i,'bom:8b');m=next(m for m in r['modelos'] if m['modelo']=='bom:8b');C=m['capacidades'];assert r['situacao']=='Verificada' and any(c.startswith('resposta em formato fixo: sim, testado') for c in C) and any(c.startswith('ferramentas: sim, '+('testado' if prov=='llama.cpp' else 'informado')) for c in C),C
        assert 'vetor de 4' in prova(i,'vetor:567m')['last'] or prov=='llama.cpp'
        ok(f'{prov}: descoberta, versão, memória, licença exigida e capacidades com a origem de cada resposta')
        a=go(i,P('bom:8b','Olá'));assert 'Olá' in a['texto'] and a['consumo']['medido'] and not any(a['valor'].values()),a
        got=[];a=go(i,P('bom:8b','Olá em partes'),mostra=got.append);assert ''.join(got)==a['texto'] and len(got)>2 and a['consumo']['entrada']==30
        a=go(i,P('bom:8b','Use',ferramentas=F1));assert len(a['pedidos'])==2;M=[dict(papel='pessoa',texto='Use'),dict(papel='modelo',texto='',pedidos=a['pedidos'],bruto=a['bruto']),dict(papel='ferramenta',resultados=[dict(id=c['id'],nome=c['nome'],texto='feito '+c['nome']) for c in a['pedidos']])];a=go(i,conversa.Pedido('bom:8b','',M,ferramentas=F1));assert 'feito somar' in a['texto'] and a['parada']=='fim'
        assert [c['nome'] for c in go(i,P('bom:8b','Use',ferramentas=F1,escolha='buscar'))['pedidos']]==['buscar'] and not go(i,P('bom:8b','Use',ferramentas=F1,escolha='nenhuma'))['pedidos'] and any('não obriga' in n for n in go(i,P('bom:8b','Use',ferramentas=F1,escolha='obrigatoria'))['avisos'])
        assert go(i,P('bom:8b','Nota',esquema=SX))['estruturado']['nota']==1;V=go(i,conversa.Pedido('vetor:567m',vetores=['um','dois três']));assert len(V['vetores'])==2 and len(V['vetores'][0])==4 and V['consumo']['entrada']==14
        try:go(i,P('sumiu:8b','x'));raise AssertionError
        except conversa.Falha as e:assert e.tipo=='modelo' and e.tentativas==1,(e.tipo,e.tentativas)
        op('ajustar',id=i,tempo=5,simultaneos=1)
        try:go(i,P('lento:8b','x'),dormir=lambda s:None);raise AssertionError
        except conversa.Falha as e:assert e.tipo=='tempo',e.tipo
        op('ajustar',id=i,tempo=600);no(422,'de 5 a 600',lambda:op('ajustar',id=i,tempo=601))
        ok(f'{prov}: conversa, partes, duas ferramentas, formato fixo, vetores, modelo ausente e demora')
    t0=time.time();T=[threading.Thread(target=go,args=(I['Ollama'],P('calmo:8b',f'pedido {n}'))) for n in range(3)];[t.start() for t in T];[t.join() for t in T];assert time.time()-t0>4;ok('Três pedidos juntos: um por vez, os outros esperam')
    aba=op('list','IA · Local');assert aba['memoria'] and len(aba['guias'])==3 and len(aba['servidores'])==3 and all(m['cabe']['situacao'] in ('cabe','aperta') for m in aba['sugestoes']['modelos']);no(403,'Conexões',lambda:op('create','IA · Local'))
    # Dado Sensível: há provedor externo pronto, barato e até aprovado para a classe mais alta.
    ext=pronta('OpenAI',trabalhos=('Análise',));s=op('conferir',id=ext);assert s['ok'],s
    v=dict(name='OpenAI',purposes=['modelo'],max_class='Sensível',terms='lidos',training='não usa',retention='30 dias',suboperators='nenhum',region='outra',safeguards='contrato de ensaio',valid_until='2029-01-01',owner='Rui',evidence='ensaio de classe')
    f=op('vendor',SEC,**v)['id'];op('vendor_decide',SEC,who=RUI,id=f,result='aprovar',note='Lido no ensaio')
    el=lambda k:evo.within(A,OWNER,CON,lambda x:escolha.eleger(x,'Análise',k));r=el('Sensível');assert connections.local(r['conexao']) and any('só usa modelo deste Mac' in w for w in r['excluidos'].values()),r
    try:go(ext,P('contrato-1','Dado MARCA-SENSIVEL'),klass='Sensível');raise AssertionError
    except chamada.Recusa as e:assert 'não sai deste computador' in str(e),e
    print('DADOS',json.dumps(dict(A=A,I=I,ext=ext,RUI=RUI)))
else:
    D=json.loads(DADOS);A=D['A'];I=D['I'];RUI=D['RUI']
    for i in I.values():
        r=op('conferir',id=i);assert not r['ok'] and 'recusou a conexão' in r['texto'],r
    r=evo.within(A,OWNER,CON,lambda x:escolha.eleger(x,'Análise','Sensível'));assert connections.local(r['conexao']),r
    try:go(r['conexao']['id'],P('bom:8b','Dado MARCA-SENSIVEL'),klass='Sensível');raise AssertionError
    except conversa.Falha as e:assert e.tipo=='indisponivel',e.tipo
    r=evo.within(A,OWNER,CON,lambda x:escolha.eleger(x,'Análise','Interna'));assert connections.local(r['conexao']);ok('Com o servidor desligado, a escolha continua no modelo deste Mac: nada passa para o externo')
print('api OK')
