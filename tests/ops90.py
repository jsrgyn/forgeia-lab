"""Etapa 90 · certificado e degradação em papéis distintos; perfil Docker sem host nem implantação; capacidades segregadas."""
import uuid
import evo,personas88,ops90 as M
go,no=caller(M.AREA);P=personas88.AREA;tag=uuid.uuid4().hex[:5]
go('install',area_=P,pack='90')
for a in personas88.catalog('90'):r=go('exercise',area_=P,persona=a);assert r['nota']==100,(a,r)
a=go('report','Davi',event='Certificado vencendo ou vencido',text='Certificado do portal vence em cinco dias '+tag);b=go('report','Davi',event='Serviço degradado',text='Degradação após mudança recente na fila '+tag);print(a,b)
assert len({a['propoe'],a['revisa'],b['propoe'],b['revisa']})==4 and a['autoriza']!=b['autoriza'] and a['orientacao'] and b['orientacao']
must=M.PLAYBOOKS['Certificado vencendo ou vencido'][3];plan=dict(id=a['id'],steps='Gerar o certificado na autoridade interna e trocar na janela',rollback='Manter o certificado atual enquanto válido',env='staging')
no(422,'não cobre','plan','Davi',**plan,covered=must[:1]);go('plan','Davi',**plan,covered=must);no(403,'não revisa','review','Davi',id=a['id'],result='aprovar',note='revisão própria')
go('review','Carla',id=a['id'],result='aprovar',note='Plano completo');card=lambda:next(c for c in go('list','Rui')['sections'][1]['cards'] if c['key']==a['id']);h=card()['actions'][0]['extra']['hash']
no(403,'','authorize','Davi',id=a['id'],hash=h);no(409,'mudou','authorize','Rui',id=a['id'],hash='x');assert 'manual' in go('authorize','Rui',id=a['id'],hash=h)['execucao'];go('result','Davi',id=a['id'],outcome='funcionou',note='Conferido em homologação fictícia');assert card()['badge']=='Concluído'
# Perfil Docker, mesmo com todas as concessões possíveis, não alcança host nem implantação.
agent=next(iter(go(area_='Personalidades e especializações')['agents']));go('assign',area_=P,personas=['docker-especialista','ia-observabilidade'],target='Agente',value=agent)
for t in ('ler:configuração','propor:configuração'):go('grant',area_=P,agent=agent,tool=t,env='simulation')
assert go('capability',tool='ler:configuração',agent=agent,env='simulation')['permitido'] and not go('capability',tool='ler:configuração',agent=agent,env='production')['permitido']
for t in M.HUMAN:
    assert not go('capability',tool=t,agent=agent)['permitido'],t;no(422,'Ferramenta fora','grant',area_=P,agent=agent,tool=t,env='simulation')
# Metadados não abrem conteúdo: cada capacidade precisa de concessão própria; orçamento e fornecedor só pessoas de Produto.
go('grant',area_=P,agent=agent,tool='investigar:fonte restrita',env='simulation',on=False);go('grant',area_=P,agent=agent,tool='ler:metadados de trace',env='simulation')
assert go('capability',tool='ler:metadados de trace',agent=agent)['permitido'] and not go('capability',tool='investigar:fonte restrita',agent=agent)['permitido']
assert go('capability','Ana',tool='aprovar:fornecedor')['permitido'] and not go('capability','Davi',tool='aprovar:fornecedor')['permitido'] and not go('capability','Rui',tool='alterar:orçamento')['permitido'] and not go('capability','Davi',tool='implantar:produção')['permitido']
assert not any(tag in str(c) for c in go('list','Bia','Boreal')['sections'][1]['cards']);print('ops90 OK')
