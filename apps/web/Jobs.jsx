import React,{useEffect,useState} from 'react'

const controls={fila:['pausar','cancelar'],executando:['pausar','cancelar'],pausado:['retomar','cancelar'],falhas:['reprocessar','cancelar'],aguardando:['cancelar']}
export default function Jobs({session,post,item,edit}){
  const [data,setData]=useState()
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  const [emergency,setEmergency]=useState(false)
  async function load(action='listar',specialty='',id=0){
    setBusy(true)
    try{
      setData(await post('jobs/'+session.project,{code:item.code,version:item.version,action,specialty,id,emergency},session.csrf))
      setError(action==='rascunho'?'Rascunho enviado. Selecione o perfil revisor do catálogo para examinar o DNA.':'')
    }catch(e){setError(e.message)}
    finally{setBusy(false)}
  }
  useEffect(()=>{load()},[])
  useEffect(()=>{
    if(!busy&&data?.jobs.some(j=>['fila','executando'].includes(j.state))){
      const timer=setTimeout(()=>load(),1800)
      return ()=>clearTimeout(timer)
    }
  },[data,busy])
  const ops=data?.role==='Operações'
  const author=data?.role==='Autoria'
  return <fieldset className="jobs" disabled={busy}>
    <h3>{session.trial?'Agentes simulados':'Agentes'}</h3>
    <span>Versão {item.version} · 2 vagas comuns e 1 de emergência</span>
    <p role="alert">{error}</p>
    {!!data?.blocked.length&&<p>Aguarda publicação de {data.blocked.join(', ')}</p>}
    {ops&&<label><input type="checkbox" checked={emergency} onChange={e=>setEmergency(e.target.checked)}/> Vaga de emergência</label>}
    <nav><button onClick={()=>load()}>Atualizar trabalhos</button>
      {data?.choices.filter(s=>ops||author||(s==='QA'&&data.role==='QA')).map(s=>
        <button key={s} disabled={data.jobs.some(j=>j.version===item.version&&j.specialty===s)} onClick={()=>load('solicitar',s)}>Solicitar · {s}</button>)}
    </nav>
    {!session.trial&&Object.entries(data?.engines||{}).map(([kind,e])=><p key={kind}>{kind} · quem responde: <b>{e.name}</b>{e.apt?'.':'. Se você solicitar, o trabalho fica aguardando: '+e.reason}</p>)}
    <h4>DNA fixado por execução</h4>
    {!data&&!error&&<p>Carregando execuções…</p>}
    {data&&!data.jobs.length&&<p>Sem dados de execução ou DNA fixado.</p>}
    {data?.jobs.map(j=>{
      const question=j.audit.find(a=>a.saida?.pergunta)?.saida.pergunta
      return <div key={j.id} className="job">
        <b>#{j.id} · {j.specialty} · {j.state}</b>
        <span>v{j.version} · Tentativas {j.attempts}/3 {j.emergency?'· Emergência':''}</span>
        <details><summary>DNA fixado · v{j.version}</summary>
          {Object.entries(j.contexto.documentos).map(([name,d])=><p key={name}>{name} #{d.id} · v{d.version} · SHA-256 {d.hash}</p>)}
        </details>
        {j.lease&&<span>Posse até {new Date(j.lease).toLocaleTimeString('pt-BR',{timeZone:'America/Sao_Paulo'})}</span>}
        {question&&<p>{question}</p>}
        {j.waits&&<p role="status">Aguardando provedor. {j.waits}</p>}
        {j.state==='aguardando'&&!j.waits&&author&&<button onClick={edit}>Responder em Regras e salvar nova versão</button>}
        {j.result&&<>
          <p>{j.result.setor} · Líder {j.result.lider} · Responsável {j.result.responsavel} · {j.result.duracao_ms} ms</p>
          {j.result.saida.fontes?.length>0&&<><h5>Fontes usadas</h5><ul>{j.result.saida.fontes.map((f,i)=><li key={i}><b>{f.fonte} · v{f.versao}</b>{f.obrigatoria?' · regra obrigatória':''}<br/>{f.trecho}</li>)}</ul></>}
          <pre>{JSON.stringify(j.result.saida,null,2)}</pre>
          {j.result.incertezas.map(x=><p key={x}>{x}</p>)}
        </>}
        {item.version===j.version&&j.result?.saida.proposta_DNA&&session.editorial==='autor'&&
          <button onClick={()=>load('rascunho','',j.id)}>Enviar rascunho para revisão de DNA</button>}
        <details><summary>Contexto, evidências e tentativas</summary>
          <pre>{JSON.stringify({contexto:j.contexto,evidencias:j.result?.evidencias,historico:j.audit},null,2)}</pre>
        </details>
        {j.version===item.version&&<nav>{(j.waits?['retomar','cancelar']:controls[j.state]||[]).filter(x=>ops||(author&&x!=='reprocessar')).map(x=>
          <button key={x} onClick={()=>load(x,'',j.id)}>{x} trabalho</button>)}</nav>}
      </div>
    })}
  </fieldset>
}
