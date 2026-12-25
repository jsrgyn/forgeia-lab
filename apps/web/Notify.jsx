import React,{useState} from 'react'
export default function Notify({data,send}){
 const [scenario,set]=useState('normal')
 const [event,select]=useState(data.events[0])
 const pref=data.records.find(x=>x.event===event)||{}
 function save(e){
   e.preventDefault()
   const f=new FormData(e.currentTarget)
   const d=Object.fromEntries(f)
   for(const k of ['minutes','start','end','budget'])d[k]=Number(d[k])
   for(const k of ['consent','summary','reminder'])d[k]=f.has(k)
   send('save',{...d,event})
 }
 const choices=(name,label,items)=><label>{label}<select name={name} defaultValue={pref[name]}>{items.map(x=><option key={x} value={x}>{x||'Nenhum'}</option>)}</select></label>
 return <section><h2>Notificações</h2>
 <p>{data.sector} · {data.channels.length>1?'Simulação local sem cobranças. O consentimento cobre o canal escolhido e o alternativo. Os avisos externos mostram apenas que há uma atualização.':'Os avisos aparecem aqui no portal. Nenhum canal externo está autorizado.'}</p>
 <label>Evento<select value={event} onChange={e=>select(e.target.value)}>{data.events.map(x=><option key={x}>{x}</option>)}</select></label>
 <form key={event+data.version} onSubmit={save}>
 {choices('channel','Canal',data.channels)}
 <label>Conta local<input name="account" defaultValue={pref.account||'local'} required/></label>
 {choices('fallback','Alternativo autorizado',['',...data.channels])}
 {choices('severity','Severidade',['Todas','Alta','Média','Baixa'])}
 {choices('language','Idioma',['pt-BR','en'])}
 {choices('zone','Fuso',data.zones)}
 {Object.entries({start:'Silêncio a partir da hora',end:'Até a hora',minutes:'Intervalo em minutos',budget:'Orçamento de tentativas'}).map(([k,l],i)=><label key={k}>{l}<input required type="number" name={k} min={i===2?1:0} max={[23,23,1440,100][i]} defaultValue={pref[k]??[22,7,30,10][i]}/></label>)}
 {Object.entries({consent:'Autorizo os canais selecionados',summary:'Agrupar em resumo',reminder:'Lembrar e escalonar aprovações'}).map(([k,l])=><label key={k}><input type="checkbox" name={k} defaultChecked={pref[k]}/>{l}</label>)}
 <button>Salvar preferência</button></form>
 <p>Uso nesta preferência · {pref.used||0} tentativa(s). Para cancelar, desmarque a autorização e salve.</p>
 {data.scenarios.length>1&&<label>Simulador<select value={scenario} onChange={e=>set(e.target.value)}>{data.scenarios.map(x=><option key={x}>{x}</option>)}</select></label>}
 <button onClick={()=>send('process',{scenario})}>Processar fila local</button>
 <h3>Histórico pessoal</h3>
 {data.jobs.map(j=><article key={j.id}>{j.code} · {j.event} · {j.channel||'Pendente'} · {j.state} · {j.reason}
 {j.count>1&&<span> · Resumo de {j.count}</span>}
 {j.state==='Entregue'&&j.channel==='Interna'&&<button onClick={()=>send('read',{id:j.id})}>Confirmar leitura</button>}</article>)}
 </section>
}
