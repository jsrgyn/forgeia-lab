import React,{useState} from 'react'
import {AreaKit} from './AreaKit.jsx'
const money=n=>n==null?'Ausente':(n/100).toLocaleString('pt-BR',{style:'currency',currency:'BRL'})
const labels={revenue:'Receita',cost:'Custos',expense:'Despesas',budget:'Orçamento de receita',unit:'Custo unitário',income:'Entradas mensais',outflow:'Saídas mensais'}
function Report({item,send}){
  const [file,set]=useState()
  const r=item.report
  return <article>
    <h3>DRE, fluxo de caixa e balanço</h3>
    <p>{item.label}</p>
    {['financial-statements','variance-analysis'].map(k=><dl key={k}>{Object.entries(r[k]).map(([key,v])=>
      <React.Fragment key={key}><dt>{key}</dt><dd>{typeof v==='number'?money(v):v}</dd></React.Fragment>)}</dl>)}
    <h4>Diferenças do extrato</h4>
    {r.reconciliation.differences.map(x=><p key={x.id}>{x.id} · Livro {money(x.ledger)} · Banco {money(x.bank)}</p>)}
    <p>Saldo do banco menos livro · {money(r.reconciliation.delta)}</p>
    <h4>Projeção com recebimento da pendência no primeiro mês</h4>
    {Object.entries(r['cash-flow-snapshot']).map(([day,v])=><p key={day}>{day} dias · {money(v)}</p>)}
    <h4>Cobrança simulada · {r['invoice-chase'].tone}</h4>
    {r['invoice-chase'].steps.map(s=><p key={s.day}>{s.day} · {s.text}</p>)}
    <h4>Cenários de preço</h4>
    {r.pricing.plans.map(p=><p key={p.plan}>{p.plan} · {p.quantity} {p.quantity===1?'unidade':'unidades'} · margem alvo {p.margin}% · {money(p.price)} · lucro {money(p.profit)}</p>)}
    <p>{item.checked} fórmulas conferidas no Calc</p>
    <button onClick={async()=>set(await send('files',{id:item.id}))}>Abrir planilha</button>
    {file&&<a download="financas.xlsx" href={'data:application/octet-stream;base64,'+file.content}>Baixar XLSX</a>}
  </article>
}
export default function FinanceKit({data,send}){
  return <AreaKit title="Kit de Finanças" data={data} send={send}>
    <p>{data.label}</p>
    <p>Capital inicial R$ 5.000,00. R$ 2.000,00 a receber em janeiro de 2027. Sem dívidas no cenário.</p>
    <details><summary>Extrato fictício em centavos</summary><pre>{data.statement}</pre></details>
    <form onSubmit={e=>{e.preventDefault();const a=Object.fromEntries(new FormData(e.currentTarget));for(const k of Object.keys(labels))a[k]=Math.round(Number(a[k])*100);send('close',a)}}>
      {Object.entries(labels).map(([k,l])=><label key={k}>{l} (R$)<input type="number" name={k} min={k==='revenue'?2000:k==='unit'?0.01:0} max="1000000" step=".01" defaultValue={data.defaults[k]/100} required/></label>)}
      <label>Tom de cobrança<select name="tone"><option>Cordial</option><option>Direto</option></select></label>
      <button>Calcular fechamento</button>
    </form>
    {data.reports.map(item=><Report key={item.id} item={item} send={send}/>)}
  </AreaKit>
}
