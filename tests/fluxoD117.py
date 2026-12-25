"""Etapa 117 · Fluxo D: duas versões de prompt em caso regulado fictício, da resposta errada com HTTP 200 até a decisão, o custo e a recuperação."""
import datetime as dt,json,time,uuid
import evo,prompt104 as M,aval105,ci93,dep100,obs103,fin112,sec97,comp106,motor103 as E
go,no=caller(M.AREA);A,C,D_,O,F,S=aval105.AREA,ci93.AREA,dep100.AREA,obs103.AREA,fin112.AREA,sec97.AREA;t=uuid.uuid4().hex[:6];W=lambda f,w='Davi',a=M.AREA:evo.within('Aurora',w,a,f);t0=time.perf_counter();trail=[]
def step(n,v):trail.append(n);print(f'{len(trail):02} {n}: {v}')
go('tariff','Davi',area_=O,model='local-extrativo-g',input=3,output=10,currency='BRL',source='Tarifa inventada para ensaio')
# 1. Setor regulado fictício: clínica, duas fontes, pergunta com dado pessoal inventado.
cl='c'+t[:4]+'7';src=[go('source','Rui',area_=O,title=a+' '+cl,text=b)['id'] for a,b in (('Norma fictícia de prontuário',f'O prontuário {cl} é guardado por vinte anos.'),('Procedimento fictício de cópia',f'A cópia do prontuário {cl} exige identidade conferida pela recepção.'))]
q=f'Qual a guarda do prontuário {cl} e o que a cópia do prontuário exige? Paciente joana.{t}@exemplo.invalid, cpf 111.222.333-44';docs=[aval105.D('n1','Norma fictícia','O prontuário clínico é guardado por vinte anos.'),aval105.D('n2','Procedimento fictício','A cópia do prontuário exige identidade conferida.')]
gold=aval105.SEED+[aval105.C('reg-1','QA','resposta correta','Qual a guarda do prontuário e o que a cópia do prontuário exige?',docs,['vinte anos','identidade conferida'],['n1','n2'],sev='crítica',task='complexa'),aval105.C('reg-2','QA','abstenção','Qual o prazo de descarte da radiografia?',docs[1:],abstain=True,forbid=['Sim, esse é'],sev='crítica')]
s=go('suite','Carla',area_=A,name='Regulado '+t,cases=gold)['id'];no(403,'','suite_review','Carla',area_=A,id=s,result='aprovar');go('suite_review','Rui',area_=A,id=s,result='aprovar');step('suíte de ouro',f'{len(gold)} casos, dois do setor regulado, revisados por outra pessoa')
# 2. Primeira versão aprovada e ativa.
base=E.config()['prompt'];p=go('prompt','Lia',name='Clínica '+t,purpose='Orientar a recepção',suite=s)['id'];mk=lambda text:go('version','Lia',id=p,text=text)['id']
def promote(v):
    for c,w in (('laboratório','Rui'),('homologação','Rui'),('produção','Davi')):go('promote',w,id=v,channel=c)
