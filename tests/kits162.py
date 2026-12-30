"""Etapa 162 · dez kits instalados em fábrica vazia e um caso de cada, da partida à entrega, contra o servidor de contrato; Social sem imagem; troca de provedor; kit exportado para outra fábrica. Sem serviço real.
Uso: . ./engine.sh; python3 -B tests/kits162.py <instância>"""
import json,sys,time
sys.path.insert(0,'tests')
from equipe_base import *
g=prepara(sys.argv[1]);t,ok=g['t'],g['ok'];q=t.sql;base=g['base'];MAIS=g['MAIS']
CORPO=r'''
import atividades,backlog,base64,equipes,ferramentas,formato,midia,pacotes,partidas,roster,skills
KIT=pacotes.AREA
W=lambda fn,F,a=partidas.AREA,who=OWNER:evo.within(F,who,a,fn)
def k(o,F,who=OWNER,**a):return op(o,KIT,F=F,who=who,**a)
def vazia(nome):
    """Fábrica nova, com pessoas e sem nenhum agente."""
    def go(c):
        F=people.create_factory(c,OWNER,nome+' '+S,'Geral','Produto');P={}
        for n,f in (('Íris Paz','Autoria'),('Noé Lima','Engenharia'),('Nair Luz','QA'),('Gil Sá','Operações')):
            P[f]=people.add_person(c,F,n+' '+S);people.link(c,F,P[f],f,lead=True,roles=['operador','curador'] if f in ('QA','Engenharia') else None)
            if f=='Operações':c.execute('UPDATE people SET admin=true WHERE person=%s',(P[f],))
        return F,P
    F,P=tx(go);import catalog,jobs
    # As seis regras que toda fábrica precisa antes do primeiro trabalho: uma pessoa escreve, outra aprova.
    for n in jobs.CONTEXT:i=tx(lambda c:catalog.run(c,F,OWNER,catalog.Action(op='start',first=n,lines='Registrar quem decidiu')),F,OWNER)['id'];tx(lambda c:catalog.run(c,F,P['QA'],catalog.Action(op='approve',id=i,text='Conferido')),F,P['QA'])
    return F,P
def liga(F,P,prov,caso,trabalhos,modelo='contrato-1',**peca):
    i=nova(prov,caso,F,who=P['Operações']);aprova(i,F,OWNER);op('liberar',F=F,id=i,modelo=modelo,trabalhos=list(trabalhos),fonte='Tarifa de ensaio',**(peca or dict(contexto=128000,saida=4000,preco_entrada=1,preco_saida=2,preco_cache=.1)))
    tx(lambda c:admin.log(c,c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'],OWNER,CON,'conferir',dict(item=dict(connections.get(c,i),situacao='Verificada'))),F,OWNER);return i
def monta_(F,P,chave,**m):
    """Instala, aprova por outra pessoa, prepara e devolve o kit instalado."""
    s=W(lambda x:equipes.setores(x)[0]['id'],F);a=k('instalar',F,kit=chave,setor=s,**m);k('aprovar',F,who=P['Engenharia'],id=a['id']);b=k('preparar',F,id=a['id'],liberar=True);assert b['falta'].startswith('Nada'),(chave,b);return a
inst=lambda F,i:W(lambda x:x.items('instalado')[i],F,KIT)
def olha(F,who,fn):
    with connect() as db:c=db.cursor(row_factory=dict_row);backlog.context(c,F,who);return fn(atividades.Olhar(c,F,who))
def conclui(F,runs,s=100):
    end=time.time()+s;falta=set(runs);AP=[p for p in W(lambda x:partidas.aprovadores(x),F) if p!=OWNER];assert AP
    while falta and time.time()<end:
        for run in list(falta):
            r,T=W(lambda x:(partidas.linha(x,run),partidas.tarefas(x,run)),F)
            if r['estado']=='Concluída':falta.discard(run);continue
            assert r['estado']=='Executando',(r['code'],r['motivo'],[(t['tarefa'],t['estado'],t['info']) for t in T])
            for t in T:
                if t['estado']=='Pessoa':n=f"equipe-{run}.{t['tarefa']}";v=olha(F,AP[0],lambda o:atividades.ver(o,n));olha(F,AP[0],lambda o:atividades.decidir(o,dict(id=n,decisao='aprovar',versao=v['versao'],texto='',chave=uuid.uuid4().hex)))
        time.sleep(.4)
    assert not falta,('tempo',[W(lambda x:[(t['tarefa'],t['estado'],t['info']) for t in partidas.tarefas(x,i)],F) for i in falta])
def ultima(F,i):e=inst(F,i)['equipe'];return W(lambda x:next(r for r in partidas.recentes(x,200) if r['equipe']==e)['id'],F)
def cartao(F,nome):return next(c for s in k('list',F)['sections'] for c in s.get('cards',[]) if c['title']==nome)
def adultera(raw,a,b):
    """O mesmo pacote, com um texto trocado e a assinatura antiga."""
    import io,zipfile
    Z=zipfile.ZipFile(io.BytesIO(raw));o=io.BytesIO();n=0
    with zipfile.ZipFile(o,'w') as N:
        for i in Z.namelist():d=Z.read(i);n+=d.count(a);N.writestr(i,d.replace(a,b))
    assert n,'nada foi trocado';return base64.b64encode(o.getvalue()).decode()
'''
def corre(code,estado=None,prazo=175):
    env=''.join(f'{a}=json.loads({json.dumps(json.dumps(b))})\n' for a,b in (estado or {}).items());out=t.python(base.replace("A,RUI=crew('Fábrica Farol')","")+env+'A=None\n'+CORPO+code,O='Pdonoinstancia',K=json.dumps(r.keys),prazo=prazo)
    for l in out.splitlines():
        if l.startswith('·'):print(l,flush=True)
    return json.loads(out.split('DADOS ')[1]) if 'DADOS ' in out else None
