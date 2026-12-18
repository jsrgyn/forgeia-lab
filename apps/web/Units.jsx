import React,{useState} from 'react'
export default function Units({data,send}){
 const [name,pick]=useState(Object.keys(data.templates)[0])
 const [json,edit]=useState(JSON.stringify(data.templates[name],null,2))
 const [preview,show]=useState()
 function reset(v){edit(v);show(null)}
 return <>
  <h2>Assistente de nova unidade</h2>
  <p>O arquivo contém apenas o modelo e referências de papéis. Confira o destino antes de importar.</p>
  <label>Modelo de unidade<select value={name} onChange={e=>{pick(e.target.value);reset(JSON.stringify(data.templates[e.target.value],null,2))}}>
   {Object.keys(data.templates).map(x=><option key={x}>{x}</option>)}
  </select></label>
  <p><a style={{color:'#99efdc'}} download="unidade-v1.json" href={'data:application/json;charset=utf-8,'+encodeURIComponent(JSON.stringify(data.templates[name],null,2))}>Exportar modelo v1</a></p>
  <label>Arquivo JSON<input type="file" accept=".json" onChange={async e=>{const f=e.target.files[0];if(f)reset(f.size>6000?'Arquivo excede o limite':await f.text())}}/></label>
  <label>Configuração declarativa<textarea rows="9" style={{width:'98%'}} value={json} onChange={e=>reset(e.target.value)}/></label>
  <button onClick={async()=>show(await send('preview',{json}))}>Conferir prévia</button>
  {preview&&<><p>{preview.template} · {preview.count} etapas</p>
   {Object.entries(preview.mapping).map(([k,v])=><p key={k}>{k} → {v}</p>)}
   <button onClick={async()=>{if(confirm('Criar unidade e simulação local?')){await send('import',{json,token:preview.token});show(null)}}}>Importar unidade</button></>}
  <h3>Unidades cadastradas</h3>
  {!data.records.length&&<p>Sem unidades importadas.</p>}
  {data.records.map(r=><article key={r.id}>{r.name} · {r.enabled?'Ativa':'Revertida'}{r.enabled&&<button onClick={()=>confirm('Arquivar unidade e processo?')&&send('undo',{id:r.id})}>Reverter</button>}</article>)}
 </>
}
