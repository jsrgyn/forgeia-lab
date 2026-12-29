import React,{useState} from 'react'
import {Botao} from './componentes/base.jsx'
import {Field,Form} from './campos.jsx'
import {Ato,Colecao,Consulta,Item,Operacao,baixar} from './Colecao.jsx'
export default function Video({data,send}){
  const [ver,set]=useState(null)
  return <section>
    <h2>Vídeo local</h2>
    <p>Monta um vídeo de até 30 segundos com cartões de imagem, legendas e som de marcação, sem fala. Nada é publicado.</p>
    <Operacao titulo="Montar vídeo" op="submit" principal><Form op="submit" send={send} title="Montar vídeo" prepara={f=>({...f,seconds:+f.seconds,budget:+f.budget,scenes:f.script.split('\n').filter(Boolean)})} depois={()=>set(null)}>
      <Field name="script" label="Roteiro" type="longo" ajuda="Uma cena por linha, com até 65 caracteres."/>
      <Field name="profile" label="Formato" options={Object.keys(data.profiles)} value={Object.keys(data.profiles)[0]}/>
      <Field name="seconds" label="Segundos por cena" type="number" min="1" max="10" value="3"/>
      <Field name="budget" label="Orçamento em créditos" type="number" min="1" value="30" ajuda="Um crédito fictício por segundo."/>
      <Field name="adapter" label="Montagem" options={[{id:'local',name:'Programa local (FFmpeg)'},{id:'contrato',name:'Simular serviço externo, desativado'}]} value="local"/></Form></Operacao>
    <Colecao de="jobs" nome={['montagem','montagens']} titulo="Montagens" ordem="recentes" filtros={{status:'Situação',profile:'Formato'}} vazio={['Nenhuma montagem','Escreva um roteiro curto e monte o primeiro vídeo.']}>{j=>
      <Item key={j.id} titulo={`${j.scenes[0]} · ${j.status} · ${j.duration} s`} selo={j.status} linhas={[`${j.label} · formato ${j.profile} · ${j.author}`]} rotulo="Ver cenas" detalhe={()=><><ol>{j.storyboard.map(s=><li key={s.start}>{s.start}–{s.end} s · {s.text}</li>)}</ol><Consulta titulo="Acessibilidade e proveniência" r={j}/></>} acoes={<>
        {j.status==='Na fila'&&<><Botao type="button" onClick={()=>send()}>Atualizar montagem</Botao><Ato op="cancel" args={{id:j.id}} confirma="A montagem sai da fila. Você pode retomar depois.">Cancelar montagem</Ato></>}
        {['Cancelado','Falha','Na fila'].includes(j.status)&&<Ato op="resume" args={{id:j.id}}>Retomar montagem</Ato>}
        {['Concluído','Aprovado'].includes(j.status)&&<Ato op="preview" args={{id:j.id}} depois={r=>set({id:j.id,...r})}>Ver miniatura e legendas</Ato>}
        {j.status==='Concluído'&&<Ato op="approve" args={{id:j.id}}>Aprovar vídeo</Ato>}
        {j.status==='Aprovado'&&<Ato op="download" args={{id:j.id}} depois={r=>baixar(r.content,j.id+'.mp4')}>Baixar MP4</Ato>}</>}>
        {ver?.id===j.id&&<><img alt={j.scenes[0]} src={'data:image/png;base64,'+ver.thumbnail}/><pre tabIndex={0} aria-label="Legendas">{ver.vtt}</pre>
          <div className="acoes"><Botao type="button" onClick={()=>baixar(ver.srt,'legenda.srt',false)}>Salvar SRT</Botao><Botao type="button" onClick={()=>baixar(ver.vtt,'legenda.vtt',false)}>Salvar WebVTT</Botao></div></>}</Item>}</Colecao>
  </section>
}
