import './conteudo.css'
import React,{useEffect,useRef,useState} from 'react'
import {post} from './api.js'
import {ir} from './rotas.js'
import {rotaDe} from './telas.js'
import {Acoes} from './Acoes.jsx'
import {Campo,Estado} from './Pecas.jsx'
import {Paginas} from './Colecao.jsx'
import {duration} from './metrics.mjs'
const CORTES={'Na minha fila':'na-minha-fila','Bloqueadas':'bloqueadas','Com alertas':'com-alertas','Criação até publicação':'publicadas','Concluídas por semana':'publicadas','Espera por aprovação':'com-decisao','Retrabalho de QA':'devolvidas','Avaliadas por QA':'avaliadas','Defeitos pós-versão':'com-defeito'}
const maisSeis=d=>{const x=new Date(d+'T00:00Z');x.setUTCDate(x.getUTCDate()+6);return x.toISOString().slice(0,10)}
const valor=c=>c.valor===null?'Sem dados':c.tipo==='duracao'?duration(c.valor*1000):c.tipo==='parte'?c.valor.toLocaleString('pt-BR',{style:'percent',maximumFractionDigits:1}):c.valor.toLocaleString('pt-BR')
// Números da fábrica e execuções dos agentes. Só consulta: o registro e as ações abrem em Demandas.
export default function Painel({session,rights,page}){
  const [n,again]=useState(0),[lendo,wait]=useState(false),filas=(op,a={})=>post('filas/'+session.project,{op,...a},session.csrf),P=page==='Agentes'?Execucoes:Numeros
  // Mudou o perfil ou o alcance: o que estava na tela some antes da nova leitura.
  return <div className="conteudo"><Acoes><button type="button" disabled={lendo} onClick={()=>again(x=>x+1)}>Atualizar</button></Acoes>
    {rights.limitado?.length>0&&<p>Você vê só o que está no seu alcance em {rights.limitado.join(', ')}.</p>}<P key={JSON.stringify([rights.paginas,rights.limitado])} {...{filas,n,wait}}/></div>
}
// Lê agora, quando o pedido muda e de tempos em tempos. Só a resposta do último pedido vale.
function useLeitura(ler,pedido,n,wait,cada){
  const [data,set]=useState(null),[erro,fail]=useState(''),vez=useRef(0)
  useEffect(()=>{let t;const v=++vez.current,le=async()=>{wait(true);try{const r=await ler();if(v===vez.current){set(r);fail('')}}catch(e){if(v===vez.current)fail(e.message)}finally{if(v===vez.current){wait(false);t=setTimeout(le,cada)}}},espera=setTimeout(le,data?250:0);return ()=>{vez.current++;clearTimeout(t);clearTimeout(espera)}},[pedido,n])
  return [data,erro,set,fail]
}
function Numeros({filas,n,wait}){
  const [f,muda]=useState({}),cheios=Object.fromEntries(Object.entries(f).filter(([,v])=>v)),[data,erro,set,fail]=useLeitura(()=>filas('painel',cheios),JSON.stringify(cheios),n,wait,30000)
  const campo=(k,rotulo,tipo,opcoes)=><Campo rotulo={rotulo}>{l=>opcoes?<select {...l} value={f[k]||''} onChange={e=>muda({...f,[k]:e.target.value})}><option value="">Todos</option>{opcoes.map(v=><option key={v.id||v} value={v.id||v}>{v.nome||v}</option>)}</select>:<input {...l} type={tipo} maxLength={80} value={f[k]||''} onChange={e=>muda({...f,[k]:e.target.value})}/>}</Campo>
  function abrir(rotulo){
    const s=rotulo.match(/^Semana de (\d+)\/(\d+)\/(\d+)$/),de=s&&[s[3],s[2],s[1]].join('-')
    ir(rotaDe('Demandas')+'?'+new URLSearchParams(Object.entries({corte:s?'publicadas':CORTES[rotulo]||'',busca:f.busca,prioridade:f.prioridade,responsavel:f.responsavel,de:de||f.de,ate:de?maisSeis(de):f.ate}).filter(([,v])=>v)))
  }
  const mais=(setor,pagina)=>filas('painel',{...cheios,setor,pagina}).then(r=>set(d=>({...d,setores:d.setores.map(s=>s.nome===setor?r.setores[0]:s)}))).catch(e=>fail(e.message))
  return <><div className="consulta" role="search">{campo('busca','Buscar','search')}{campo('de','De','date')}{campo('ate','Até','date')}{campo('prioridade','Prioridade',null,['Alta','Média','Baixa'])}{campo('responsavel','Responsável',null,data?.responsaveis||[])}<button type="button" onClick={()=>muda({})}>Limpar filtros</button></div>
    {erro&&<Estado tipo="erro" texto={erro}/>}{!data?!erro&&<Estado tipo="carregando"/>:<>
    <p>{data.total} demanda(s) com atividade no período. Horário de Brasília.</p>
    <div className="cards">{data.cartoes.map(c=><button type="button" key={c.rotulo} onClick={()=>abrir(c.rotulo)}>{c.rotulo}<strong>{valor(c)}</strong><span>{c.n} {c.nota}</span></button>)}</div>
    <p>Escolha um número para ver as demandas dele. As médias só contam o que terminou no período. A semana começa na segunda.</p>
    <h3>Demandas por setor</h3>
    <div className="board">{data.setores.map(s=><section key={s.nome} aria-label={s.nome}><h4>{s.nome} · {s.total}</h4>{s.itens.length?s.itens.map(x=><button type="button" key={x.id} data-code={x.id} className="ticket" onClick={()=>ir(rotaDe('Demandas',x.id))}><span><strong>{x.id}</strong> · v{x.versao} · {x.prioridade}</span><span>{x.problema}</span><b>{x.estado}</b><span>{x.responsavel} · {duration(Math.max(0,Date.now()-Date.parse(x.desde)))} na etapa</span>{x.avisos.map((m,i)=><span className="notice" key={i}>Atenção: {m}</span>)}</button>):<p>Sem demandas.</p>}
      {s.paginas>1&&<nav className="acoes" aria-label={'Páginas de '+s.nome}><button type="button" disabled={s.pagina<2} onClick={()=>mais(s.nome,s.pagina-1)}>Anterior</button><span>{s.pagina} de {s.paginas}</span><button type="button" disabled={s.pagina>=s.paginas} onClick={()=>mais(s.nome,s.pagina+1)}>Próxima</button></nav>}</section>)}</div></>}</>
}
function Execucoes({filas,n,wait}){
  const [p,set]=useState({pagina:1,tamanho:10,busca:'',filtros:{}}),muda=m=>set(x=>({...x,pagina:1,...m})),[data,erro]=useLeitura(()=>filas('execucoes',{...p,filtros:Object.fromEntries(Object.entries(p.filtros).filter(([,v])=>v))}),JSON.stringify(p),n,wait,3500)
  const filtro=(k,rotulo)=><Campo rotulo={rotulo}>{l=><select {...l} value={p.filtros[k]||''} onChange={e=>muda({filtros:{...p.filtros,[k]:e.target.value}})}><option value="">Todos</option>{(data?.opcoes[k]||[]).map(v=><option key={v}>{v}</option>)}</select>}</Campo>
  return <><p>O que cada agente fez nas demandas, do mais novo ao mais antigo. O tamanho da resposta é medido. A conta de tokens é uma estimativa, de 4 letras por token.</p>
    <div className="consulta" role="search"><Campo rotulo="Buscar execuções">{l=><input {...l} type="search" maxLength={80} value={p.busca} onChange={e=>muda({busca:e.target.value})}/>}</Campo>{filtro('state','Situação')}{filtro('specialty','Especialidade')}</div>
    {erro&&<Estado tipo="erro" texto={erro}/>}{!data?!erro&&<Estado tipo="carregando"/>:!data.total?<Estado titulo="Nenhuma execução" texto="Quando um agente trabalhar em uma demanda, aparece aqui."/>:<div className="fichas">{data.itens.map(j=><article className="item" key={j.id}><header><h4><button type="button" className="link" onClick={()=>ir(rotaDe('Demandas',j.code))}>{j.code} v{j.version} · {j.specialty}</button></h4><span className="selo">{j.state}</span></header>
      <p>Trabalho {j.id} · {j.attempts} tentativa(s) · {j.erros.length} falha(s){j.emergency?' · fila de emergência':''} · tempo {j.duracao==null?'não medido':duration(j.duracao)}</p>{j.bytes!=null&&<p>Resposta com {j.bytes} bytes, perto de {Math.ceil(j.bytes/4)} tokens</p>}{j.erros.map((e,i)=><p key={i}>{e}</p>)}</article>)}</div>}
    {data&&<Paginas p={p} muda={muda} total={data.total} pagina={data.pagina} paginas={data.paginas} nome={['execução','execuções']}/>}</>
}
