"""Etapa 97 · saída bloqueada sem fornecedor aprovado, minimização, exceção vencida, assinatura inválida, conta revogada e titular."""
import base64,datetime as dt,json,uuid
import evo,sec97 as M,google83
from catalog import connect,dict_row
go,no=caller(M.AREA);tag=uuid.uuid4().hex[:6];D=lambda n:(dt.date.today()+dt.timedelta(n)).isoformat();within=lambda f,p='Aurora',w='Ana':evo.within(p,w,M.AREA,f)
# A marca nasce nesta rodada: basta procurar no que foi gravado depois daqui, sem varrer todo o histórico do laboratório.
with connect() as db:
    import backlog;c=db.cursor(row_factory=dict_row);backlog.context(c,'Aurora','Ana');inicio=c.execute('SELECT coalesce(max(seq),0) n FROM admin_log').fetchone()['n']
mark=f'PACIENTE-FICTICIO-{tag}';health=f'Diagnóstico fictício ZETA-{tag}'
for m in (mark,health):go('marker','Carla',value=m)
text=f'{mark}, {health}, cpf 111.222.333-44, fale com teste.{tag}@exemplo.invalid, tel (11) 98888-7777, cartão 4111 1111 1111 1111'
dest='Observador '+tag;send=lambda k='Pública',p='observabilidade':go('try_egress','Lia',destination=dest,purpose=p,payload=text,**{'class':k})
r=send();assert not r['ok'] and 'sem cadastro' in r['motivo'] and 'local' in r['alternativa'] and 'conteudo' not in r and r['classe']=='Pessoal',r
base=dict(name=dest,purposes=['observabilidade'],max_class='Pessoal',terms='Termo fictício 1.0',training='não usa',retention='30 dias',suboperators='nenhum',region='Brasil',safeguards='Cifra em trânsito e em repouso',valid_until=D(30),owner='Ana',evidence='Checklist fictício revisado')
v=go('vendor','Lia',**base)['id'];assert 'aprovação' in send()['motivo'];no(403,'','vendor_decide','Rui',id=v,result='aprovar',note='sem função');go('vendor_decide','Ana',id=v,result='aprovar',note='Revisão completa')
r=send();out=r['conteudo'];print(out,r['removidos']);assert r['ok'] and not any(k in out for k in (mark,health,'111.222','exemplo.invalid','98888','4111'))
assert 'Finalidade' in send(p='modelo')['motivo'] and 'acima do aprovado' in send('Sensível')['motivo']
# Vencimento, alteração do cadastro e revogação derrubam a autorização.
within(lambda x:x.save('fornecedor',dict(x.get('fornecedor',v),valid_until=D(-1)),'relógio do ensaio'));assert 'vencida' in send()['motivo'];go('vendor','Lia',**base);assert 'aprovação' in send()['motivo'];go('vendor_decide','Ana',id=v,result='aprovar',note='Nova revisão');assert send()['ok'];go('vendor_decide','Ana',id=v,result='revogar',note='Fim do contrato');assert not send()['ok']
w=go('vendor','Lia',**dict(base,name='Treina '+tag,training='usa'))['id'];no(409,'treina','vendor_decide','Ana',id=w,result='aprovar',note='tentativa')
# Marcadores não aparecem em nenhum registro posterior ao cadastro deles, nem em erro, fila ou relatório.
with connect() as db:
    import backlog;c=db.cursor(row_factory=dict_row);backlog.context(c,'Aurora','Ana');n=c.execute("SELECT count(*) n FROM admin_log WHERE seq>%s AND info::text LIKE %s AND coalesce(info->>'kind','')<>'marcador'",(inicio,f'%{tag}%')).fetchone()['n'];leak=c.execute("SELECT count(*) n FROM admin_log WHERE seq>%s AND (info::text LIKE %s OR info::text LIKE %s) AND coalesce(info->>'kind','')<>'marcador'",(inicio,f'%{mark}%',f'%{health}%')).fetchone()['n'];assert n>0 and leak==0,(n,leak)
