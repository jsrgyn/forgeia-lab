import React from 'react'
import {Botao} from './componentes/base.jsx'
import {Field,Form} from './campos.jsx'
import {Ato,Colecao,Consulta,Item,Operacao,baixar} from './Colecao.jsx'
export default function AudioLab({data,send,navigate}){
  return <section>
    <h2>Áudio local</h2>
    <p>Transforma um texto curto em sons de marcação, sem voz humana, para ensaiar narrações. Não imita vozes nem usa serviço externo.</p>
    <Operacao titulo="Gerar áudio" op="submit" principal><Form op="submit" send={send} title="Gerar áudio" prepara={f=>({...f,start:+(f.start||0),end:+(f.end||0),voice:'tonal'})}>
      <Field name="text" label="Roteiro curto" type="longo" maxLength={150}/><Field name="language" label="Idioma" options={[{id:'pt-BR',name:'Português'},{id:'en',name:'Inglês'},{id:'es',name:'Espanhol'}]} value="pt-BR"/>
      <Field name="start" label="Começar no caractere" type="number" min="0" value="0"/><Field name="end" label="Terminar antes do caractere" type="number" min="1" optional ajuda="Vazio usa o texto até o fim."/></Form></Operacao>
    <Colecao de="jobs" nome={['narração','narrações']} titulo="Narrações" ordem="recentes" filtros={{status:'Situação',language:'Idioma'}} vazio={['Nenhuma narração','Escreva um texto curto e gere o primeiro áudio.']}>{j=>
      <Item key={j.id} titulo={`${j.status} · ${j.voice}`} selo={j.status} linhas={[j.label+' · '+j.excerpt,j.checks&&'Transcrição · '+j.checks.transcript,j.checks&&`Erro por palavra · ${j.checks.wer*100}%`,j.checks&&`Volume máximo de ${j.checks.before} para ${j.checks.after} · ${j.checks.seconds} s`]} acoes={<>
        {j.status==='Na fila'&&<><Botao type="button" onClick={()=>send()}>Atualizar narração</Botao><Ato op="cancel" args={{id:j.id}} confirma="A narração sai da fila. Você pode retomar depois.">Cancelar narração</Ato></>}
        {['Na fila','Cancelado','Falha'].includes(j.status)&&<Ato op="resume" args={{id:j.id}}>Retomar narração</Ato>}
        {j.status==='Concluído'&&<Ato op="approve" args={{id:j.id}}>Aprovar áudio</Ato>}
        {j.status==='Aprovado'&&<><Ato op="download" args={{id:j.id}} depois={r=>baixar(r.content,j.id+'.wav')}>Baixar WAV</Ato><Ato op="video" args={{id:j.id,profile:'16:9'}} depois={()=>navigate('Vídeo local')}>Usar no vídeo 16:9</Ato></>}</>}>
        <Consulta titulo="Proveniência" r={j}/></Item>}</Colecao>
  </section>
}
