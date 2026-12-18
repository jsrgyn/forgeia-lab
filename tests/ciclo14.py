from ciclo import Client
area='Pessoas e acesso'
a=Client('Ana',area)
l=Client('Lia',area)
l.read(403)
a.do('role',403,subject='Ana',role='Leitor')
a.do('invite',403,subject='Agente')
assert 'Aprovar entrega' not in next(r for r in a.read()['accounts'] if r['person']=='Ana')['effective']
a.post('catalog/Boreal',dict(op='get',id=1),403)
a.post('catalog/Boreal',dict(op='export',id=1),403)
a.do('revoke',subject='Lia')
l.read(401)
t=a.do('invite',subject='Lia')
assert l.post('session/invite',dict(token=t['convite']))['person']=='Lia'
a.post('session/invite',dict(token=t['convite']),403)
a.do('block',subject='Lia')
try:
    a.post('session/Lia',{},403)
finally:
    a.do('unblock',subject='Lia')
print('Acesso, administração, isolamento, sessão, convite único e bloqueio OK')

a.do('rule',409,subject='Administrador',action='Ler',unit='*',sector='*',classification='*',effect='Negar')
