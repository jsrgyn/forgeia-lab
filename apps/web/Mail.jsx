import React,{useState} from 'react'
export default function Mail({data,send}){
 const [kind,select]=useState(data.types[0])
 const [lang,language]=useState(data.langs[0])
 const [alias,pick]=useState('')
 const [feedback,show]=useState('')
 const [preview,display]=useState(null)
 const available=data.records.filter(x=>x.active)
 const account=available.find(x=>x.alias===alias)||available[0]
 const model=data.models[kind+lang]
 async function run(op,d){
   display(null);show('')
   const result=await send(op,d)
   if(result)op==='preview'?display(result):show(JSON.stringify(result))
 }
 function add(e){
   e.preventDefault()
   const d=Object.fromEntries(new FormData(e.currentTarget))
   run('account',{...d,quota:Number(d.quota),interval:Number(d.interval)})
 }
 function edit(e){
   e.preventDefault()
   const d=Object.fromEntries(new FormData(e.currentTarget))
   const op=e.nativeEvent.submitter.value
   if(op==='model')return run(op,{kind,lang,model:{subject:d.subject,text:d.text,html:d.html}})
   run(op,{kind,lang,alias:account.alias,sector:account.sector,values:{code:d.code,version:Number(d.version)}})
 }
 return <section><h2>E-mail</h2><p>Apenas laboratório · TLS local, OAuth simulado. Entrega exclusiva para caixa@example.invalid.</p>
 <form onSubmit={add}>
 <label>Remetente antes de @example.invalid<input name="alias" required/></label>
 <label>Resposta<input name="reply" required defaultValue="resposta@example.invalid"/></label>
 <label>Setor<select name="sector"><option>QA</option><option>Suporte</option></select></label>
 <label>Leitura<select name="read"><option>IMAP</option><option>POP3</option><option>Gmail</option><option value="">Desativada</option></select></label>
 <label>Envio<select name="send"><option>SMTP</option><option>Gmail</option><option value="">Desativado</option></select></label>
 <label>Pasta<select name="folder"><option>INBOX</option><option>Archive</option></select></label>
 <label>Intervalo mínimo em minutos<input name="interval" type="number" defaultValue="5" min="1" max="1440"/></label>
 <label>Cota de operações<input type="number" name="quota" min="1" max="100" defaultValue="20"/></label>
 <button>Adicionar conta</button></form>
 <p role="status">{feedback}</p>
 {!account&&<p>Nenhuma conta cadastrada.</p>}
 {account&&<>
 <label>Conta<select value={account.alias} onChange={e=>{pick(e.target.value);display(null)}}>{available.map(x=><option key={x.alias} value={x.alias}>{x.sector} · {x.sender}</option>)}</select></label>
 <p>{account.used}/{account.quota} · {account.folder} · {account.interval} min</p>
 <nav>{['read','send'].map(mode=>account[mode]&&<button key={mode} onClick={()=>run('test',{alias:account.alias,mode})}>Testar conexão {account[mode]} · {mode==='read'?'leitura':'envio'}</button>)}
 {account.read&&<button onClick={()=>run('receive',{alias:account.alias})}>Ler entrada</button>}
 <button onClick={()=>run('renew',{alias:account.alias})}>Renovar acesso</button>
 <button onClick={()=>run('disable',{alias:account.alias})}>Desativar conta</button></nav>
 {data.messages.filter(x=>x.alias===account.alias).map(x=><article key={x.id}>{x.id.slice(0,8)} · {x.count} em quarentena
 {x.tracking?' · Encaminhada':<button onClick={()=>run('forward',{message:x.id})}>Encaminhar à triagem</button>}</article>)}
 <h3>Modelos de mensagem</h3>
 <label>Notificação<select value={kind} onChange={e=>{select(e.target.value);display(null)}}>{data.types.map(k=><option key={k}>{k}</option>)}</select></label>
 <label>Idioma<select value={lang} onChange={e=>{language(e.target.value);display(null)}}>{data.langs.map(k=><option key={k}>{k}</option>)}</select></label>
 {account.send&&<nav><button onClick={()=>run('route',{alias:account.alias,kind:'*'})}>Usar como padrão do setor</button>
 <button onClick={()=>run('route',{alias:account.alias,kind})}>Usar nesta notificação</button></nav>}
 <p>Rota de entrega · {data.routes[account.sector+kind]||data.routes[account.sector+'*']||'Sem conta'}</p>
 <form key={kind+lang+model.revision} onSubmit={edit}>
 <label>Assunto<input name="subject" defaultValue={model.subject}/></label>
 <label>Texto<textarea name="text" defaultValue={model.text}/></label>
 <label>HTML<textarea name="html" defaultValue={model.html}/></label>
 <button value="model">Salvar nova versão</button>
 <label>Demanda<input name="code" required placeholder="D01"/></label>
 <label>Versão da demanda<input name="version" type="number" min="1" defaultValue="1"/></label>
 <button value="preview">Prévia da versão {model.revision}</button>
 {account.send&&<button value="deliver">Testar entrega pela rota</button>}</form>
 {preview&&<article><p>{preview.sender} · {preview.subject}</p><p>{preview.text}</p>
 <iframe title="Prévia móvel" sandbox="" style={{width:'100%',maxWidth:360}} srcDoc={'<style>body{overflow-wrap:anywhere}</style>'+preview.html}/></article>}
 </>}
 </section>
}
