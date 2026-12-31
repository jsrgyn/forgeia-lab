"""Etapa 140 · cópia dos fatos para a fábrica ao vivo: nada falta, em ordem, mesmo com a cópia muito atrasada, e sem reler a história a cada passagem. Nada fica gravado."""
import time
import live,people
from catalog import connect,dict_row
with connect() as db,db.transaction(force_rollback=True):
    c=db.cursor(row_factory=dict_row);people.system(c);c.execute("SET LOCAL statement_timeout='20s'")
    while live.publish(c):pass
    r=c.execute('SELECT project,n FROM live_clock ORDER BY n DESC LIMIT 1').fetchone();p,n=r['project'],r['n'];org=c.execute('SELECT org FROM event_outbox WHERE project=%s AND seq=%s',(p,n)).fetchone()['org']
    def novos(ate):
        fim=c.execute('SELECT n FROM live_clock WHERE project=%s',(p,)).fetchone()['n']
        c.execute("INSERT INTO event_outbox(project,org,seq,kind,summary) SELECT %s,%s,g,'teste','fato inventado' FROM generate_series(%s::bigint,%s::bigint) g",(p,org,fim+1,fim+ate));c.execute('UPDATE live_clock SET n=%s WHERE project=%s',(fim+ate,p));return fim+ate
    copiados=lambda:c.execute('SELECT count(*) n FROM live_events WHERE project=%s AND seq>%s',(p,n)).fetchone()['n']
    novos(3);assert live.publish(c)==3 and copiados()==3 and live.publish(c)==0
    fim=novos(1700);voltas=0
    while live.publish(c):voltas+=1
    assert copiados()==1703==fim-n and voltas>=2,(copiados(),fim-n,voltas)
    t=time.perf_counter()
    for _ in range(5):assert live.publish(c)==0
    ms=(time.perf_counter()-t)*200;assert ms<400,ms
    # O pior plano que o banco escolhe com estatística velha é o laço dentro de laço: a recuperação não pode depender dele.
    [c.execute(f'SET LOCAL enable_{k}=off') for k in ('hashjoin','mergejoin','indexscan','indexonlyscan','bitmapscan')];novos(6000);pior=0
    while True:
        t=time.perf_counter();k=live.publish(c);pior=max(pior,time.perf_counter()-t)
        if not k:break
    assert copiados()==7703 and pior<1,(copiados(),pior)
    assert c.execute('SHOW jit').fetchone()['jit']=='off'
print(f'eventos140 OK · atraso de 1.700 fatos recuperado em {voltas} passagens; passagem sem novidade em {ms:.0f} ms')
# Um registro lido pelo identificador: a versão mais nova, pelo índice, mesmo com a regra de alcance ligada.
import evo,dep100
def ultimo(x):
    k,r=list(x.items('publicacao').items())[-1];x._cache.clear();assert x.get('publicacao',k)==r
    x.c.execute('SET LOCAL enable_seqscan=on');return ' '.join(l['QUERY PLAN'] for l in x.c.execute("EXPLAIN SELECT info FROM admin_log WHERE area=%s AND registro=ANY(%s)",(dep100.AREA,[k])).fetchall())
assert 'admin_log_registro' in (plano:=evo.within('Aurora','Davi',dep100.AREA,ultimo)),plano
print('Registro pelo identificador usa o índice OK')

# A leitura de uma área inteira dá o mesmo que abrir versão por versão, na mesma ordem, para todos os tipos, e não abre as antigas.
# Um tipo por vez, comparado pela impressão: guardar todos juntos passava da memória do contêiner.
import hashlib,json
marca=lambda i:hashlib.sha256(json.dumps(i,sort_keys=True).encode()).digest()
def confere(x):
    x.c.execute("SET LOCAL statement_timeout='60s'");n=0;velho=novo=0
    for a,k in [(r['area'],r['tipo']) for r in x.c.execute('SELECT DISTINCT area,tipo FROM admin_log WHERE registro IS NOT NULL').fetchall()]:
        t=time.perf_counter();certo=[marca(r['info']) for r in x.c.execute("""SELECT a.info FROM (SELECT info->>'id' id,min(seq) primeiro,max(seq) ultimo FROM admin_log WHERE area=%s AND info@>%s GROUP BY 1) v
            JOIN admin_log a ON a.seq=v.ultimo AND a.area=%s ORDER BY primeiro""",(a,evo.Jsonb(dict(kind=k,evo=1,project=x.project,env=evo.ENV)),a))];t1=time.perf_counter()
        assert [marca(i) for i in x.items(k,a).values()]==certo,(a,k);t2=time.perf_counter();n+=1;x._cache.clear()
        if a==dep100.AREA:velho+=t1-t;novo+=t2-t1
    return n,velho*1000,novo*1000
n,velho,novo=evo.within('Aurora','Davi',dep100.AREA,confere);assert n>50 and novo<velho,(n,velho,novo)
print(f'{n} tipos de registro iguais aos lidos versão por versão; Publicações inteira de {velho:.0f} para {novo:.0f} ms OK')
