import './legado.css'
import React,{Suspense,lazy,useEffect,useRef,useState} from 'react'
import {post} from './api.js'
import {ir} from './rotas.js'
import {rotaDe} from './telas.js'
import {carga,EVO} from './carga.js'
import {Permission} from './permissao.js'
import {Acoes} from './Acoes.jsx'
import {local} from './metrics.mjs'

const PROPRIAS={'Conhecimento · RAG':'rag/','Documentos locais':'documents/','Biblioteca editorial':'editor/','Runtimes e formatos':'runtimes/'}
const LARGAS=['Biblioteca SQL','Personalidades e especializações','Biblioteca de arquivos',...EVO]
// Estes módulos mostram o próprio resultado; o aviso genérico repetiria a informação.
const CALADOS=['Interoperabilidade','Kit Jurídico','Kit de Operações','Kit de Finanças','Kit de Dados','Kit de Vendas','Central de APIs','Central MCP','Gateway de IA','Revisão de texto','Estúdio de imagem','Vídeo local','Áudio local','Documentos locais','Ferramentas técnicas','Kit de Programação','Kit de Design','Kit de Marketing','Kit de Social & Conteúdo']
const COM_RESULTADO=['preview','run','experiment','compose','start','resume','compare','simulate','reserve','settle','search','contract','review','import','signoff','inject','authorize','purge','export','bi','ai','validate','migrate','rollback']
const paineis=Object.fromEntries(Object.entries(carga).map(([k,f])=>[k,lazy(f)]))

// Carrega um módulo da API, mostra o painel dele e grava com a versão que a pessoa viu.
export default function Modulo({area,session,registro='',embutido=false}){
  const [data,setData]=useState()
  const [error,fail]=useState('')
  const [message,notify]=useState('')
  const [busy,wait]=useState(false)
  const alive=useRef(true)
  // Filtros da vista (ex.: plano aberto) sobrevivem às gravações.
  const shown=useRef({})
  // Áreas com arquivos ou textos longos têm rota e limite próprios; as demais seguem limitadas a 8 KB.
  const route=PROPRIAS[area]||(LARGAS.includes(area)?'evo/':'admin/')
  const request=(op,args)=>post(route+session.project,{area,op,args,expected:data?.version||0},session.csrf)
  // Consulta sem recarregar o módulo (prévia, resultado de execução).
  async function ask(op,args={}){
    fail('')
    try{return await request(op,args)}catch(e){fail(e.message)}
  }
  async function send(op='list',args={}){
    wait(true);fail('');notify('')
    if(op==='list'&&Object.keys(args).length)shown.current=args
    try{
      let result
      if(area==='Portabilidade'&&op==='promote')return await post('promotion/'+session.project,args,session.csrf)
      if(area==='Portabilidade'&&op!=='list')return await request(op,args)
      if(op!=='list'){
        result=await request(op,args)
        notify(data?.view?'Concluído.':CALADOS.includes(area)?'':result.refused?'Recusado: '+result.refused:COM_RESULTADO.includes(op)?JSON.stringify(result):'Registro salvo.')
      }
      const fresh=await request('list',data?.view||op==='list'?shown.current:{})
      if(alive.current)setData(fresh)
      return result
    }catch(e){if(alive.current)fail(e.message)}
    finally{if(alive.current)wait(false)}
  }
  useEffect(()=>{alive.current=true;send();return ()=>{alive.current=false}},[])
  const Panel=paineis[area]
  const refresh=<button type="button" disabled={busy} onClick={()=>send()}>Atualizar módulo</button>
  return <div className="legado modulo" data-modulo={area} data-pronto={!busy&&!!(data||error)}>
    {embutido?refresh:<Acoes>{refresh}</Acoes>}
    <p role="status">{busy?'Carregando…':message}</p>{error&&<p role="alert">{error}</p>}
    <fieldset disabled={busy}>
    {data?.unavailable&&<section><h2>{area}</h2><p role="status">Indisponível neste ambiente. {data.unavailable.reason}</p><p><strong>O que falta:</strong> {data.unavailable.needs}</p></section>}
    {data&&!data.unavailable&&<Permission.Provider value={data.permissao}>{data.permissao&&!data.permissao.gravar&&<p>Seu perfil só consulta este módulo.</p>}
      <Suspense fallback={<p>Carregando…</p>}><Panel trial={session.trial} selectedAgent={registro} navigate={(next,id)=>ir(rotaDe(next,id))} data={data} send={send} ask={ask} session={session}/></Suspense>
      <details><summary>Auditoria</summary>
      {data.audit?.length?data.audit.map(x=><p key={x.seq}>{local(x.created)} · {x.actor} · {x.action}</p>):'Sem alterações.'}</details></Permission.Provider>}
    </fieldset></div>
}
