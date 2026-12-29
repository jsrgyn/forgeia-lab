import React,{useState} from 'react'
import {AreaTexto,Botao,Caixa,Selecao} from './componentes/base.jsx'
import {Campo,Dados} from './Pecas.jsx'
import {Ato,Colecao,Item,Operacao,baixar} from './Colecao.jsx'
export default function Units({data}){
 const [name,pick]=useState(Object.keys(data.templates)[0]),texto=n=>JSON.stringify(data.templates[n],null,2),[json,edit]=useState(texto(name)),[preview,show]=useState(),[aviso,avisa]=useState('')
 function reset(v){edit(v);show(null);avisa('')}
 return <section>
  <h2>Novo escritório por modelo</h2>
  <p>Cria um escritório a partir de um modelo, com um processo de simulação para você ajustar. Confira o destino antes de importar.</p>
  <Operacao titulo="Criar por modelo" op="import" principal aberta>
   <Campo rotulo="Modelo de escritório">{l=><Selecao {...l} value={name} onChange={e=>{pick(e.target.value);reset(texto(e.target.value))}}>{Object.keys(data.templates).map(x=><option key={x}>{x}</option>)}</Selecao>}</Campo>
   <details><summary>Usar ou ajustar um arquivo</summary>
    <p><Botao type="button" onClick={()=>baixar(texto(name),'unidade-v1.json',false,'application/json')}>Exportar modelo</Botao></p>
    <Campo rotulo="Arquivo exportado (JSON)" erro={aviso}>{l=><Caixa {...l} type="file" accept=".json" onChange={async e=>{const f=e.target.files[0];if(!f)return;if(f.size>6000)avisa('O arquivo passa do limite de 6 kB.');else reset(await f.text())}}/>}</Campo>
    <Campo rotulo="Conteúdo do modelo" ajuda="Formato JSON. Só o modelo e os papéis: nenhuma pessoa ou senha.">{l=><AreaTexto {...l} rows="9" value={json} onChange={e=>reset(e.target.value)}/>}</Campo></details>
   <Ato op="preview" args={{json}} principal={!preview} depois={show}>Conferir prévia</Ato>
   {preview&&<section aria-label="Prévia"><h3>{preview.template} · {preview.count} etapas</h3><Dados itens={Object.entries(preview.mapping)}/>
    <Ato op="import" args={{json,token:preview.token}} principal confirma="Cria o escritório e um processo de simulação nesta fábrica. Dá para reverter depois." depois={()=>show(null)}>Importar escritório</Ato></section>}</Operacao>
  <Colecao de="records" nome={['escritório','escritórios']} titulo="Escritórios criados por modelo" ordem="recentes" vazio={['Nenhum escritório criado por modelo','Escolha um modelo, confira a prévia e importe.']}>{r=>
   <Item key={r.id} titulo={r.name} selo={r.enabled?'Ativo':'Revertido'} acoes={r.enabled&&<Ato op="undo" args={{id:r.id}} perigo confirma="O escritório e o processo criados com ele são arquivados. O histórico continua.">Reverter</Ato>}/>}</Colecao>
 </section>
}
