// Lista do padrão: busca, filtros, ordem e página no endereço; a conta é feita no servidor.
import React,{useEffect,useRef,useState} from 'react'
import {Estado} from './Pecas.jsx'
import Elo from './Elo.jsx'
import {useRota,ir,comConsulta,comRegistro} from './rotas.js'

export const TAMANHOS=[10,25,50,100]
const lista=o=>(o||[]).map(x=>typeof x==='string'?{id:x,nome:x}:{id:x.id,nome:x.nome??x.name})
/* nome: [singular, plural]; ler(pedido) → {itens,total,pagina,paginas,de,ate,opcoes}; colunas: [{chave,nome,ordem,mostra(linha)}], a primeira abre o registro.
   filtros: [{chave,nome,tipo:'data',opcoes,todos}]; padrao: valores de filtro e ordem quando o endereço não diz nada. */
export default function Lista({nome,ler,colunas,filtros=[],padrao={},aberto,rota=comRegistro,acoes,vazio,vez=0,busca='Buscar',topo,recebeu,atualiza=0}){
  const {consulta:q}=useRota(),[d,set]=useState(null),[erro,fail]=useState(''),[lendo,wait]=useState(true),turno=useRef(0)
  const [texto,setTexto]=useState(q.busca||''),digitou=useRef(q.busca||''),[mais,abrir]=useState(()=>innerWidth>=900&&!aberto)
  const valor=k=>q[k]??padrao[k]??'',ativos=Object.fromEntries(filtros.map(f=>[f.chave,valor(f.chave)]).filter(([,v])=>v&&v!=='todos'))
  const tamanho=TAMANHOS.includes(+q.por)?+q.por:25,ordem=q.ordem||padrao.ordem||''
  const pedido={pagina:Math.max(1,parseInt(q.pagina)||1),tamanho,busca:(q.busca||'').slice(0,80),filtros:ativos,...(ordem?{ordem}:{})},marca=JSON.stringify(pedido)
  const muda=m=>ir(comConsulta({pagina:'',...m}),{trocar:true})
  async function carrega(){
    const n=++turno.current;wait(true)
    try{const r=await ler(pedido);if(n===turno.current){set(r);fail('');recebeu?.(r)}}catch(e){if(n===turno.current)fail(e.message)}finally{if(n===turno.current)wait(false)}
  }
  useEffect(()=>{carrega()},[marca,vez])
  useEffect(()=>{if(!atualiza)return;const t=setInterval(()=>{if(!document.hidden)carrega()},atualiza);return ()=>clearInterval(t)},[marca,atualiza])
  useEffect(()=>{if(texto===digitou.current)return;const t=setTimeout(()=>{digitou.current=texto;muda({busca:texto.trim()})},300);return ()=>clearTimeout(t)},[texto])
  useEffect(()=>{if((q.busca||'')!==digitou.current.trim()){digitou.current=q.busca||'';setTexto(q.busca||'')}},[q.busca])
  const filtrada=!!pedido.busca||filtros.some(f=>f.chave in q&&q[f.chave]!==(padrao[f.chave]??'')),por=ordem.replace(/^-/,''),desce=ordem.startsWith('-')
  const limpa=()=>{digitou.current='';setTexto('');muda({busca:'',...Object.fromEntries(filtros.map(f=>[f.chave,'']))})}
  return <section className="lista-padrao" aria-label={nome[1]} aria-busy={lendo}>
    <div className="consulta" role="search"><div className="campo procurar"><label htmlFor="lista-busca">{busca}</label><input id="lista-busca" type="search" maxLength={80} value={texto} onChange={e=>setTexto(e.target.value)}/></div>
      {filtros.length>0&&<button type="button" aria-expanded={mais} aria-controls="lista-filtros" onClick={()=>abrir(!mais)}>Filtros{Object.keys(ativos).length?` · ${Object.keys(ativos).length}`:''}</button>}{filtrada&&<button type="button" onClick={limpa}>Limpar</button>}
      {filtros.length>0&&mais&&<div id="lista-filtros" className="filtros-p">{filtros.map(f=><div className="campo" key={f.chave}><label htmlFor={'filtro-'+f.chave}>{f.nome}</label>{f.tipo==='data'?<input id={'filtro-'+f.chave} type="date" value={valor(f.chave)} onChange={e=>muda({[f.chave]:e.target.value})}/>:
        <select id={'filtro-'+f.chave} value={valor(f.chave)||'todos'} onChange={e=>muda({[f.chave]:e.target.value==='todos'&&!padrao[f.chave]?'':e.target.value})}><option value="todos">{f.todos||'Todos'}</option>{lista(f.opcoes||d?.opcoes?.[f.chave]).map(o=><option key={o.id} value={o.id}>{o.nome}</option>)}</select>}</div>)}</div>}</div>
    {topo?.(d)}
    {erro&&<Estado tipo="erro" texto={erro}><button type="button" onClick={carrega}>Tentar de novo</button></Estado>}
    {!d?!erro&&<Estado tipo="carregando"/>:!d.itens.length?!erro&&(filtrada?<Estado titulo="Nada encontrado" texto={`Nenhum registro de ${nome[1]} com esta busca e estes filtros.`}><button type="button" onClick={limpa}>Limpar busca e filtros</button></Estado>:<Estado titulo={vazio?.titulo} texto={vazio?.texto}>{vazio?.acao}</Estado>):<>
      <table className="tabela"><caption>{nome[1]}</caption><thead><tr>{colunas.map(c=><th key={c.chave} scope="col" aria-sort={c.ordem&&por===(c.ordem===true?c.chave:c.ordem)?desce?'descending':'ascending':undefined}>{c.ordem?<button type="button" onClick={()=>{const k=c.ordem===true?c.chave:c.ordem;muda({ordem:por===k&&!desce?'-'+k:k})}}>{c.nome}</button>:c.nome}</th>)}{acoes&&<th scope="col">Ações</th>}</tr></thead>
        <tbody>{d.itens.map(l=><tr key={l.id} data-id={l.id} data-aberto={String(l.id)===String(aberto)||undefined}>{colunas.map((c,i)=>{const v=c.mostra?c.mostra(l):l[c.chave];return i?<td key={c.chave} data-nome={c.nome}>{v===''||v===null||v===undefined?'—':v}</td>:<th key={c.chave} scope="row"><Elo para={rota(l.id)} aria-current={String(l.id)===String(aberto)?'true':undefined}>{l[c.chave]}</Elo>{c.abaixo&&<small>{c.abaixo(l)}</small>}</th>})}
          {acoes&&<td data-nome="Ações" className="celula-acoes">{acoes(l)}</td>}</tr>)}</tbody></table></>}
    {d&&d.total>0&&<nav className="paginas" aria-label={'Páginas de '+nome[1]}><p role="status">{d.de}–{d.ate} de {d.total} {d.total===1?nome[0]:nome[1]}</p>
      <label>Por página<select value={tamanho} onChange={e=>muda({por:e.target.value==='25'?'':e.target.value})}>{TAMANHOS.map(n=><option key={n}>{n}</option>)}</select></label>
      <button type="button" disabled={d.pagina<2} onClick={()=>muda({pagina:d.pagina>2?d.pagina-1:''})}>Anterior</button><span>Página {d.pagina} de {d.paginas}</span><button type="button" disabled={d.pagina>=d.paginas} onClick={()=>muda({pagina:d.pagina+1})}>Próxima</button></nav>}
  </section>
}
// Lista e registro lado a lado em tela larga; em tela estreita, um de cada vez.
export const Quadro=({lista,registro})=><div className="padrao quadro" data-registro={registro?true:undefined}>{lista}{registro}</div>