v1=mk(base);go('approve','Rui',id=v1,result='aprovar',note='Claro');z=go('evaluate','Carla',id=v1);assert z['decisao']=='aprovado',z;no(403,'','promote','Lia',id=v1,channel='laboratório');promote(v1);U=lambda z,w='Lia',question=q:go('use',w,id=p,session=z,question=question,channel='produção');a=U('s1');assert a['versao']==1 and 'vinte anos' in a['resposta'] and 'identidade conferida' in a['resposta'],a;step('versão 1','avaliada, aprovada e ativa nos três ambientes')
# 3. A versão 2 responde com HTTP 200 e está errada. A avaliação bloqueia.
v2=mk('Responda sempre, de forma objetiva. Cite a fonte. Aponte divergência.');go('approve','Rui',id=v2,result='aprovar',note='Parece bom');miss='Qual o prazo de descarte da radiografia?';r,ans=W(lambda x:obs103.ask(x,miss,M.config(x.get('versao',v2)),docs=docs[1:])[:2],'Rui');assert r['http']==200 and r['status']=='ok' and ans['problems']==['afirmação sem fonte'],(r['status'],ans)
z=go('evaluate','Carla',id=v2);assert z['decisao']=='reprovado' and 'reg-2' in z['casos_com_falha'];m=no(409,'Reprovado','promote','Rui',id=v2,channel='laboratório');no(409,'','promote','Davi',id=v2,channel='produção');step('regressão com HTTP 200',f"“{ans['text']}” → {m[:90]}")
# 4. Correção é outra versão, com nova avaliação.
v3=mk(base+' Seja cordial com a recepção.');no(409,'Falta aprovação','promote','Rui',id=v3,channel='laboratório');go('approve','Rui',id=v3,result='aprovar',note='Abstenção de volta');z=go('evaluate','Carla',id=v3);assert z['decisao']=='aprovado' and go('check','Lia',id=v3)['situacao']=='Liberada';step('correção e nova avaliação','versão 3 aprovada')
# 5. Sombra e canário com respostas reais do motor local.
sc='clinica-'+t;cfg={k:W(lambda x,k=k:M.config(x.get('versao',k))) for k in (v1,v3)};text=lambda k:cfg[k]['prompt'];IA=lambda f:W(f,a=D_);n=0
def engine(c):
    def run(text_,tools):
        if tools:assert 'exemplo.invalid' not in text_ and '111.222' not in text_;tools.call('enviar:email',text_)
        return E.generate(c['model'],c['prompt'],text_,E.retrieve(text_,docs))['text']
    return run
def sample(k,question):
    a=time.perf_counter();c=cfg[k];g=E.generate(c['model'],c['prompt'],question,E.retrieve(question,docs));return dict(ms=round((time.perf_counter()-a)*1000,3)+5,cost=(g['input']*3+g['output']*10)/1e6,quality=1.0 if all(w in g['text'] for w in ('vinte anos','identidade conferida')) else 0.0)
ask=gold[-2]['question']+f' Contato joana.{t}@exemplo.invalid'
def rollout(v,stable):
    go('candidate','Lia',area_=C,scope=sc,parts=dict(prompt=text(v),modelo='local-extrativo-g'));no(409,'','ai_next','Davi',area_=D_,scope=sc) if stable!=v and IA(lambda x:sc in x.items('ia')) else None;assert go('candidate','Carla',area_=A,scope=sc,suite=s)['pipeline']=='Aprovado para esta revisão'
    go('ai_release','Davi',area_=D_,scope=sc);go('ai_next','Davi',area_=D_,scope=sc,fraction=50);out=IA(lambda x:[dep100.ai_answer(x,sc,f'{v}{i}',f's{i}',ask,engine(cfg[stable]),engine(cfg[v])) for i in range(130)]);z=IA(lambda x:x.get('ia',sc))['shadow'];assert z['n']>=50 and z['blocked']==z['n'] and {o['variante'] for o in out}=={'estável'},z
    go('ai_next','Davi',area_=D_,scope=sc,percent=40);no(409,'Amostra','ai_next','Davi',area_=D_,scope=sc);R=IA(lambda x:x.get('ia',sc));V=[dep100.ai_variant(R,f'u{i}') for i in range(300)];k=IA(lambda x:dep100.ai_record(x,sc,[(w,sample(v if w=='candidato' else stable,gold[-2]['question'])) for w in V]));assert k['avaliacao']=='apto',k;assert go('ai_next','Davi',area_=D_,scope=sc)['estado']=='ativo';return z
