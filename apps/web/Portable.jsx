import React,{useContext,useState} from 'react'
import {Botao,Caixa,Selecao} from './componentes/base.jsx'
import {Acoes} from './Acoes.jsx'
import {Campo,Dados,Detalhes} from './Pecas.jsx'
import {Ato,Colecao,Consulta,Item,Operacao,Tela,baixar,dataHora,todos} from './Colecao.jsx'
export default function Portable({data,send,navigate}){
 const t=useContext(Tela),[roots,select]=useState([]),[preview,show]=useState(null),[status,notify]=useState(''),[items,guarda]=useState([])
 const change=next=>{select(next);show(null);notify('')},tudo=async()=>{const l=await todos(t,['records']);guarda(l);return l}
 async function branch(root){
   const l=await tudo(),selected=new Set([root]);let previous=0
   while(previous!==selected.size){previous=selected.size;for(const x of l)if(['Estrutura','Vínculos'].includes(x.type)&&x.requires.some(id=>selected.has(id)))selected.add(x.id)}
   change([...new Set([...roots,...selected])])
 }
 async function download(){
   const grant=await send('export',{roots,review:preview.review});if(!grant)return
   const r=await send('download',grant);if(!r)return
   baixar(r.zip,'forgeia-config.zip',true,'application/zip');change([]);notify('Arquivo ZIP emitido. O registro fica no histórico do módulo.')
 }
 const vazios=data.types.filter(x=>!data.records.some(y=>y.type===x))
 return <section><h2>Portabilidade</h2>
   <p>Leva configurações desta fábrica para outro ambiente em um arquivo assinado. Não leva tarefas, contas, dados de clientes nem credenciais. Projeto: {data.project}.</p>
   <Acoes><Botao type="button" onClick={()=>navigate('Biblioteca editorial')}>Assistente ZIP editorial</Botao></Acoes>
   <h3>Exportar</h3><p>Marque o que vai no arquivo e confira as dependências antes de exportar.</p>
   <div className="conteudo-acoes"><Botao type="button" onClick={async()=>change((await tudo()).map(x=>x.id))}>Selecionar tudo</Botao><Botao type="button" disabled={!roots.length} onClick={()=>change([])}>Limpar seleção</Botao>
     <Ato op="preview" principal disabled={!roots.length} fazer={async()=>{await tudo();show(await send('preview',{roots}))}}>Conferir dependências</Ato><span role="status">{roots.length} selecionada(s)</span></div>
   {preview&&<section className="resultado" aria-label="Conferência"><h3>{preview.included.length} configurações · {preview.omitted.length} omitidas</h3><Dados itens={Object.entries(preview.counts)}/>
     <Consulta titulo="Dependências e omissões"><Colecao de="records" itens={items.map(x=>({...x,situacao:roots.includes(x.id)?'Selecionada':preview.included.includes(x.id)?'Dependência':'Omitida'}))} so nome={['configuração','configurações']} filtros={{situacao:'Situação'}}>{x=><Item key={x.id} titulo={x.label} selo={x.situacao} linhas={[x.type+' · '+x.sensitivity]}/>}</Colecao></Consulta>
     <Ato op="export" fazer={download} principal>Exportar ZIP assinado</Ato></section>}
   <p role="status">{status}</p>
   <Colecao de="records" nome={['configuração','configurações']} filtros={{type:'Tipo de configuração',sensitivity:'Sensibilidade'}} vazio={['Nada para exportar','As configurações aprovadas desta fábrica aparecem aqui.']}>{x=>
     <Item key={x.id} titulo={x.label} selo={x.type} linhas={[`Versão ${x.version} · ${x.sensitivity}`]} acoes={<><label><Caixa type="checkbox" aria-label={x.label} checked={roots.includes(x.id)} onChange={e=>change(e.target.checked?[...roots,x.id]:roots.filter(k=>k!==x.id))}/> Incluir</label>{x.type==='Estrutura'&&<Botao type="button" onClick={()=>branch(x.id)}>{'Incluir ramo · '+x.label}</Botao>}</>}/>}</Colecao>
   {vazios.length>0&&!data.cortes?.records&&<p>Ainda sem registros: {vazios.join(', ')}.</p>}
   <ImportPanel send={send}/>
 </section>
}
const ACAO={criar:'Criar',ignorar:'Ignorar',atualizar:'Atualizar',duplicar:'Duplicar',remapear:'Ligar a outro'}
function ImportPanel({send}){
 const [zip,file]=useState(''),[choices,choose]=useState({}),[bindings,bind]=useState({}),[plan,set]=useState(),[stale,invalidate]=useState(true),[history,list]=useState(null),[status,notice]=useState('')
 const call=(op,extra={})=>send('promote',{op,...extra}),change=(id,attrs)=>{choose({...choices,[id]:{...choices[id],...attrs}});invalidate(true)}
 async function read(e){
   const f=e.target.files[0];set(null);choose({});bind({});file('');invalidate(true)
   if(!f||f.size>2000000)return notice('Selecione um ZIP de até 2 MB.')
   const r=new FileReader();r.onload=()=>{file(r.result.split(',')[1]);notice('')};r.readAsDataURL(f)
 }
 async function preview(){const r=await call('preview',{zip,choices,bindings});if(r){set(r);invalidate(false);notice('Confira o plano e o destino.')}}
 async function apply(){const r=await call('apply',{zip,choices,bindings,approval:plan.approval,confirm:true});if(r){notice(r.repeated?'Esta versão já estava registrada.':`Versão guardada com ${r.count} itens inativos.`);invalidate(true)}}
 async function restore(x){const r=await call('restore',{seq:x.seq,approval:x.approval});if(r){list(null);invalidate(true);notice(`Versão restaurada com ${r.count} itens.`)}}
 async function reexport(){const r=await call('export');if(r){baixar(r.zip,'reexportacao.zip',true,'application/zip');invalidate(true)}}
 return <Operacao titulo="Importar e comparar ZIP" sobre="O que chega fica inativo até alguém revisar aqui. Dados sensíveis pedem um nome local, sem credencial.">
   <Campo rotulo="Pacote assinado">{l=><Caixa {...l} type="file" accept=".zip" onChange={read}/>}</Campo>
   <div className="conteudo-acoes"><Botao type="button" className="principal" disabled={!zip} onClick={preview}>Prévia sem aplicação</Botao></div>
   {plan&&<><p>De {plan.origin.environment} · {plan.origin.project} para {plan.destination}, revisão {plan.revision}</p><Detalhes itens={{Impressão:plan.hash}}/>
    <Colecao de="plano" itens={plan.records.map(x=>({...x,situacao:x.exists?(x.changed?'Diferente':'Igual'):'Novo'}))} so nome={['item','itens']} filtros={{situacao:'Comparação',type:'Tipo'}}>{x=>{const a=choices[x.id]?.action||x.action
      return <Item key={x.id} titulo={x.label} selo={x.situacao} linhas={[x.type+' · vai '+(ACAO[a]||a).toLowerCase()]}>
        <Campo rotulo="Ação">{l=><Selecao {...l} value={a} onChange={e=>change(x.id,{action:e.target.value})}>{Object.entries(ACAO).map(([k,n])=><option key={k} value={k}>{n}</option>)}</Selecao>}</Campo>
        {a==='duplicar'&&<Campo rotulo="Novo nome">{l=><Caixa {...l} value={choices[x.id]?.name||''} onChange={e=>change(x.id,{name:e.target.value})}/>}</Campo>}
        {a==='remapear'&&<Campo rotulo="Ligar a">{l=><Selecao {...l} value={choices[x.id]?.to||''} onChange={e=>change(x.id,{to:e.target.value})}><option value="">Escolha</option>{plan.targets.filter(y=>y.type===x.type).map(y=><option key={y.id} value={y.id}>{y.label}</option>)}</Selecao>}</Campo>}
        {x.sensitive&&<Campo rotulo="Nome local">{l=><Caixa {...l} value={bindings[x.id]||''} onChange={e=>{bind({...bindings,[x.id]:e.target.value});invalidate(true)}}/>}</Campo>}</Item>}}</Colecao>
    <p role="status">{stale?'Você mudou algo. Refaça a prévia.':plan.missing.length?plan.missing.length+' itens ainda sem nome local.':'Tudo conferido.'}</p>
    <Ato fazer={apply} principal disabled={stale||!!plan.missing.length} confirma={`O pacote é guardado em ${plan.destination}, na revisão ${plan.revision}. Os itens ficam inativos até a revisão.`}>Aprovar e registrar versão</Ato></>}
   <div className="conteudo-acoes"><Botao type="button" onClick={async()=>list((await call('history'))?.history||[])}>Histórico de importações</Botao><Botao type="button" onClick={reexport}>Reexportar versão higienizada</Botao></div>
   {history&&(history.length?<ul>{history.map(x=><li key={x.seq}>{dataHora(x.date)} · {x.count} itens <Ato fazer={()=>restore(x)} confirma="A configuração importada volta a ser a desta versão.">{'Restaurar versão '+x.seq}</Ato></li>)}</ul>:<p>Nenhuma importação.</p>)}
   <p role="status">{status}</p></Operacao>
}
