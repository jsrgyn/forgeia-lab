import React from 'react'
import {Botao} from './componentes/base.jsx'
import {Field,Form} from './campos.jsx'
import {Acoes} from './Acoes.jsx'
import {Colecao,Consulta,Item,Operacao,abreRegistro} from './Colecao.jsx'
const pares=t=>Object.fromEntries(t.split('\n').map(x=>x.trim()).filter(Boolean).map(x=>{const i=x.indexOf('=');if(i<1)throw Error('No glossário, escreva um termo por linha: errado = certo.');return [x.slice(0,i).trim(),x.slice(i+1).trim()]}))
export default function TextReview({data,send,navigate,selectedAgent}){
  const g=data.guide
  return <section>
    <h2>Revisão de texto</h2>
    <p>Aponta erros e termos fora do guia da organização ({g.language}, versão {g.version}). Você decide cada sugestão.</p>
    <Acoes><Botao type="button" onClick={()=>navigate('Gateway de IA')}>Gerar no gateway</Botao></Acoes>
    <Operacao titulo="Revisar texto" op="review" principal><Form op="review" send={send} title="Revisar texto" prepara={f=>({source:'',text:'',...f})} depois={r=>abreRegistro(r.id)}>
      <Field name="source" label="Origem" optional vazio="Texto digitado" options={Object.entries(data.sources).map(([id,v])=>({id,name:v.slice(0,45)}))} ajuda="Um resultado do gateway ou o texto que você digitar."/>
      <Field name="text" label="Texto" type="longo" maxLength={512} optional/></Form></Operacao>
    <Colecao de="documents" nome={['revisão','revisões']} titulo="Revisões" ordem="recentes" aberto={selectedAgent} vazio={['Nenhuma revisão','Cole um texto e peça a primeira revisão.']}>{doc=>{const falta=doc.suggestions.filter(x=>!x.decision).length
      return <Item key={doc.id} id={doc.id} titulo={doc.original.slice(0,60)} selo={falta?`${falta} para decidir`:'Revisado'} linhas={[doc.label+' · guia versão '+doc.guide]} detalhe={()=><>
        <h5>Texto atual</h5><p>{doc.current}</p>
        {!doc.suggestions.length&&<p>Sem ocorrências nas regras configuradas.</p>}
        {doc.suggestions.map((x,index)=><section key={index} aria-label={'Sugestão '+(index+1)}><h5>{x.category}</h5><p><del>{x.before}</del> → <ins>{x.after}</ins> · {x.why}</p>
          {x.decision?<p>{x.decision} · {x.reason}</p>:<Form op="decide" send={send} title="Registrar decisão" extra={{id:doc.id,index}}><Field name="decision" label="Decisão" options={[{id:'aceitar',name:'Aceitar'},{id:'rejeitar',name:'Rejeitar'}]} value="aceitar"/><Field name="reason" label="Justificativa"/></Form>}</section>)}
        <Form op="rewrite" send={send} title="Gerar versão" extra={{id:doc.id}}><Field name="tone" label="Tom" options={data.tones} value={data.tones[0]}/><Field name="channel" label="Canal" options={data.channels} value={data.channels[0]}/></Form>
        {doc.variants.map((v,i)=><blockquote key={i} style={{whiteSpace:'pre-wrap'}}>{v.text}</blockquote>)}
        <Consulta titulo="Histórico de decisões">{doc.history.length?doc.history.map((h,i)=><p key={i}>{h.actor} · {h.decision} · {h.reason}</p>):<p>Nenhuma decisão ainda.</p>}</Consulta></>}/>}}</Colecao>
    <Operacao titulo="Guia de estilo da organização" op="guide" sobre="Vale para as próximas revisões. As anteriores guardam a versão que usaram."><Form op="guide" send={send} title="Salvar versão" prepara={f=>({language:f.language,glossary:pares(f.glossary||''),forbidden:(f.forbidden||'').split(',').map(x=>x.trim()).filter(Boolean)})}>
      <Field name="language" label="Idioma" options={data.languages} value={g.language}/>
      <Field name="forbidden" label="Termos proibidos" optional value={g.forbidden.join(', ')} ajuda="Separe por vírgula."/>
      <Field name="glossary" label="Glossário" type="longo" optional value={Object.entries(g.glossary).map(([a,b])=>a+' = '+b).join('\n')} ajuda="Um termo por linha: errado = certo."/></Form></Operacao>
  </section>
}
