import React,{useState} from 'react'
import {Field,Form} from './campos.jsx'
import {Detalhes} from './Pecas.jsx'
import {Ato,Colecao,Item,Leitura,Operacao,Resultado,abreRegistro,baixar} from './Colecao.jsx'
const ler=f=>new Promise((ok,no)=>{const r=new FileReader();r.onload=()=>ok(r.result.split(',')[1]);r.onerror=()=>no(Error('Não foi possível ler o arquivo.'));r.readAsDataURL(f)})
export default function Documents({data,send,selectedAgent}){
  const [check,status]=useState(null)
  const nome=(d,parte)=>(parte?'pagina-2-':'documento-')+d.id+'.'+d.format.toLowerCase()
  return <section>
    <h2>Documentos locais</h2>
    <p>Gera documentos do Office e PDF com o modelo da organização: {data.template.title}, versão {data.template.version}.</p>
    <Operacao titulo="Gerar documento" op="generate" principal><Form op="generate" send={send} title="Gerar documento" prepara={f=>{const v=f.values.split(',').map(Number);if(v.some(isNaN))throw Error('Nas quantidades, use só números separados por vírgula.');return {...f,values:v}}} depois={r=>abreRegistro(r.id)}>
      <Field name="format" label="Formato do documento" options={data.formats} value={data.formats[0]}/>
      <Field name="old" label="Texto anterior para revisão DOCX" ajuda="Aparece como trecho substituído na revisão."/><Field name="text" label="Texto proposto" type="longo"/>
      <Field name="values" label="Quantidades" placeholder="10,20" ajuda="Separe por vírgula. O preço de cada unidade é 2."/></Form></Operacao>
    <Colecao de="documents" nome={['documento','documentos']} titulo="Documentos" ordem="recentes" aberto={selectedAgent} filtros={{format:'Formato'}} vazio={['Nenhum documento','Gere o primeiro com o modelo da organização.']}>{d=>
      <Item key={d.id} id={d.id} titulo={`${d.format} · ${d.approved?'Aprovado':'Aguardando revisão'}`} selo={d.approved?'Aprovado':'Em revisão'} linhas={['Autoria: '+d.author]} rotulo="Ver conferência" detalhe={()=><><h5>Conferência do arquivo</h5><Leitura r={{...d.checks,split:undefined}}/><Detalhes itens={{'SHA-256':d.hash,Documento:d.id}}/></>} acoes={d.approved?<>
        <Ato op="download" args={{id:d.id}} depois={r=>baixar(r.content,nome(r))}>Baixar arquivo</Ato>{d.format==='PDF'&&<Ato op="download" args={{id:d.id}} depois={r=>baixar(r.checks.split,nome(r,true))}>Baixar segunda página</Ato>}</>:<Ato op="approve" args={{id:d.id}}>Aprovar documento</Ato>}/>}</Colecao>
    <Operacao titulo="Inspecionar original Office" op="inspect" sobre="Confere o arquivo sem alterar nada."><Form op="inspect" send={send} title="Inspecionar sem alterar" prepara={async(f,d)=>{const x=d.get('file');if(x.size>300000)throw Error('O arquivo passa de 300 kB.');return {file:undefined,content:await ler(x)}}} depois={status}>
      <Field name="file" label="Arquivo DOCX, XLSX ou PPTX" type="file" accept=".docx,.xlsx,.pptx"/></Form><Resultado titulo="Original preservado" r={check} fechar={()=>status(null)}/></Operacao>
    <Operacao titulo="Modelo da organização" op="template"><Form op="template" send={send} title="Salvar nova versão"><Field name="title" label="Título" value={data.template.title}/></Form></Operacao>
  </section>
}