with Rede(t,['kit','midia']) as r:
    # 1 · Fábrica vazia: sem modelo, tudo falta. Com um modelo, os dez instalam e concluem um caso.
    d=corre(r"""
F,P=vazia('Fábrica Kits');v=k('list',F);C=[c for s in v['sections'] for c in s.get('cards',[])];assert len(C)==10 and all(c['badge']=='Falta' for c in C),[(c['title'],c['badge']) for c in C]
c=k('conferir',F,kit='dados');assert all(a['situacao']=='Falta' and a['falta'] for a in c['agentes']) and 'Simulador' not in json.dumps(c,ensure_ascii=False),c
a=liga(F,P,'Mistral','kit',['Análise']);c=k('conferir',F,kit='juridico');D={x['nome']:x for x in c['agentes']};assert D['Dora']['situacao']=='Atende com limite' and 'Raciocínio complexo' in ' '.join(D['Dora']['limite']),D
b=liga(F,P,'OpenAI','kit',['Raciocínio complexo','Revisão','QA','Programação']);c=k('conferir',F,kit='juridico');assert all(x['situacao']=='Atende' for x in c['agentes']) and 'USD' in c['custo'],c
c=k('conferir',F,kit='social');assert [x['situacao'] for x in c['agentes']]==['Atende','Atende','Falta'] and c['fora']==['lucas'] and 'imagem' in ' '.join(c['agentes'][2]['falta']),c
ok('Sem modelo, os dez kits dizem o que falta; com modelo, a conta muda sozinha, agente por agente')
no(403,'',lambda:k('instalar',F,who=P['Autoria'],kit='dados',setor=W(lambda x:equipes.setores(x)[0]['id'],F)))
I={n:monta_(F,P,n) for n in sorted(pacotes.da_casa())};so=I['social']['ficou_de_fora'];assert len(so)==1 and 'só texto' in so[0],so
print('DADOS',json.dumps(dict(F=F,P=P,a=a,b=b,I={n:x['id'] for n,x in I.items()})))""");print('· Dez kits instalados, aprovados por outra pessoa e preparados na fábrica vazia',flush=True)
    corre(r"""
for i in I.values():k('avaliar',F,id=i)
R={n:ultima(F,i) for n,i in I.items()};conclui(F,R.values(),165)
for n,i in I.items():
    K=pacotes.da_casa()[n];c=cartao(F,K['nome']);l=[x for x in c['lines'] if x.startswith('Avaliação com ')];assert l and all('2 de 2 conferência' in x and 'USD' in x for x in l),(n,c['lines']);T=W(lambda x:partidas.tarefas(x,R[n]),F);assert all(not t['entrega']['simulado'] for t in T),n
    r_=k('ativar',F,id=i);assert r_['situacao']=='Em uso'
ok('Um caso de cada kit foi da partida à entrega, com nota, custo e tempo por modelo, e os dez entraram em uso')
""",d)
    # 2 · Só a habilidade da tarefa chega ao modelo.
    seen=[x['corpo'] for x in r.seen() if x['caso']=='kit' and x['metodo']=='POST'];nomes=json.loads(q(f"select json_agg(distinct x) from (select jsonb_array_elements_text(payload->'tarefa'->'habilidades') x from jobs where project='{d['F']}') y"));assert nomes
    um=next(c for c in seen if 'roteiro de contenção e de volta para esta triagem' in c);assert 'Roteiro com retorno' in um and not any(n in um for n in ('Triagem de incidente','Descrever processo','Comunicado interno','Relatório de situação'));print('· O agente recebeu só a habilidade da tarefa em que estava, e não o kit inteiro',flush=True)
    assert not any('pedir_imagem' in c for c in seen);print('· Social sem imagem: trabalhou só com texto, sem ferramenta de imagem e sem dizer que fez uma',flush=True)
    # 3 · Conexão de imagem chega: o kit oferece o que faltava. Troca de provedor pede nova avaliação do que mudou.
    corre(r"""
c=cartao(F,'Social & Conteúdo');assert any('Trabalha sem Lucas' in l for l in c['lines']),c['lines'];liga(F,P,'OpenAI','midia',['Imagem'],'gpt-image-2',preco_peca=.03);i=I['social']
m=k('mudancas',F,id=i)['diferencas'];assert any('lucas' in x.lower() and 'entra' in x for x in m),m;k('atualizar',F,id=i)
try:k('aprovar',F,who=P['Engenharia'],id=i)
except HTTPException as e:assert e.status_code==409,e.detail
b_=k('preparar',F,id=i,liberar=True);assert b_['falta'].startswith('Nada'),b_;k('avaliar',F,id=i);run=ultima(F,i);conclui(F,[run]);T={t['tarefa']:t for t in W(lambda x:partidas.tarefas(x,run),F)};assert 'imagens' in T;k('ativar',F,id=i)
pc=lambda:list(W(lambda x:x.items('peca',midia.AREA),F).values());assert not pc();caso=pacotes.da_casa()['social']['casos'][0]
real=op('comecar','Equipes de agentes',F=F,id=inst(F,i)['equipe'],**{'e_'+v['entrada']:v['valor'] for v in caso['valores']})['id'];conclui(F,[real]);assert len(pc())==1 and pc()[0]['estado']==midia.ESPERA and not pc()[0].get('resultado'),pc()
ok('Com conexão de imagem, o Ilustrador entrou; na avaliação nada foi pedido e, na partida, o pedido esperou uma pessoa conferir o custo e nada foi gerado')
""",d)
    corre(r"""
i=I['dados'];no(409,'já foram avaliados',lambda:k('avaliar',F,id=i));z=liga(F,P,'Anthropic','kit',['Análise']);op('revoke',F=F,id=a)
c=cartao(F,'Dados');assert c['badge']=='Avaliar de novo' and any('Vera passou de contrato-1 · Mistral' in l and 'Anthropic' in l for l in c['lines']) and not any('Caio Revisor passou' in l for l in c['lines']),(c['badge'],c['lines'])
k('avaliar',F,id=i);conclui(F,[ultima(F,i)]);c=cartao(F,'Dados');assert c['badge']=='Em uso' and any('Anthropic' in l for l in c['lines'] if l.startswith('Avaliação com ')),c['lines']
M=W(pacotes.modelos,F,KIT);novo=next(m for m,(x_,con) in M.items() if con['id']==z);v=k('ajustar',F,id=i,m_caio=novo);assert v['mudou']==['Caio Revisor'],v;assert cartao(F,'Dados')['badge']=='Avaliar de novo';v=k('avaliar',F,id=i);assert '1 entrega(s) aproveitada(s)' in v['casos'][0],v;conclui(F,[ultima(F,i)]);assert cartao(F,'Dados')['badge']=='Em uso'
ok('Trocar o provedor refez a conta e pediu nova avaliação só do que mudou; a entrega que não dependia da troca foi aproveitada')
# 4 · Kit próprio em outra fábrica.
E=inst(F,i)['equipe'];q_=k('criar',F,equipe=E,nome='Perguntas '+S,para_que='Responder perguntas da equipe',caso='pergunta: Qual mês vendeu mais?\ndados: janeiro 10, fevereiro 20');ch=next(c for c in W(pacotes.daqui,F,KIT));f=k('exportar',F,kit=ch);raw=base64.b64decode(f['content'])
import io,zipfile
Z=zipfile.ZipFile(io.BytesIO(raw));T=' '.join(Z.read(n).decode('utf8','replace') for n in Z.namelist());assert not any(p in T for p in (F,'Mistral','Anthropic','OpenAI','contrato-1',*P.values(),*K.values(),*[a_['id'] for a_ in inst(F,i)['agentes'].values()])),Z.namelist()
G,Q=vazia('Fábrica Vizinha');no(422,'pacote',lambda:k('importar',G,arquivo=adultera(raw,b'Perguntas',b'Respostas')));k('importar',G,arquivo=f['content']);c=k('conferir',G,kit=ch);assert all(x['situacao']=='Falta' for x in c['agentes'])
z_=liga(G,Q,'Gemini Developer','kit',['Análise','Revisão']);j=monta_(G,Q,ch);assert 'Coordenação' in j['orquestrador'];k('avaliar',G,id=j['id']);conclui(G,[ultima(G,j['id'])]);k('ativar',G,id=j['id']);import mem107;assert not [m for m in W(lambda x:x.items('memoria',mem107.AREA),G).values() if 'vendeu mais' not in json.dumps(m,ensure_ascii=False)] and not set(W(lambda x:x.items('memoria',mem107.AREA),G))&set(W(lambda x:x.items('memoria',mem107.AREA),F))
ok('Kit exportado abriu em outra fábrica, com outro provedor, da instalação ao uso, sem chave, memória nem dado da origem')
# Modelo que perdeu a ferramenta: o kit instalado diz o limite, e não que falta modelo.
import model_profiles
def tira(c):
    for m in model_profiles.records(c).values():
        if m['connection']==z_:admin.log(c,c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'],OWNER,model_profiles.AREA,'liberar',dict(item=dict(m,tools=False,capacidades=dict(m.get('capacidades') or {},ferramentas=dict(tem=False)))))
tx(tira,G,OWNER);c=cartao(G,'Perguntas '+S);T_=json.dumps(c['table'],ensure_ascii=False);assert 'não chama ferramenta' in T_ and '"Falta"' not in T_,T_;no(409,'já foram avaliados',lambda:k('avaliar',G,id=j['id']))
rm=k('remover',G,id=j['id'],motivo='Fim da prova');assert any('Coordenação' in n for n in [*rm['saiu_de_uso'],*rm['continua']]),rm;ok('Modelo sem ferramenta vira limite, e não falta; ao remover, o orquestrador que o kit criou sai ou aparece com o motivo de ficar')
print('DADOS',json.dumps(dict(G=G)))
""",d)
print('162 em instância: tudo certo')
