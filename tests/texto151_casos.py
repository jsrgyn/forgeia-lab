# Suíte única do contrato de texto. `ALVOS` traz (nome, conexão, modelo) e o resultado esperado é o mesmo em todos.
import ensaio
F=[dict(nome='somar',descricao='Soma dois números',parametros=dict(type='object',properties=dict(a=dict(type='integer',minimum=2),b=dict(type='integer',minimum=3)),required=['a','b'])),dict(nome='buscar',descricao='Busca por texto',parametros=dict(type='object',properties=dict(termo=dict(type='string')),required=['termo']))]
E_=dict(type='object',properties=dict(titulo=dict(type='string'),nota=dict(type='integer',minimum=1)),required=['titulo','nota'],additionalProperties=False)
def fala(t):return dict(papel='pessoa',texto=t)
def peca(i,p,**k):return chamada.chamar(A,OWNER,i,p,{},'Interna',**k)
def igual(r,want,nome):assert (r['texto'],[(c['nome'],c['argumentos']) for c in r['pedidos']],r['parada'])==(want['texto'],[(c['nome'],c['argumentos']) for c in want['pedidos']],want['parada']),(nome,r,want)
def suite(ALVOS):
    for nome,i,m in ALVOS:
        P=lambda M,**k:conversa.Pedido(m,'Você ajuda no ensaio.',M,**{'teto':300,**k});quer=lambda M,T=[],esc='auto',X=None:ensaio.responde(M,T,esc,X,'Você ajuda no ensaio.')
        M=[fala('Quantas maçãs vêm em cada caixa? Ação, coração, útil.')];r=peca(i,P(M));igual(r,quer(M),nome);assert r['consumo']['entrada'] and r['consumo']['medido'] and r['tentativas']==1
        got=[];s=peca(i,P(M),mostra=got.append);igual(s,quer(M),nome+' em partes');assert ''.join(got)==r['texto'] and len(got)>2 and s['consumo']==r['consumo'],(nome,got[:3],s['consumo'],r['consumo'])
        # Duas ferramentas pedidas juntas, resultado de cada uma e texto final. Com e sem partes.
        for show in (None,lambda t:None):
            M=[fala('Some e busque')];r=peca(i,P(M,ferramentas=F),mostra=show);igual(r,quer(M,F),nome);assert len(r['pedidos'])==2 and r['parada']=='ferramenta'
            M=M+[dict(papel='modelo',texto=r['texto'],pedidos=r['pedidos'],bruto=r['bruto']),dict(papel='ferramenta',resultados=[dict(id=c['id'],nome=c['nome'],texto='resultado de '+c['nome']) for c in r['pedidos']])]
            r=peca(i,P(M,ferramentas=F),mostra=show);assert r['parada']=='fim' and 'com somar: resultado de somar, buscar: resultado de buscar' in r['texto'],(nome,r)
        M=[fala('Só busque')];r=peca(i,P(M,ferramentas=F,escolha='buscar'));assert [c['nome'] for c in r['pedidos']]==['buscar'],(nome,r);r=peca(i,P(M,ferramentas=F,escolha='nenhuma'));assert not r['pedidos'] and r['texto']
        M=[fala('Dê uma nota')];r=peca(i,P(M,esquema=E_));assert r['estruturado']==json.loads(quer(M,X=E_)['texto']) and r['correcoes']==0,(nome,r)
        ok(nome+': texto, partes, duas ferramentas, escolha de ferramenta e formato fixo com o mesmo resultado')
