"""Independent metric calculation and reproducible report. Standard library only.

Runs in-process for comparison with SQL, or isolated without network:
  python bi52job.py < input.json > output.json
Input: {"rows":[...], "sectors":[...], "start":"2026-11-01", "end":"2026-12-01"}
"""
import hashlib,json,platform,sys
from datetime import datetime
from xml.sax.saxutils import escape

FIELDS=('id','sector','demand','returns','submitted_at','approved_at','state')


def ts(value):
    return None if value is None else datetime.fromisoformat(str(value).replace('T',' ')[:16])


def quality(rows):
    seen,dups=set(),0
    for r in rows:
        if r['demand'] in seen:dups+=1
        seen.add(r['demand'])
    return dict(rows=len(rows),duplicates=dups,null_returns=sum(r['returns'] is None for r in rows),
                null_approved=sum(r['approved_at'] is None for r in rows))


def metrics(rows,sector,start,end):
    """Rework rate and approval time with explicit rules, written without SQL."""
    latest={}
    for r in rows:
        if r['sector']!=sector:continue
        if r['demand'] not in latest or r['id']>latest[r['demand']]['id']:latest[r['demand']]=r
    low,high=ts(start),ts(end)
    done=[r for r in latest.values() if r['state']=='Concluída' and r['approved_at'] is not None and low<=ts(r['approved_at'])<high]
    known=[r for r in done if r['returns'] is not None]
    numerator=sum(1 for r in known if r['returns']>0)
    hours=[(ts(r['approved_at'])-ts(r['submitted_at'])).total_seconds()/3600 for r in done]
    return dict(sector=sector,rework=dict(numerator=numerator,denominator=len(known),value=round(numerator/len(known),4) if known else None),
                approval=dict(count=len(hours),hours=round(sum(hours)/len(hours),4) if hours else None),
                excluded_null_returns=len(done)-len(known))


def chart(results):
    bars=[(r['sector'],r['rework']['value']) for r in results]
    width=60*len(bars)+20
    body=''.join(f'<rect x="{20+i*60}" y="{110-int((v or 0)*100)}" width="40" height="{int((v or 0)*100)}" fill="#1a4fd6"/>'
                 f'<text x="{40+i*60}" y="128" font-size="10" text-anchor="middle">{escape(s)}</text>'
                 f'<text x="{40+i*60}" y="{104-int((v or 0)*100)}" font-size="10" text-anchor="middle">{"—" if v is None else f"{v:.0%}"}</text>'
                 for i,(s,v) in enumerate(bars))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 135" role="img" aria-label="Taxa de retrabalho por setor">{body}</svg>'


def run(data):
    rows=[{k:r[k] for k in FIELDS} for r in data['rows']]
    digest=hashlib.sha256(json.dumps(rows,sort_keys=True,default=str).encode()).hexdigest()
    results=[metrics(rows,s,data['start'],data['end']) for s in data['sectors']]
    lines=['# Relatório reprodutível de métricas','',f'Conjunto SHA-256 {digest} · {len(rows)} linhas · período {data["start"]} a {data["end"]}',
           f'Python {platform.python_version()} · bi52job.py SHA-256 {hashlib.sha256(open(__file__,"rb").read()).hexdigest()}','',
           '| Setor | Retrabalho | Numerador | Denominador | Aprovação (h) | Nulos excluídos |','|---|---|---|---|---|---|']
    for r in results:
        rate='indefinido' if r['rework']['value'] is None else f"{r['rework']['value']:.4f}"
        hours='indefinido' if r['approval']['hours'] is None else f"{r['approval']['hours']:.4f}"
        lines.append(f"| {r['sector']} | {rate} | {r['rework']['numerator']} | {r['rework']['denominator']} | {hours} | {r['excluded_null_returns']} |")
    q=quality(rows)
    lines+=['',f"Qualidade · {q['rows']} linhas, {q['duplicates']} duplicadas por demanda, {q['null_returns']} devoluções nulas, {q['null_approved']} sem aprovação."]
    return dict(dataset=digest,results=results,quality=q,svg=chart(results),report='\n'.join(lines)+'\n')


if __name__=='__main__':
    print(json.dumps(run(json.load(sys.stdin)),ensure_ascii=False,default=str))
