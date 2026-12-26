import React,{useState} from 'react'
import {Field,Form,Marca} from './campos.jsx'
import {Ato,Colecao,Consulta,Item,Operacao,abreRegistro,baixar} from './Colecao.jsx'
export default function Studio({data,send,selectedAgent}){
  const [preview,show]=useState(null)
  const muda={send,depois:r=>{show(null);abreRegistro(r.id)}}
  return <section>
    <h2>Estúdio de imagem</h2>
    <p>Compõe peças com formas geométricas, no próprio laboratório. Os serviços externos de imagem estão desativados.</p>
    <Operacao titulo="Gerar peça" op="create" principal><Form op="create" {...muda} title="Gerar peça" limpa prepara={f=>({brief:f.brief,rights:'Própria',person:false})}>
      <Field name="brief" label="Descrição da peça" type="longo" maxLength={512} ajuda="Diga o tema e as formas. Por exemplo: círculos no oceano."/>
      <Marca name="noPerson" label="Sem pessoas identificáveis" obrigatorio/><Marca name="rights" label="Criação própria, sem marcas de terceiros" obrigatorio/></Form></Operacao>
    <Colecao de="pieces" nome={['peça','peças']} titulo="Peças" ordem="recentes" aberto={selectedAgent} filtros={{author:'Autoria'}} vazio={['Nenhuma peça','Descreva a primeira peça para o estúdio desenhar.']}>{p=>
      <Item key={p.id} id={p.id} titulo={p.spec.brief.slice(0,60)} selo={p.approved?'Aprovada':'Em revisão'} linhas={[`${p.spec.size} · ${p.label} · ${p.spec.palette} · marca ${p.spec.brand||'ausente'}`,'Autoria: '+p.author]} acoes={<>
        <Ato op="preview" args={{id:p.id}} depois={r=>show({id:p.id,...r})}>Ver imagem</Ato>{!p.approved&&<Ato op="approve" args={{id:p.id}}>Aprovar peça</Ato>}</>} detalhe={()=><>
        <Form op="edit" {...muda} title="Aplicar edição" extra={{id:p.id}}><Field name="instruction" label="Mudança" options={data.edits} value={data.edits[0]}/><Field name="size" label="Tamanho para redimensionar" options={data.sizes} value={data.sizes[0]}/></Form>
        {p.approved&&<><Form op="export" send={send} title="Exportar peça" extra={{id:p.id}} depois={r=>baixar(r.content,'arte-'+r.hash.slice(0,10)+'.'+r.format.toLowerCase())}><Field name="format" label="Formato" options={data.formats} value={data.formats[0]}/></Form>
          <Form op="apply" send={send} title="Inserir imagem" extra={{id:p.id}} prepara={f=>({design:'',...f})} depois={(r,form)=>baixar(r.html,form.elements.target.value+'.html',false,'text/html')}><Field name="target" label="Onde usar" options={['post','documento','protótipo']} value="post"/><Field name="design" label="Design para protótipo" options={Object.entries(data.designs).map(([id,name])=>({id,name}))} optional/></Form></>}
        <Consulta titulo="Direitos e proveniência" r={p}/></>}>
        {preview?.id===p.id&&preview.hash===p.hash&&<img style={{display:'block',maxHeight:440}} src={'data:image/png;base64,'+preview.content} alt={p.spec.brief}/>}</Item>}</Colecao>
    <Consulta titulo="Serviços externos previstos" r={data.vendors}/>
  </section>
}
