"""Etapa 163 · o que a revisão independente achou: gravação incerta, resposta que não se lê, compensação incerta, volta que refaria o efeito, subfluxo cancelado, saldo dividido, evento com um fluxo ruim, repetição e aprovação que podia ser pulada."""
import json,time,uuid
from datetime import timedelta
import atividades,backlog,corridas,designer,equipes,evo,ferramentas,fluxo,fluxos,formato,partidas,roster
exec(CORRIDAS)
FEZ=[];MODO={}
def fake(nome):
    def go_(u,a):
        def roda():
            FEZ.append((nome,a['texto']));m=MODO.get(nome)
            if m=='incerto':raise ferramentas.Negada('Caiu no meio.',incerto=True)
            return '{"outro":1,"mais":2}' if m=='torto' else 'feito'
        return roda
    return ferramentas.Ferramenta(nome,nome.replace('_',' ').capitalize(),'Ensaio',dict(type='object',properties=dict(texto=dict(type='string')),required=['texto'],additionalProperties=False),go_,risco=ferramentas.FORA,repetivel=False,trabalho=True)
ferramentas.PRONTAS=(*ferramentas.PRONTAS,fake('publicar_ensaio'),fake('desfazer_ensaio'));real=ferramentas.politica;ferramentas.politica=lambda m,t,k,o:('fazer',dict(motivos=[],nivel='Executar')) if 'ensaio' in t.nome else real(m,t,k,o)
TX=[dict(nome='texto',campo='texto')];OK1=dict(id='ok1',tipo='aprovacao',nome='Autorizar',depois=['inicio'],mostra=['texto']);PUB=dict(id='publica',tipo='ferramenta',nome='Publicar',depois=['ok1'],agente=B,ferramenta='publicar_ensaio',argumentos=TX);DES=dict(id='volta1',tipo='compensacao',nome='Despublicar',compensa='publica',agente=B,ferramenta='desfazer_ensaio',argumentos=TX)
CX=[dict(nome='texto',entrada=True),dict(nome='n',tipo='numero',inicial=0),dict(nome='x1'),dict(nome='x2')]
def desenho(nome,*nos,campos=CX,caso=None,**k):return dict(versao=1,nome=f'{nome}-{S}',campos=campos,nos=[ini,*nos],casos=[dict(nome='c',entradas=[A('texto','x')],**(caso or dict(passa_por=['publica'])))],**k)
def vivo(i,fn,quem='Ana'):return W(lambda x:(x.c.execute("UPDATE flow_runs SET estado='Executando' WHERE id=%s",(i,)),fn(x),x.c.execute("UPDATE flow_runs SET estado='Pausada' WHERE id=%s AND estado='Executando'",(i,))),quem)
def responde(i,k,como,texto,quem='Ana'):s=st(i)[k];vivo(i,lambda x:corridas.responde(x.c,x.org,x.project,quem,i,k,s['versao'],como,texto),quem)
def ate_publica(f,texto):i=comeca(f,texto=texto);segura(i);mao(i);responde(i,'ok1','aprovar','ok','Davi');return i
QUEBRA=dict(id='quebra',tipo='calculo',nome='Dividir',depois=['publica'],contas=[dict(campo='n',conta='1 / n')])
U=[k for k in CX if k['nome'] in ('texto','n')]
# 1 · Gravação incerta não vira falha comum: ninguém tenta de novo sozinho, e parar diz o que ficou sem conferir.
f=cria(desenho('incerto',OK1,dict(PUB,tentativas=3),end('publica'),campos=U[:1]));MODO['publicar_ensaio']='incerto';i=ate_publica(f,'um');mao(i);s=mao(i)['publica'];mao(i);assert len(FEZ)==1 and s['estado']=='Pessoa' and s['pedido']['opcoes']==list(corridas.INCERTO),(FEZ,s)
responde(i,'publica','responder',corridas.INCERTO[2]);mao(i);assert run(i)['estado']=='Parada' and 'Pode ter acontecido e ninguém conferiu: Publicar' in run(i)['motivo'] and len(FEZ)==1,run(i)['motivo'];ok('Gravação incerta espera uma pessoa e não se repete')
# 2 · Feito, mas a resposta não serve: não refaz e desfaz.
FEZ.clear();MODO['publicar_ensaio']='torto';f=cria(desenho('torto',OK1,dict(PUB,tentativas=3,escreve=['x1','x2']),dict(DES),dict(id='ver',tipo='aprovacao',nome='Ver',depois=['publica'],mostra=['x1','x2']),end('ver')));i=ate_publica(f,'dois')
for _ in range(4):mao(i)
assert FEZ==[('publicar_ensaio','dois'),('desfazer_ensaio','dois')] and run(i)['estado']=='Parada' and 'não devolveu os campos' in run(i)['motivo'],(FEZ,run(i)['motivo']);ok('Efeito feito com resposta ilegível não se repete e é desfeito')
# 3 · Compensação incerta: a pessoa consegue responder e a corrida termina.
FEZ.clear();MODO.clear();MODO['desfazer_ensaio']='incerto';X=cria(desenho('fora',OK1,PUB,QUEBRA,DES,end('quebra'),campos=U,caso=dict(termina='Parada',passa_por=['publica','volta1'])));i=ate_publica(X,'três')
for _ in range(4):mao(i)
assert st(i)['volta1']['estado']=='Pessoa' and run(i)['rumo'],st(i)['volta1'];responde(i,'volta1','responder',corridas.INCERTO[0]);mao(i);assert run(i)['estado']=='Parada' and len(FEZ)==2,(run(i)['estado'],FEZ);MODO.clear();ok('Compensação incerta não prende a corrida')
# 4 · Volta em laço não refaz o que já foi feito fora com os mesmos dados.
FEZ.clear();f=cria(desenho('laco',OK1,PUB,dict(id='mais',tipo='calculo',nome='Mais',depois=['publica'],contas=[dict(campo='n',conta='n + 1')]),dict(id='rot',tipo='roteador',nome='Rota',depois=['mais'],rotas=[dict(nome='falta',se='n < 3',volta_para='publica',vezes=5),dict(nome='deu',se='n >= 3')]),end('rot:deu','rot:nenhuma',quando='qualquer'),campos=U));i=ate_publica(f,'quatro')
for _ in range(8):mao(i)
assert run(i)['estado']=='Concluída' and FEZ==[('publicar_ensaio','quatro')] and run(i)['dados']['n']['valor']==3,(run(i)['estado'],FEZ);ok('Laço não repete a gravação externa')
# 5 · Subfluxo cancelado junto com o fluxo de cima desfaz o que fez; o teto dele conta como reservado.
FEZ.clear();f=cria(desenho('filho',OK1,PUB,dict(id='ok2',tipo='aprovacao',nome='Conferir',depois=['publica'],mostra=['texto']),DES,end('ok2'),campos=U[:1]));p=cria(dict(versao=1,nome='mae-'+S,campos=U[:1],nos=[ini,dict(id='chama',tipo='subfluxo',nome='Chamar',fluxo='filho-'+S,depois=['inicio'],entradas=TX),end('chama')],casos=[dict(nome='c',entradas=[A('texto','x')],passa_por=['chama'])]));m=comeca(p,texto='cinco');segura(m);i=mao(m)['chama']['sub'] or st(m)['chama']['sub'];segura(i);mao(i)
g=W(lambda x:corridas.gasto(x,corridas.linha(x,m)));assert g[2]==0,('teto do subfluxo não ficou reservado',g);responde(i,'ok1','aprovar','ok','Davi');mao(i);assert mao(i)['ok2']['estado']=='Pessoa' and len(FEZ)==1
W(lambda x:(corridas.cancela(x,corridas.linha(x,m,True),'fim do teste'),x.c.execute("UPDATE flow_runs SET estado='Pausada' WHERE id=%s AND estado='Executando'",(i,))))
for _ in range(3):mao(i)
assert run(m)['estado']=='Cancelada' and run(i)['estado']=='Cancelada' and FEZ==[('publicar_ensaio','cinco'),('desfazer_ensaio','cinco')],(run(i)['estado'],FEZ);ok('Subfluxo cancelado desfaz o que fez, e o teto dele fica reservado')
# 6 · O que mudou no meio da volta do executor não é atropelado por uma leitura antiga.
f=cria(dict(versao=1,nome='velha-'+S,campos=U[:1],nos=[ini,dict(id='pago',tipo='espera',nome='Esperar',depois=['inicio'],evento='chegou '+S),end('pago')],casos=[dict(nome='c',entradas=[A('texto','x')],passa_por=['pago'])]));i=comeca(f,texto='a');ate(i,lambda r,T:T['pago']['estado']=='Tempo');segura(i);go('evento',nome='chegou '+S,chave='k',dados={})
def velha(x):
    r=corridas.linha(x,i,True);S_=corridas.etapas(x,i,True);a=next(dict(s) for s in S_ if s['no']=='pago');corridas.recomeca(x,a);corridas.recolhe(x,r,S_,corridas.nos(r),corridas.agora())