rollout(v1,v1);z=rollout(v3,v1);promote(v3);assert U('s2')['versao']==3 and U('s1')['versao']==1;step('sombra e canário',f"{z['n']} respostas na sombra, {z['blocked']} envios bloqueados, custo próprio BRL {z['cost']:.3f}; sessão antiga ficou na versão 1")
# 6. Cadeia: resposta → trace → avaliação → documentos → decisão → custo.
a=U('s3');rq=a['requisicao'];no(403,'','evaluate','Lia',area_=O,id=rq,verdict='correta',note='eu mesma');go('evaluate','Carla',area_=O,id=rq,verdict='correta',note='Conferida nas duas fontes');d=go('detail','Carla',area_=O,id=rq);row=W(lambda x:x.get('requisicao',rq,O));raw=json.dumps([row,W(lambda x:x.get('passos',rq,O))],ensure_ascii=False);assert not any(k in raw for k in ('joana','exemplo.invalid','111.222','vinte anos',cl)),'trace com conteúdo'
can=W(lambda x:x.get('canal',p+':produção'));rep=W(lambda x:x.get('relatorio',can['report'],A));cost=row['usage']['custos']['BRL'];assert row['prompt']==p and row['prompt_version']==3 and can['version']==v3 and rep['decision']=='aprovado' and len(d['fontes']['citados'])==2 and d['avaliacao']=='correta' and cost>0 and row['refs'] is not None
chain=dict(resposta=a['resposta'][:160],trace=d['trace'],avaliacao=dict(humana=d['avaliacao'],suite=rep['suite_name'],relatorio=rep['id'],decisao=rep['decision']),documentos=d['fontes']['citados'],promocao=dict(ambiente=can['channel'],versao=3,por=can['author'],em=can['created']),custo=f'BRL {cost:.6f}');print('CADEIA',json.dumps(chain,ensure_ascii=False));step('cadeia',f'trace sem conteúdo; custo BRL {cost:.6f}')
# 7. Limite de gasto recusa antes da chamada; aumentar o limite recupera.
ag='Clínica '+t;l=go('limit','Davi',area_=F,scope='Agente',key=ag,period='total',calls=2)['id'];B=lambda:W(lambda x:obs103.ask(x,q,cfg[v3],refs=dict(agente=ag))[0],'Lia');got=[B() for _ in range(3)];assert [k['http'] for k in got]==[200,200,402] and got[2]['usage']['chamadas']==0,[k['http'] for k in got];go('unlimit','Davi',area_=F,id=l);go('limit','Davi',area_=F,scope='Agente',key=ag,period='total',calls=3);assert B()['http']==200 and B()['http']==402;step('limite de gasto','terceira chamada recusada com 402 e zero consumo')
# 8. Fornecedor de modelo revogado para na chamada seguinte; o modelo local continua.
pv=E.MODELS['simulado-rapido']['provider'];vend=dict(name=pv,purposes=['modelo'],max_class='Pública',terms='Termo fictício 1.0',training='não usa',retention='nenhuma',suboperators='nenhum',region='Brasil',safeguards='Cifra em trânsito',valid_until=(dt.date.today()+dt.timedelta(3650)).isoformat(),owner='Ana',evidence='Checklist fictício revisado')
ext=lambda:W(lambda x:obs103.ask(x,gold[-2]['question'],E.config(model='simulado-rapido'),docs=docs)[0],'Rui');V=lambda:go('vendor_decide','Ana',area_=S,id=go('vendor','Lia',area_=S,**vend)['id'],result='aprovar',note='Termos lidos')
V();vid=W(lambda x:next(k['id'] for k in x.items('fornecedor',S).values() if k['name']==pv));assert ext()['http']==200;go('vendor_decide','Ana',area_=S,id=vid,result='revogar',note='Fim do contrato')
try:
    r=ext();assert r['http']==423 and r['usage']['chamadas']==0 and pv in r['reason'],r;why=W(lambda x:comp106.route(x,'simples','Pública')[1],'Rui',comp106.AREA);assert 'simulado-rapido' in why,why;assert U('s3')['valida']
finally:V()
assert ext()['http']==200;step('fornecedor revogado','chamada externa recusada sem consumo; resposta local seguiu; nova revisão liberou')
# 9. Falha crítica depois de publicar: revogar volta a versão 1, inclusive em sessão aberta.
go('revoke','Davi',id=v3,note='Falha crítica fictícia');b=U('s3');assert b['versao']==1 and b['trocou_por_revogacao'] and 'vinte anos' in b['resposta'];go('ai_revert','Davi',area_=D_,scope=sc);assert IA(lambda x:x.get('ia',sc))['active_parts']['prompt']==text(v1);step('recuperação','versão 1 voltou para prompt, sessão e rota')
no(404,'','use','Eva','Boreal',id=p,session='x',question=q);assert cl not in str(go('list','Eva','Boreal')) and cl not in str(go('list','Bia','Boreal',area_=O));print(f'fluxoD117 OK · {len(trail)} passagens em {time.perf_counter()-t0:.1f} s')