a,_=within(lambda x:M.minimize(x,mark,True));b,_=within(lambda x:M.minimize(x,mark,True));c_,_=within(lambda x:(M.minimize(x,'joao@exemplo.invalid',True)),'Boreal','Bia');d_,_=within(lambda x:M.minimize(x,'joao@exemplo.invalid',True));assert a==b and mark not in a and c_!=d_
assert within(lambda x:M.clean(x,{'a':[mark,{'k':'token: abcdef123456'}]}))=={'a':['[marcador]',{'k':'[segredo]'}]}
# Google real sem fornecedor: bloqueio antes de abrir a credencial.
try:within(lambda x:google83.Client(x.c,x.org,x.project,dict(id='x',secret='x'),x.log,x.actor));raise AssertionError
except HTTPException as e:assert e.status_code==403 and 'Google Workspace' in e.detail,e.detail
# Pacote: ausência, indisponibilidade, achado, exceção pendente, vencida e assinatura.
dig='sha256:'+(uuid.uuid4().hex*2);chk=lambda:go('check','Rui',digest=dig)['motivos'];assert len(chk())==3
within(lambda x:[x.save('excecao',dict(k,until=D(-1)),'relógio do ensaio') for k in list(x.items('excecao').values()) if k['finding']=='FICT-1' and k['until']>=D(0)])   # rodada interrompida não deixa exceção vigente
sarif=json.dumps({'runs':[{'results':[]}]});osv=json.dumps({'results':[{'packages':[{'package':{'name':'lib-ficticia'},'vulnerabilities':[{'id':'FICT-1','database_specific':{'severity':'HIGH'}}]}]}]})
go('scan','Rui',kind='código',digest=dig,unavailable=True);assert 'Relatório de código indisponível' in chk();go('scan','Rui',kind='código',digest=dig,format='sarif',content=sarif);go('scan','Rui',kind='dependências',digest=dig,format='osv',content=osv);assert any('FICT-1' in m for m in chk());no(422,'formato','scan','Rui',kind='código',digest=dig,format='sarif',content='{}')
e=go('exception','Rui',finding='FICT-1',component='lib-ficticia',reason='Função afetada não é usada',mitigation='Atualizar na próxima janela',until=D(10))['id'];assert any('FICT-1' in m for m in chk());no(403,'','exception_decide','Rui',id=e,result='aprovar');go('exception_decide','Carla',id=e,result='aprovar');no(403,'','sign','Rui',digest=dig);assert chk()==['Pacote sem assinatura'],chk();go('sign','Davi',digest=dig);assert chk()==['nenhum']
within(lambda x:[x.save('excecao',dict(k,until=D(-1)),'relógio do ensaio') for k in list(x.items('excecao').values()) if k['finding']=='FICT-1']);assert 'exceção vencida' in chk()[0]
within(lambda x:x.save('assinatura',dict(digest=dig,env='simulation',signature=base64.b64encode(b'0'*70).decode()),'assinatura de teste inválida'));assert 'Assinatura inválida' in chk()
# Contas, revisão periódica e segredos.
g=dict(account='runner-'+tag,env='simulation',action='executar',resource='pipeline/frete');no(422,'curinga','grant','Ana',**dict(g,resource='pipeline/*',until=D(10)));i=go('grant','Ana',**g,until=D(10))['id'];t=lambda **k:go('try_access','Rui',**dict(g,**k));assert t()['ok'] and not t(action='publicar')['ok'] and not t(env='production')['ok'] and not t(resource='pipeline/outro')['ok'];no(403,'você mesmo','review','Ana',keep=[i],note='revisão');go('review','Ana',keep=[],note='Conta sem uso');assert t()['motivo']=='Conta revogada'
no(422,'referência','secret','Rui',ref='minha-chave-direta',use='runner',env='simulation',owner='Davi');go('secret','Rui',ref='cofre:runner/'+tag,use='runner isolado',env='simulation',owner='Davi',days=1);within(lambda x:x.save('segredo',dict(x.get('segredo','cofre:runner/'+tag),rotated=D(-5)),'relógio do ensaio'))
from cryptography import x509;from cryptography.x509.oid import NameOID;from cryptography.hazmat.primitives import hashes,serialization;from cryptography.hazmat.primitives.asymmetric import ec
k=ec.generate_private_key(ec.SECP256R1());nm=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'lab-'+tag)]);z=dt.datetime.now(dt.timezone.utc);pem=x509.CertificateBuilder().subject_name(nm).issuer_name(nm).public_key(k.public_key()).serial_number(1).not_valid_before(z).not_valid_after(z+dt.timedelta(6)).sign(k,hashes.SHA256()).public_bytes(serialization.Encoding.PEM).decode();go('certificate','Davi',pem=pem,env='simulation',owner='Davi')
al=[r[0] for r in go('list')['sections'][0]['table']['rows']];assert any('lab-'+tag in a for a in al) and any('cofre:runner/'+tag in a for a in al)
s=go('sbom','Rui',source='API deste ambiente');b=json.loads(base64.b64decode(s['content']));print(s['info']);assert b['specVersion']=='1.5' and s['info']['transitivas']>0 and any(k['name']=='fastapi' for k in b['components']);l=go('sbom','Rui',source='package-lock',content=json.dumps({'packages':{'':{'dependencies':{'a':'1'}},'node_modules/a':{'version':'1.0.0','license':'MIT'},'node_modules/b':{'version':'2.0.0','license':'AGPL-3.0'}}}))['info'];assert l['diretas']==1 and l['licencas_recusadas']==['b']
# Titular.
q=go('subject','Lia',subject=f'titular.{tag}@exemplo.invalid',right='eliminação',description='Pedido fictício de '+mark);assert tag not in q['titular'];no(422,'fundamento','subject_decide','Ana',id=q['id'],result='manter por retenção',evidence='análise');go('subject_decide','Ana',id=q['id'],result='manter por retenção',basis='Prazo legal informado pelo responsável',evidence='Análise humana');no(404,'','subject_decide','Bia','Boreal',id=q['id'],result='atender',evidence='outro projeto');print('sec97 OK')
