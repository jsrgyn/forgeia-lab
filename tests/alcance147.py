"""Pastas, miniatura e números do início respeitam alcance, sensibilidade e permissão de custo. Só em instância descartável.
Uso: . ./engine.sh; python3 -B tests/alcance147.py <instância>"""
import sys
from apoio123 import *
import arquivos138 as T
INSIDE=r'''
demand('D01');demand('D03','Compras')
def ida(who,nome,raw,**k):
    s,r=envia(who,nome,raw,**k);assert s==200,(nome,s,r);return r['id']
foto=ida('Íris','foto.png',X['foto.png'],demanda='D01');nota=ida('Íris','nota.txt',X['nota.txt'],demanda='D01');compra=ida('Íris','compras.txt',b'compras da horta',demanda='D03')
r=arq('dono','enviar',nome='segredo.png',conteudo=b64(X['foto.png']+b' '),chave=uuid.uuid4().hex,demanda='D01',sensibilidade='Restrita');assert r[0]==200,r;segredo=r[1]['id']
def anda(who,pasta=''):
    d=quer(who,'pastas',**({'pasta':pasta} if pasta else {}));out=[]
    for i in d['itens']:
        assert quer(who,pasta=i['pasta'])['total']==i['arquivos'],(who,i);out.append((i['nome'],i['arquivos']))
        if i['tipo']!='demanda':out+=anda(who,i['pasta'])
    return out
# Cada pessoa soma o que a própria lista mostra. O setor do outro não aparece nem como pasta vazia.
vistas={w:dict(total=quer(w)['total'],topo={i['nome']:i['arquivos'] for i in quer(w,'pastas')['itens']}) for w in ('dono','Ada','Beto','Íris')}
for w,v in vistas.items():assert sum(v['topo'].values())==v['total'],(w,v);anda(w)
assert 'Compras' in vistas['dono']['topo'] and 'Mudas' in vistas['dono']['topo'],vistas
assert 'Compras' not in vistas['Ada']['topo'],vistas['Ada'];assert 'Mudas' not in vistas['Beto']['topo'],vistas['Beto']
fora=next(i['pasta'] for i in quer('dono','pastas')['itens'] if i['nome']=='Mudas');assert quer('Beto',pasta=fora)['total']==0;r=arq('Beto','pastas',pasta=fora);assert r[0]==404 and 'Mudas' not in json.dumps(r[1],ensure_ascii=False),r
assert quer('Beto',ids=[foto,compra])['total']==1
assert next(i['arquivos'] for i in quer('Ada','pastas')['itens'] if i['nome']=='Mudas')<=3
ok('Pastas: cada pessoa vê só o seu alcance, e cada pasta soma o mesmo que a lista')
s,b,h=pega('Noé',foto,'miniatura');assert s==200 and b==X['foto.png'] and 'nosniff' in h['x-content-type-options'],s
for w,i in (('Beto',foto),('dono',segredo),('Noé',nota),('Ninguém',foto)):assert pega(w,i,'miniatura')[0] in (401,403,404),(w,i)
def atos(c):return [x['ato'] for x in c.execute('SELECT ato FROM file_events WHERE arquivo=%s',(foto,)).fetchall()]
antes=tx(atos,A,OWNER);pega('Noé',foto,'miniatura');assert tx(atos,A,OWNER)==antes
ok('Miniatura: só imagem interna e no alcance; não entra na trilha')
def agora(w,**k):return http(w,dict(op='agora',**k),None,'filas')
tudo=agora('dono');assert tudo[0]==200 and 'gasto' in tudo[1],tudo;assert agora('dono',extra=1)[0]==422
for w in ('Ada','Beto'):
    s,r=agora(w);assert s==200,(w,s,r);assert 'gasto' not in r and r['equipes']['cadastrados']<tudo[1]['equipes']['cadastrados'],(w,r);assert ('Compras' if w=='Ada' else 'Mudas') not in json.dumps(r,ensure_ascii=False),r
print('cadastrados',tudo[1]['equipes']['cadastrados'],{w:agora(w)[1]['equipes']['cadastrados'] for w in ('Ada','Beto')})
ok('Início: equipes e falhas no alcance; gasto só para quem vê o custo da fábrica inteira')
print('alcance147 OK')
'''
i=Instance(sys.argv[1])
if i.sql('select count(*) from people where owner')=='0':i.sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
r=i.python(T.PREPARO+'\nEX="{}"\n'+T.MIDIA+INSIDE,O=i.sql('select person from people where owner'));print(r);assert 'alcance147 OK' in r
