"""Etapa 94 · YAML → diagrama → YAML, referências, ciclos, desvio de aprovação e PR abaixo do limiar."""
import copy,uuid
import evo,ci93,pipe94 as M
go,no=caller(M.AREA);C=ci93.AREA;tag=uuid.uuid4().hex[:5]
new=lambda n:go('project','Rui',area_=C,name=n+' '+tag)['id'];p=new('Portal')
for n,t in M.TEMPLATES.items():c,e=M.canonical(t);assert not e,(n,e);d,k=M.parse(M.dump(t));assert k==0 and M.split(M.canonical(d)[0])[0]==M.split(c)[0],n
T=copy.deepcopy(M.TEMPLATES['Entrega com publicação controlada']);T['etapas'][1]['matriz']={'python':['3.12','3.13']};T['segredos']=[dict(nome='registro',ref='cofre:registro/laboratorio')];T['etapas'][-1]['segredos']=['registro'];y=M.dump(T)
i=go('yaml','Rui',target=p,yaml=y)['id'];card=lambda:next(c for c in go('list','Rui')['sections'][0]['cards'] if c['key']==i)
D=card()['widget']['diagram'];D['nodes'][0]['x']+=40;r=go('visual','Rui',id=i,base=1,diagram=D);assert card()['code']==y,card()['code']   # ida e volta idêntica
n=next(n for n in D['nodes'] if n['id']=='qualidade');n['label']='analise';go('visual','Rui',id=i,base=2,diagram=D);t=card()['code'];assert 'id: analise' in t and 'python: ["3.12", "3.13"]' in t and 'cofre:registro/laboratorio' in t
no(409,'v3','visual','Rui',id=i,base=2,diagram=D)
def bad(text,change,**k):
    s=copy.deepcopy(T);change(s);return no(422,text,'yaml','Rui',id=i,base=3,yaml=M.dump(s))
S=lambda s,k:next(e for e in s['etapas'] if e['id']==k)
bad('inexistente',lambda s:S(s,'testes').update(depende=['nada']));bad('Ciclo',lambda s:S(s,'compilar').update(depende=['aprovacao']));bad('Parâmetro ausente',lambda s:s.update(parametros={}));bad('sem aprovação',lambda s:S(s,'publicar').update(depende=['pacote']))
bad('Falta etapa de aprovação',lambda s:s.update(etapas=[e for e in s['etapas'] if e['tipo'] not in ('aprovacao','publicar')]));bad('não aceita condição',lambda s:S(s,'testes').update(quando='commit'));bad('não aceita condição',lambda s:S(s,'aprovacao').update(quando='commit'));bad('precisa depender de testes',lambda s:S(s,'pacote').update(depende=['qualidade','regressao_ia']))
bad('só qualidade',lambda s:S(s,'testes').update(permite_falha=True));bad('PR não recebe credencial',lambda s:S(s,'publicar').update(quando=''));bad('cofre:',lambda s:s.update(segredos=[dict(nome='registro',ref='valor-direto')]));bad('máximo 12',lambda s:S(s,'testes').update(matriz={'a':list('abcd'),'b':list('efgh')}));bad('50 a 100',lambda s:s.update(parametros={'minimo':10}))
no(422,'não suportado','yaml','Rui',id=i,base=3,yaml=y+'comandos: rm\n');no(422,'Âncoras','yaml','Rui',id=i,base=3,yaml=y.replace('nome: entrega','nome: &a entrega'));no(422,'tags','yaml','Rui',id=i,base=3,yaml='a: !!python/object/apply:os.system ["id"]');no(422,'inválido','yaml','Rui',id=i,base=3,yaml='a: [1');no(422,'inválido','yaml','Rui',id=i,base=3,yaml=y+'versao: 1\n')
# Comentário: o diagrama não apaga em silêncio.
go('yaml','Rui',id=i,base=3,yaml='# acordo com a equipe\n'+y);no(409,'comentário','visual','Rui',id=i,base=4,diagram=D);assert card()['widget']['readOnly'];assert go('normalize','Rui',id=i,base=4)['comentarios_removidos']==1
D=card()['widget']['diagram'];D['nodes']=[n for n in D['nodes'] if n['id']!='publicar'];D['edges']=[e for e in D['edges'] if e['to']!='publicar'];r=go('visual','Rui',id=i,base=5,diagram=D);assert r['etapas_removidas']==['publicar'] and 'publicar: segredos' in r['campos_perdidos'],r
go('restore','Rui',id=i,base=6,version=5);assert '@@' in go('compare','Rui',id=i,**{'from':6,'to':7})['diferenca']
s=go('simulate','Rui',id=i,event='pr');assert next(k for k in s['plano'] if k['etapa']=='publicar')['situacao']=='não se aplica' and sum('testes (python' in k['etapa'] for k in s['plano'])==2 and s['rodadas']>=5,s
# Publicação independente; redução de cobertura só pela Qualidade.
no(403,'','publish','Rui',id=i,base=7);no(403,'Função','publish','Ana',id=i,base=7);go('publish','Carla',id=i,base=7)
send=lambda pr,type,files=None,branch='feature/a':go('detail','Rui',area_=C,id=go('push','Rui',area_=C,id=pr,type=type,branch=branch,**({'files':files} if files else {}))['execucao'])
r=send(p,'commit');assert r['pipeline']==7 and r['stages']['testes']['status']=='indisponível' and 'Sem executor' in r['stages']['testes']['log'],r['stages']['testes'];print(r['stages']['testes']['log'])
# PR abaixo do limiar no pipeline publicado: bloqueado com motivo e evidência.
q=new('Limiar');w=copy.deepcopy(M.TEMPLATES['Integração por commit e PR']);w['parametros']['minimo']=90;j=go('yaml','Rui',target=q,yaml=M.dump(w))['id'];go('publish','Carla',id=j,base=1);no(409,'já tem pipeline','yaml','Rui',target=q,yaml=M.dump(w))
f=copy.deepcopy(ci93.SAMPLE);f['frete.py']+='\n\ndef taxa(v):\n    return v * 2\n';r=send(q,'pr',f);k=r['stages']['cobertura'];print(k['log']);assert r['state']=='Reprovada' and 'abaixo de 90%' in k['log'] and k['missing']=={'frete.py':[10]} and r['stages']['pacote']['status']=='bloqueada',r;no(409,'cobertura','decide','Carla',area_=C,id=r['id'],result='aprovar',note='contornar')
w['parametros']['minimo']=60;go('yaml','Lia',id=j,base=1,yaml=M.dump(w));no(403,'Reduzir cobertura','publish','Rui',id=j,base=2);assert go('publish','Carla',id=j,base=2)['cobertura']['projeto']==60
no(404,'','export','Bruno','Boreal',id=i);no(404,'','publish','Bruno','Boreal',id=i,base=7)
print('pipe94 OK')
