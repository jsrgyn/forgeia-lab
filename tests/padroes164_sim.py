"""Etapa 164 · padrões prontos, debate, votação, divisão, mensagem entre agentes, persona por etapa, prazo na fila e o que cada agente acrescentou, na simulação."""
exec(GRUPOS)
# 1 · Partes puras: nada se perde ao cortar; convergência por regra.
for txt in ('a\nb\nc\nd\ne','um só','x'*900+'\n'+'y\n'*40,'\n\na\n\n'):
    for n in (2,3,10):P=colaborar.pedacos(txt,n);assert ''.join(P)==txt and len(P)<=n,(txt,n,P)
D=dict(participantes=[1,2,3],opcoes=['Sim','Não']);f=lambda *v:[dict(quem=str(i),fala=p and dict(posicao=p)) for i,p in enumerate(v)]
assert colaborar.resultado(D,f('Sim','sim ','Não'))=='Sim' and not colaborar.resultado(D,f('Sim','Não',None)) and not colaborar.resultado(dict(D,criterio='todos'),f('Sim','Sim','Não')) and not colaborar.resultado(D,f('Talvez','Talvez','Talvez'));ok('Corte sem perda; maioria e unanimidade por regra; quem falta não concorda e posição inventada não vale')
# 2 · O formato recusa o que não daria certo e devolve o mesmo arquivo.
def ruim(trecho,t):
    try:formato.canonica(dict(versao=1,nome='xis',entradas=[dict(nome='m')],agentes=A,tarefas=[t]))
    except Exception as e:assert trecho in str(getattr(e,'detail',e)),(trecho,e.detail)
    else:raise AssertionError(trecho)
db_=lambda **k:dict(apelido='dd',nome='D',descricao='Decida o que fazer',debate=dict(dict(participantes=[dict(agente='um'),dict(agente='dois')],opcoes=['A','B']),**k))
ruim('participantes ou mais',db_(participantes=[dict(agente='um')]));ruim('duas vezes',db_(participantes=[dict(agente='um')]*2));ruim('não está na equipe',db_(participantes=[dict(agente='um'),dict(agente='zzz')]));ruim('duas posições',db_(opcoes=['A']));ruim('de 1 a 5',db_(rodadas=9))
ruim('Use {m}',dict(apelido='dd',nome='D',descricao='Leia',agente='um',saida=dict(itens=[dict(texto='traz um ponto por linha')]),dividir=dict(entrada='m',partes=3)));ruim('entrega texto, Markdown',dict(apelido='dd',nome='D',descricao='Leia {m}',agente='um',saida=dict(tipo='json',campos=[dict(nome='a')],itens=[dict(texto='traz um ponto por linha')]),dividir=dict(entrada='m',partes=3)))
q=formato.canonica(dict(versao=1,nome='xis',agentes=A,tarefas=[db_()]));assert formato.canonica(q)==q and q['tarefas'][0]['agente']=='um';ok('Debate e divisão no arquivo da equipe, com recusa que diz o motivo')
# 3 · Todos os padrões rodam.
assert list(modelos_equipe.PADROES)==['Linha de produção','Gerente e especialistas','Autor e revisor','Painel de especialistas','Debate que converge','Votação','Dividir para juntar'] and all(p['quando'] and p['nao'] for p in modelos_equipe.PADROES.values())
E={};P={}
for k in modelos_equipe.PADROES:
    E[k]=go('modelo',modelo=k,titulo=f'{k} {S}')['id'];r=go('preparar',id=E[k]);assert str(r['falta']).startswith('Nada'),(k,r);P[k]=go('testar',id=E[k])['id']
for k,i in P.items():
    def fim(r,T):
        for n,t in T.items():
            if t['estado']=='Pessoa' and t['pedido']['faz']=='aprovar':responde(i,n,'aprovar')
        return r['estado']=='Concluída'
    T=anda(i,fim,400)
    if k=='Debate que converge':
        e=T['debate']['entrega'];txt=e['conteudo'];assert T['debate']['info']['acordo']=='Fazer em partes' and all(s in txt for s in ('## Acordo','Todos ficaram com: Fazer em partes','## Divergência','## Evidência','Rodada 2')) and len([1 for n in T if n.startswith('debate.1.')])==6 and e['modelo']=='sem modelo, por regra',txt
        prim=W(lambda x:x.c.execute('SELECT payload FROM jobs WHERE id=%s',(T['debate.1.1.1']['job'],)).fetchone())['payload']['tarefa'];seg=W(lambda x:x.c.execute('SELECT payload FROM jobs WHERE id=%s',(T['debate.1.2.1']['job'],)).fetchone())['payload']['tarefa'];assert not prim['entradas'] and len(seg['entradas'])==3
    if k=='Votação':assert T['voto']['info']['acordo']=='Fazer agora' and '2 de 3 ficaram com: Fazer agora' in T['voto']['entrega']['conteudo'] and 'Votação' in T['voto']['entrega']['conteudo']
    if k=='Dividir para juntar':
        L=[t for n,t in sorted(T.items()) if n.startswith('partes.1.')];assert len(L)==3 and ''.join(t['info']['troca']['material'] for t in L)==run(i)['entradas']['material'] and len({t['agente'] for t in L})==2 and T['partes']['entrega']['conteudo'].count('## Parte')==3
        J=W(lambda x:x.c.execute('SELECT payload FROM jobs WHERE id=ANY(%s)',([t['job'] for t in L],)).fetchall());assert sorted(j['payload']['tarefa']['descricao'].count('pedido') for j in J)==[2,2,2]
    ok(f'{k}: do modelo pronto à entrega')
c=go('contribuicao',id=P['Painel de especialistas']);assert len(c['agentes'])==4 and all('custo' in a for a in c['agentes']);ok('Cada agente com o que acrescentou ao resultado e ao custo')
print('padroes164 OK')
