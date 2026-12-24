import React,{useState} from 'react'

export default function Interop({data,send}){
  const [pack,set]=useState()
  async function receive(e){
    e.preventDefault()
    const file=new FormData(e.currentTarget).get('file')
    if(file.size>2000000)return set({error:'Limite de 2 MB'})
    const reader=new FileReader()
    reader.onload=async()=>set(await send('import',{archive:reader.result.split(',')[1],binding:'staging-local'}))
    reader.readAsDataURL(file)
  }
  return <section style={{overflowWrap:'anywhere'}}>
    <h2>Interoperabilidade</h2>
    <p>Contrato {data.contract} · pacotes assinados · apenas laboratório. Os conectores externos ficam nas centrais de APIs e MCP.</p>
    {data.env==='staging'&&<form onSubmit={receive}>
      <p>Destino do webhook · staging-local. Habilite Personas e kits e cadastre a área antes de importar. A ativação exige aprovação.</p>
      <label>Pacote ZIP<input type="file" accept=".zip" name="file" required/></label>
      <button>Validar e importar</button>
    </form>}
    {pack&&<article><p>{pack.error||pack.fingerprint}</p>
      {pack.archive?<a download="kit.zip" href={'data:application/zip;base64,'+pack.archive}>Baixar pacote assinado</a>:pack.refs&&<p>Importado para revisão · {pack.binding}</p>}</article>}
    {data.packages.map(k=><article key={k.id}>
      <h3>{k.name} · {k.version}</h3>
      <p>{k.license} · compatível com {k.compatible}</p>
      <details><summary>Dependências</summary><ul>{k.dependencies.map(x=><li key={x}>{x}</li>)}</ul></details>
      {data.env==='simulation'&&k.personas.map(p=><button key={p.id} onClick={async()=>set(await send('export',{kit:k.id,persona:p.id}))}>Exportar {k.name} com {p.name}</button>)}
    </article>)}
  </section>
}
