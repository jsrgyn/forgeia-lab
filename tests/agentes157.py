"""Etapa 157 · papel, objetivo, modelo e ajustes do agente mudam o pedido que chega ao provedor. Contra o servidor de contrato, sem serviço real.
Uso: . ./engine.sh; python3 -B tests/agentes157.py <instância>"""
import json,sys,time
sys.path.insert(0,'tests')
from equipe_base import *
g=prepara(sys.argv[1]);t,ok,ate,fim,fixa=(g[k] for k in ('t','ok','ate','fim','fixa'))
with Rede(t,['roteiro']) as r:
    d=fabrica(g,r,['Análise','Raciocínio complexo']);F,ag=d['F'],d['ag'];pede=g['pede'];dentro=lambda c:g['dentro'](AJUDA+f'ag={ag!r}\n'+c)
    j=ate('D01',fim);assert j['state']=='concluído',j['audit'][-2:];n=len(corpos(r));a=corpos(r)[0];sis=lambda b:b['messages'][0]['content'];assert 'temperature' not in a and a['max_tokens']==2000
    def nova(code):
        # O pedido de ensaio copia o de D01, com a versão atual do cadastro, como a fila faria.
        t.sql(f"""insert into jobs(project,code,version,specialty,emergency,priority,requested_by,payload,audit) select project,'{code}',1,'Analista',false,1,requested_by,
          payload||jsonb_build_object('demanda',jsonb_build_object('projeto',project,'codigo','{code}','versao',1,'hash',(select event->>'hash' from demand_events where project='{F}' and code='{code}' and version=1))),
          (select jsonb_agg(a||jsonb_build_object('version',(select max((info->'item'->>'version')::int) from admin_log where area='Pessoas e agentes' and info->'item'->>'id'='{ag}'))) from jsonb_array_elements(audit) a where a ? 'agent') from jobs where project='{F}' and code='D01' and specialty='Analista'""")
    def roda(code):
        n=len(corpos(r));nova(code);j=ate(code,fim);return j,corpos(r)[n:]
    # 1 · Papel, objetivo, história e temperatura.
    dentro("ed(ag,role='Analista de pomar',goal='Contar maçãs',backstory='Trabalhou em feira.',settings=dict(temperatura=.7,saida=900,formato_data='2026-12-31'))")
    j,B=roda('D02');s=sis(B[0]);assert j['state']=='concluído' and all(x in s for x in ('Papel: Analista de pomar','Objetivo: Contar maçãs','História: Trabalhou em feira.','Escreva datas assim: 2026-12-31')) and 'Analista de pomar' not in sis(a) and all(b['temperature']==.7 and b['max_tokens']==900 for b in B),(s[-900:],B[0].get('temperature'),B[0]['max_tokens']);ok('Papel, objetivo, história, temperatura, teto de saída e formato de data mudam o pedido')
    # 2 · Modelo escolhido no cadastro.
    alvo=d['M'][d['a']+'|Raciocínio complexo'];dentro(f"ed(ag,engine={alvo!r})");j,B=roda('D03');assert next(a['modelo_escolhido'] for a in j['audit'] if 'modelo_escolhido' in a)==alvo and 'Escolhido para este agente' in j['result']['saida']['metricas']['motivo'];ok('O modelo do cadastro vale na escolha: '+j['result']['saida']['metricas']['motivo'])
    # 3 · Limites do cadastro, com os do lugar por cima.
    dentro("ed(ag,settings=dict(voltas=1))");j,_=roda('D04');assert j['state']=='falhas' and 'limite de 1 volta(s)' in j['audit'][-1]['erro'];dentro("ed(ag,settings=dict(voltas=9))");fixa('voltas',1);j,_=roda('D05');fixa('voltas',None);assert 'limite de 1 volta(s)' in j['audit'][-1]['erro'];ok('Limite do agente vale, e o do lugar só aperta')
    dentro("ed(ag,settings=dict(pedidos_minuto=1))");nova('D06');time.sleep(8);x=g['see']('D06');assert x['state'] in ('fila','executando') and not any('erro' in a for a in x['audit'] if isinstance(a,dict)),(x['state'],x['audit'][-1]);dentro("ed(ag,settings={})");n6=t.sql(f"select count(*) from agent_turns where tipo='modelo' and job=(select id from jobs where project='{F}' and code='D06' and specialty='Analista')");assert int(n6)<=1;ok('Pedidos por minuto: o trabalho espera na fila, sem falhar nem gastar tentativa')
    # 4 · Delegar desligado: a ferramenta não aparece, e pedir não adianta.
    dentro("""ed(ag,backstory='RT0{"pede":[["passar_trabalho",{"para":"Outro","tarefa":"Faça por mim"}],["delegar",{"tarefa":"x"}]]}RT')""");j,B=roda('D07');m=j['result']['saida']['metricas'];nomes={f['function']['name'] for f in B[0]['tools']};assert j['state']=='concluído' and not nomes&{'passar_trabalho','delegar','perguntar_colega'} and m['ferramentas']==['Ferramenta desconhecida']*2 and 'não está liberada' in json.dumps(B[1],ensure_ascii=False),(m['ferramentas'],nomes);assert t.sql(f"select count(*) from jobs where project='{F}' and code='D07'")=='1';ok('Com a delegação desligada, o pedido do modelo é recusado e nada é criado')
    # 5 · Duas versões do mesmo agente, lado a lado.
    out=dentro("v=op('versoes','Equipes de agentes',F=F,id=ag);z=op('provar','Equipes de agentes',F=F,id=ag,de=1,ate=2,casos=4);w=op('versoes','Equipes de agentes',F=F,id=ag);print('X',json.dumps(dict(v=v,z=z,w=w)))");x=json.loads(out.split('X ')[1]);L=x['z']['linhas'];assert len(x['v']['versoes'])>=6 and [l['versao'] for l in L]==[1,2] and all(l['casos']==4 and l['custo'].startswith('USD') and l['segundos']>=0 and l['modelo']=='contrato-1' for l in L) and x['w']['provas'][0]['linhas']==L,x;B=corpos(r)[-8:];assert sum('Analista de pomar' in sis(b) for b in B)==4 and sum(b.get('temperature')==.7 for b in B)==4 and 'laranja-ficticia' not in json.dumps(B);ok('Comparação: '+json.dumps(L,ensure_ascii=False)[:300])
print('agentes157 OK')
