import './conteudo.css'
import React,{Suspense,lazy,useEffect,useRef,useState} from 'react'
import {Botao} from './componentes/base.jsx'
import {post} from './api.js'
import {chama} from './chamada.js'
import {ir} from './rotas.js'
import {rotaDe} from './telas.js'
import {carga} from './carga.js'
import {Permission} from './permissao.js'
import {Acoes} from './Acoes.jsx'
import {Historico} from './Ficha.jsx'
import {guardarNomes} from './nomes.js'
import {Tela} from './Colecao.jsx'

// Estes módulos mostram o próprio resultado; o aviso genérico repetiria a informação.
const CALADOS=['Interoperabilidade','Kit Jurídico','Kit de Operações','Kit de Finanças','Kit de Dados','Kit de Vendas','Central de APIs','Central MCP','Gateway de IA','Revisão de texto','Estúdio de imagem','Vídeo local','Áudio local','Documentos locais','Ferramentas técnicas','Kit de Programação','Kit de Design','Kit de Marketing','Kit de Social & Conteúdo']
// Nestas operações nada é cadastrado: o aviso diz que terminou, e a resposta aparece no painel.
const COM_RESULTADO=['preview','run','experiment','compose','start','resume','compare','simulate','reserve','settle','search','contract','review','import','signoff','inject','authorize','purge','bi','ai','validate','migrate','rollback']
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
  const request=(op,args)=>chama(session,area,op,args,data?.version||0)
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
        const quieto=CALADOS.includes(area)
        notify(result.refused?'Recusado: '+result.refused:quieto?'':COM_RESULTADO.includes(op)||data?.view?'Concluído.':'Registro salvo.')
      }
      const fresh=await request('list',data?.view||op==='list'?shown.current:{})
      if(alive.current){guardarNomes(fresh.nomes);setData(fresh)}
      return result
    }catch(e){if(alive.current)fail(e.message)}
    finally{if(alive.current)wait(false)}
  }
  useEffect(()=>{alive.current=true;send();return ()=>{alive.current=false}},[])
  const Panel=paineis[area]
  const refresh=<Botao type="button" disabled={busy} onClick={()=>send()}>Atualizar módulo</Botao>
  return <div className="conteudo modulo" data-modulo={area} data-pronto={!busy&&!!(data||error)}>
    {embutido?refresh:<Acoes>{refresh}</Acoes>}
    <p role="status">{busy?'Carregando…':message}</p>{error&&<p role="alert">{error}</p>}
    <fieldset disabled={busy}>
    {data?.unavailable&&<section><h2>{area}</h2><p role="status">Indisponível neste ambiente. {data.unavailable.reason}</p><p><strong>O que falta:</strong> {data.unavailable.needs}</p></section>}
    {data&&!data.unavailable&&<Permission.Provider value={data.permissao}>{data.permissao&&!data.permissao.gravar&&<p>Seu perfil só consulta este módulo.</p>}
      <Tela.Provider value={{data,send,ask,session,area,registro,contexto:data.view?shown.current:undefined}}><Suspense fallback={<p>Carregando…</p>}><Panel trial={session.trial} selectedAgent={registro} navigate={(next,id)=>ir(rotaDe(next,id))} data={data} send={send} ask={ask} session={session}/></Suspense></Tela.Provider>
      <Mudancas key={data.version} ler={p=>request('historico',p)}/></Permission.Provider>}
    </fieldset></div>
}
// O histórico do módulo só é lido quando a pessoa abre.
function Mudancas({ler}){
  const [on,abre]=useState(false)
  return <details onToggle={e=>abre(e.currentTarget.open)}><summary>Histórico do módulo</summary>{on&&<Historico ler={ler}/>}</details>
}
