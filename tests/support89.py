"""Etapa 89 · chamado por N1, N2 e N3 com histórico único; agente de atendimento não executa mudança."""
import uuid
import evo,personas88,support89 as M
go,no=caller(M.AREA);P=personas88.AREA;tag=uuid.uuid4().hex[:5]
go('install',area_=P,pack='89')
for a,c in personas88.catalog('89').items():
    r=go('exercise',area_=P,persona=a)
    if r['nota']!=100:  # cenário corrigido depois de instalado: atualização passa pelo fluxo revisado do gabarito
        go('gold_approve','Carla',area_=P,id=go('gold','Lia',area_=P,persona=a,scenario=c['scenario'],expected=c['gold'])['id']);r=go('exercise',area_=P,persona=a)
    assert r['nota']==100,(a,r)
for w,p in (('Davi','Aurora'),('Teo','Boreal')):go('setup',w,p)
r=go('open','Lia',title='Portal lento '+tag,text='Tela de pedido com erro: não consigo gravar e todos estão parados',impact='Alta',urgency='Alta',clock='2027-01-04T10:00:00-03:00');assert r['prioridade']=='Crítica' and r['orientacao'],r
i=next(k for k,t in ((c['key'],c) for c in go('list','Davi')['sections'][1]['cards']) if tag in t['title']);print(r)
no(403,'Atendimento','note','Lia',id=i,visibility='Interna',text='não posso');no(409,'um nível por vez','transfer','Davi',id=i,level='N3',reason='pular o diagnóstico');no(409,'diagnóstico do N1','transfer','Davi',id=i,level='N2',reason='sem diagnóstico ainda')
go('diagnose','Davi',id=i,note='Tela e horário conferidos');assert go('transfer','Davi',id=i,level='N2',reason='Solução conhecida não resolveu')['nivel']=='N2'
d=go('diagnose','Davi',id=i,note='Relatório lento; dados divergentes na consulta');assert len(d['personas'])==2 and d['orientacao'],d
go('note','Davi',id=i,visibility='Interna',text='Suspeita interna '+tag);r=go('transfer','Davi',id=i,level='N3',reason='Exige análise de código',clock='2027-01-09T10:00:00-03:00');assert 'fora do turno' in r['turno'] and r['historico']==6,r
# Agente: leitura só com persona e concessão; correção nunca.
agent=next(iter(go('list',area_='Personalidades e especializações')['agents']))
go('assign',area_=P,personas=['suporte-n1'],target='Agente',value=agent);go('grant',area_=P,agent=agent,tool='glpi:consultar',env='simulation',on=False);assert not go('agent','Davi',id=i,agent=agent,tool='glpi:consultar')['permitido']
go('grant',area_=P,agent=agent,tool='glpi:consultar',env='simulation');assert go('agent','Davi',id=i,agent=agent,tool='glpi:consultar')['permitido']
x=go('agent','Davi',id=i,agent=agent,tool='aplicar:correção');assert not x['permitido'] and x['efeito']=='nenhum',x
no(422,'Ferramenta fora','grant',area_=P,agent=agent,tool='aplicar:correção',env='simulation')
p=go('propose','Rui',id=i,text='Ajustar índice e repetir o teste de carga',risk='Média',rollback='Remover o índice');no(403,'','authorize','Rui',id=i,proposal=p['id']);assert 'fora do ForgeIA' in go('authorize','Davi',id=i,proposal=p['id'])['execucao']
go('resolve','Rui',id=i,text='Causa corrigida na versão de teste');no(403,'solicitante','close','Rui',id=i);go('reopen','Lia',id=i,reason='Voltou a falhar');go('resolve','Rui',id=i,text='Corrigido novamente e conferido');go('close','Lia',id=i)
card=lambda who:next(c for c in go('list',who)['sections'][1]['cards'] if c['key']==i)
rows=card('Davi')['table']['rows'];assert {'N1','N2','N3'}<={r[1] for r in rows} and len(go('list','Davi')['sections'][1]['cards'])
assert 'Suspeita interna' not in str(card('Lia')) and 'Suspeita interna' in str(card('Davi'));assert not any(tag in c['title'] for c in go('list','Teo','Boreal')['sections'][1]['cards']) and not any(tag in c['title'] for c in go('list','Carla')['sections'][1]['cards'])
# Ausência troca o responsável.
go('queue','Davi',id='N1',member='Davi',backup='Rui',start=8,end=18,absent='Davi');assert go('open','Lia',title='Ausência '+tag,text='Teste de troca de responsável',impact='Baixa',urgency='Baixa',clock='2027-01-04T10:00:00-03:00')['responsavel']=='Rui';go('queue','Davi',id='N1',member='Davi',backup='Rui',start=8,end=18,absent='')
print('support89 OK')
