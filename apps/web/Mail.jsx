import React,{useState} from 'react'
import {Selecao} from './componentes/base.jsx'
import {Field,Form} from './campos.jsx'
import {Campo} from './Pecas.jsx'
import {Ato,Colecao,Item,Operacao,Resultado} from './Colecao.jsx'
export default function Mail({data,send}){
 const [kind,select]=useState(data.types[0]),[lang,language]=useState(data.langs[0]),[alias,pick]=useState(''),[r,show]=useState(null),[preview,display]=useState(null)
 const available=data.records.filter(x=>x.active),account=available.find(x=>x.alias===alias)||available[0],model=data.models[kind+lang]
 const ato=(op,args)=>({op,args,depois:x=>{display(null);show(x)}})
 const teste=op=>({op,send,prepara:f=>({kind,lang,alias:account.alias,sector:account.sector,values:{code:f.code,version:+f.version}})})
 return <section><h2>E-mail</h2><p>Contas que leem e enviam mensagens da fábrica. Neste ambiente a entrega vai só para uma caixa local de teste.</p>
 <Operacao titulo="Adicionar conta" op="account" principal>
  <Form op="account" send={send} title="Adicionar conta" prepara={f=>({read:'',send:'',...f,quota:+f.quota,interval:+f.interval})} depois={(x,form)=>show(null)}>
   <Field name="alias" label="Remetente" ajuda="A parte antes de @example.invalid."/><Field name="reply" label="Endereço de resposta" value="resposta@example.invalid"/>
   <Field name="sector" label="Setor" options={['QA','Suporte']} value="QA"/><Field name="read" label="Leitura" options={['IMAP','POP3','Gmail']} value="IMAP" optional vazio="Desativada"/><Field name="send" label="Envio" options={['SMTP','Gmail']} value="SMTP" optional vazio="Desativado"/>
   <Field name="folder" label="Pasta" options={[{id:'INBOX',name:'Entrada'},{id:'Archive',name:'Arquivo'}]} value="INBOX"/><Field name="interval" label="Intervalo mínimo em minutos" type="number" value="5" min="1" max="1440"/><Field name="quota" label="Limite de operações" type="number" value="20" min="1" max="100"/></Form></Operacao>
 {!account&&<p>Nenhuma conta cadastrada. Adicione a primeira para ler e enviar mensagens.</p>}
 {account&&<>
 <Campo rotulo="Conta">{l=><Selecao {...l} value={account.alias} onChange={e=>{pick(e.target.value);display(null);show(null)}}>{available.slice().reverse().map(x=><option key={x.alias} value={x.alias}>{x.sector} · {x.sender}</option>)}</Selecao>}</Campo>
 <Item titulo={account.sender} selo="Ativa" linhas={[`${account.used} de ${account.quota} operações · pasta ${account.folder==='INBOX'?'Entrada':'Arquivo'} · leitura a cada ${account.interval} min`]} acoes={<>
  {['read','send'].map(mode=>account[mode]&&<Ato key={mode} {...ato('test',{alias:account.alias,mode})}>{`Testar conexão ${account[mode]} · ${mode==='read'?'leitura':'envio'}`}</Ato>)}
  {account.read&&<Ato {...ato('receive',{alias:account.alias})}>Ler entrada</Ato>}<Ato {...ato('renew',{alias:account.alias})}>Renovar acesso</Ato>
  <Ato {...ato('disable',{alias:account.alias})} perigo confirma={`${account.sender} deixa de ler e enviar. As mensagens recebidas ficam guardadas.`}>Desativar conta</Ato></>}/>
 <Resultado r={r} fechar={()=>show(null)}/>
 <Colecao key={account.alias} de="messages" nome={['mensagem','mensagens']} titulo="Mensagens recebidas" ordem="recentes" fixos={{alias:account.alias}} vazio={['Nenhuma mensagem recebida','Use Ler entrada para buscar mensagens novas.']}>{x=>
  <Item key={x.id} titulo={`${x.count} mensagem(ns) em quarentena`} selo={x.tracking?'Encaminhada':'Em quarentena'} tecnico={{Lote:x.id}} acoes={!x.tracking&&<Ato op="forward" args={{message:x.id}}>Encaminhar à triagem</Ato>}/>}</Colecao>
 <h3>Modelos de mensagem</h3>
 <div className="conteudo-acoes"><Campo rotulo="Notificação">{l=><Selecao {...l} value={kind} onChange={e=>{select(e.target.value);display(null)}}>{data.types.map(k=><option key={k}>{k}</option>)}</Selecao>}</Campo>
 <Campo rotulo="Idioma">{l=><Selecao {...l} value={lang} onChange={e=>{language(e.target.value);display(null)}}>{data.langs.map(k=><option key={k} value={k}>{k==='en'?'Inglês':'Português'}</option>)}</Selecao>}</Campo></div>
 <p>Sai pela conta: {data.routes[account.sector+kind]||data.routes[account.sector+'*']||'nenhuma definida'}</p>
 {account.send&&<div className="conteudo-acoes"><Ato {...ato('route',{alias:account.alias,kind:'*'})}>Usar como padrão do setor</Ato><Ato {...ato('route',{alias:account.alias,kind})}>Usar nesta notificação</Ato></div>}
 <Operacao titulo="Editar modelo" op="model"><Form key={kind+lang+model.revision} op="model" send={send} title="Salvar nova versão" prepara={f=>({kind,lang,model:{subject:f.subject,text:f.text,html:f.html}})}>
  <Field name="subject" label="Assunto" value={model.subject}/><Field name="text" label="Texto" type="longo" value={model.text}/><Field name="html" label="Versão formatada (HTML)" type="longo" value={model.html}/></Form></Operacao>
 <Operacao titulo="Ver prévia ou testar entrega" op="preview"><Form {...teste('preview')} title={'Prévia da versão '+model.revision} depois={x=>{show(null);display(x)}}><Field name="code" label="Demanda" placeholder="D01"/><Field name="version" label="Versão da demanda" type="number" min="1" value="1"/></Form>
  {account.send&&<Form {...teste('deliver')} title="Testar entrega pela rota" depois={x=>{display(null);show(x)}}><Field name="code" label="Demanda da entrega" placeholder="D01"/><Field name="version" label="Versão da demanda na entrega" type="number" min="1" value="1"/></Form>}</Operacao>
 {preview&&<article aria-label="Prévia"><p>{preview.sender} · {preview.subject}</p><p>{preview.text}</p>
  <iframe title="Prévia móvel" sandbox="" style={{width:'100%',maxWidth:360}} srcDoc={'<style>body{overflow-wrap:anywhere}</style>'+preview.html}/></article>}
 </>}
 </section>
}