W(velha);assert st(i)['pago']['estado']=='Espera',st(i)['pago'];W(lambda x:corridas.cancela(x,corridas.linha(x,i,True),'fim'));ok('Leitura antiga não conclui uma etapa que já voltou')
# 8 · Ramos que começam juntos dividem o teto em vez de parar.
T_=lambda k:dict(id=k,tipo='tarefa',nome=k,agente=ana,descricao='Escreva sobre {texto}',le=['texto'],escreve=['s'+k],depois=['parte'],saida=dict(itens=[dict(texto='x',confere='regra',regra='minimo_letras',valor=5)]))
f=cria(dict(versao=1,nome='ramos-'+S,campos=[U[0],*[dict(nome='s'+k) for k in ('r1','r2','r3')]],limites=dict(gasto=1),nos=[ini,dict(id='parte',tipo='divisao',nome='Dividir',depois=['inicio']),T_('r1'),T_('r2'),T_('r3'),dict(id='junta',tipo='juncao',nome='Juntar',depois=['r1','r2','r3']),end('junta')],casos=[dict(nome='c',entradas=[A('texto','x')],passa_por=['r1','r2','r3'])]));i=comeca(f,texto='Férias');fim(i,240);ok('Três ramos com teto 1 terminam')
# 9 · Um fluxo que não pode começar não derruba o evento nem os outros.
def nasce(nome,**k):return cria(dict(versao=1,nome=nome+'-'+S,campos=[dict(nome='valor',tipo='numero',entrada=True,**k)],nos=[dict(id='inicio',tipo='inicio',nome='Início',gatilhos=['evento'],evento='nota '+S),end('inicio')],casos=[dict(nome='c',entradas=[A('valor',1)],passa_por=['fim'])]))
bom=nasce('bom',inicial=1);ruim=nasce('ruim');r=go('evento',nome='nota '+S,chave='N1',dados={});assert len(r['comecaram'])==1 and len(r['nao_comecaram'])==1 and W(lambda x:any(e['nome']=='nota '+S for e in x.items('sinal').values()));v=go('list');assert 'Não começou sozinho' in str(v)
r=go('evento',nome='nota '+S,chave='N2',dados=dict(valor=3));assert len(r['comecaram'])==2 and not W(lambda x:x.items('falha')[ruim['id']]['motivo']);ok('Evento fica gravado e os outros fluxos começam; o motivo aparece no cartão')
# 10 · Quem aprovou não repete como quem pede; fluxo pausado não repete.
f=cria(dict(versao=1,nome='rep-'+S,campos=U[:1],nos=[ini,OK1,dict(id='meio',tipo='divisao',nome='Meio',depois=['ok1']),end('meio')],casos=[dict(nome='c',entradas=[A('texto','x')],passa_por=['meio'])]));i=comeca(f,texto='a');espera(i,'ok1');decide(i,'ok1');fim(i);no(409,'Você aprovou','repetir','Davi',id=i,no='meio');go('situacao',id=f['id'],base=1,acao='pausar');no(409,'pausado','repetir',id=i,no='meio');ok('Repetir não vira aprovação do próprio pedido nem corre fluxo pausado')
# 12 · Publicação recusa etapa de risco que escapa da aprovação ou manda para fora o que ninguém viu.
D_=dict(id='vale',tipo='decisao',nome='Vale?',depois=['inicio'],se='texto = "a"');r=go('conferir',desenho=desenho('pula',D_,dict(OK1,depois=['vale:sim']),dict(PUB,depois=['ok1','vale:nao']),end('publica'),campos=U[:1]));assert any('ponha uma aprovação antes' in z for z in r['frases']),r['frases']
r=go('conferir',desenho=desenho('cega',dict(OK1,mostra=[]),PUB,end('publica'),campos=U[:1]));assert any('não mostra tudo' in z for z in r['frases']) or not r['pronto'],r['frases'];r=go('conferir',desenho=desenho('cega2',dict(OK1,mostra=['n']),PUB,end('publica'),campos=U));assert any('não mostra tudo' in z for z in r['frases']),r['frases']
r=go('conferir',desenho=desenho('certa',D_,dict(OK1,depois=['vale:sim']),dict(PUB,depois=['ok1']),end('publica','vale:nao',quando='qualquer'),campos=U[:1]));assert not any('aprovação' in z for z in r['frases']),r['frases'];ok('Aprovação pulada e dado que a pessoa não viu são acusados; o desenho certo passa')
print('Etapa 163, revisão: tudo certo')
