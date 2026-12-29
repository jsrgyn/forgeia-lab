// Monitor de agentes: o que cada um faz agora, o que fez, com que resultado e onde falhou. Só consulta: as ações abrem na tela de origem.
import './monitor.css'
import {Etiqueta} from './componentes/selo.jsx'
import React,{useEffect,useRef,useState} from 'react'
import {Botao,Caixa,Selecao} from './componentes/base.jsx'
import {post} from './api.js'
import {useRota,ir,comConsulta,comRegistro} from './rotas.js'
import {rotaDe} from './telas.js'
import {local,duration} from './metrics.mjs'
import {Campo,Dados,Estado} from './Pecas.jsx'
import {avisar} from './Dialogo.jsx'
import Lista,{Quadro} from './Lista.jsx'
import Ficha,{useRegistro} from './Ficha.jsx'
import Elo from './Elo.jsx'

const ha=t=>'há '+duration(Math.max(0,Date.now()-Date.parse(t)))
const parte=v=>v.toLocaleString('pt-BR',{style:'percent',maximumFractionDigits:1})
export const medida=(v,tipo)=>v===null||v===undefined?'Sem dado':tipo==='duracao'?duration(v*1000):tipo==='parte'?parte(v):typeof v==='number'?v.toLocaleString('pt-BR'):v
const casos=n=>`${n.toLocaleString('pt-BR')} ${n===1?'caso':'casos'}`
export const Sinal=({s})=><span className="fase-agente" data-fase={s}>{s}</span>

export default function Monitor({session,registro}){
  const chama=(op,args={})=>post('monitor/'+session.project,{op,...args},session.csrf),[limites,abre]=useState(null)
  const filtros=[{chave:'periodo',nome:'Período',todos:'Últimos 7 dias',opcoes:[{id:'1',nome:'Últimas 24 horas'},{id:'30',nome:'Últimos 30 dias'},{id:'90',nome:'Últimos 90 dias'}]},{chave:'situacao',nome:'Situação',todos:'Todas'},{chave:'setor',nome:'Setor'},{chave:'responsavel',nome:'Responsável'},{chave:'alerta',nome:'Alerta',todos:'Com e sem alerta'}]
  const lista=<Lista nome={['agente','agentes']} busca="Buscar por nome, código, função ou setor" ler={p=>chama('lista',p)} aberto={registro} atualiza={15000} padrao={{ordem:'nome'}} filtros={filtros}
    colunas={[{chave:'nome',nome:'Agente',ordem:true,abaixo:x=>[x.funcao,x.setor_nome].filter(Boolean).join(' · ')},{chave:'situacao',nome:'Situação',ordem:true,mostra:x=><><Sinal s={x.situacao}/>{x.alertas>0&&<span className="alerta">{x.alerta}</span>}</>},{chave:'desde',nome:'Atividade em curso',ordem:true,mostra:x=>x.atividade&&<>{x.atividade}<small>{x.fase} · {ha(x.desde)}{x.abertas>1&&` · mais ${x.abertas-1} em aberto`}</small></>},
      {chave:'concluidas',nome:'Concluídas',ordem:true,mostra:x=>medida(x.concluidas)},{chave:'falhas',nome:'Falhas',ordem:true,mostra:x=>x.falhas===null?'Sem dado':<>{x.falhas}<small>em {x.tentativas} {x.tentativas===1?'tentativa':'tentativas'}</small></>},{chave:'qualidade',nome:'Aprovadas na primeira entrega',ordem:true,mostra:x=>x.qualidade===null?'Sem dado':<>{x.pequena?'Amostra pequena':parte(x.qualidade)}<small>{casos(x.decididas)}</small></>},{chave:'alertas',nome:'Alertas',ordem:true,mostra:x=>x.alertas||'Nenhum'}]}
    vazio={{titulo:'Nenhum agente no seu alcance',texto:'Aparecem aqui os agentes dos setores e fábricas que você acompanha.'}}/>
  return <div className="padrao">{!registro&&!limites&&<div className="acoes"><Botao type="button" onClick={()=>chama('limites').then(abre).catch(e=>avisar(e.message))}>Ver os limites dos alertas</Botao></div>}
    {limites&&!registro&&<section className="execucao" aria-label="Limites dos alertas"><h3>Limites dos alertas</h3><Dados itens={limites.itens.map(x=>[x.nome,x.valor])}/><div className="acoes">{limites.ajusta&&<Elo para={rotaDe('Pessoas e agentes')+'?limites=sim'} className="botao">Mudar no cadastro de agentes</Elo>}<Botao type="button" onClick={()=>abre(null)}>Fechar</Botao></div></section>}
    <Quadro lista={lista} registro={registro?<Registro key={registro} {...{chama}} id={registro}/>:null}/></div>
}

function Registro({chama,id}){
  const {consulta:q}=useRota(),periodo=['1','7','30','90'].includes(q.periodo)?q.periodo:'7',r=useRegistro(id=>chama('ver',{id,periodo}),id),d=r.dado,antes=useRef(periodo)
  useEffect(()=>{if(antes.current!==periodo){antes.current=periodo;r.reler().catch(()=>{})}},[periodo])
  useEffect(()=>{const t=setInterval(()=>document.hidden||r.reler().catch(()=>{}),15000);return ()=>clearInterval(t)},[id,periodo])
  const passo=a=>ir(comConsulta({ver:'passos',atividade:a})),p={chama,id,periodo,passo}
  const abas=d?{resumo:{nome:'Resumo',mostra:()=><Resumo {...{d,passo}}/>},atividades:{nome:'Atividades',mostra:()=><Atividades key={periodo} {...p}/>},passos:{nome:'Passo a passo',mostra:()=><Passos key={q.atividade} {...p} atividade={q.atividade}/>},erros:{nome:'Erros e repetições',mostra:()=><Erros key={periodo} {...p}/>},
    qualidade:{nome:'Qualidade',mostra:()=><Qualidade key={periodo} {...p}/>},comparar:{nome:'Comparar',mostra:()=><Comparar key={periodo} {...p} d={d}/>},registros:{nome:'Registros técnicos',mostra:()=><Registros key={periodo} {...p} d={d}/>}}:{}
  return <Ficha {...r} titulo={d?.nome||'Agente'} resumo={d&&[d.funcao,d.setor&&'setor '+d.setor,'cadastro versão '+d.versao].filter(Boolean).join(' · ')} situacao={d?.situacao} abas={abas} acoes={d?[{nome:'Abrir o cadastro',fazer:()=>ir(rotaDe('Pessoas e agentes',id))}]:[]}>
    {d&&<div className="agora">{d.fato?<p role="status"><strong>{d.fato}</strong> · {ha(d.desde)}{d.comecou&&` · nesta tentativa ${ha(d.comecou)}`}</p>:<p role="status">Sem trabalho em aberto agora.</p>}
      <Campo rotulo="Período">{l=><Selecao {...l} value={periodo} onChange={e=>ir(comConsulta({periodo:e.target.value==='7'?'':e.target.value}),{trocar:true})}>{d.periodos.map(x=><option key={x.id} value={x.id}>{x.nome}</option>)}</Selecao>}</Campo></div>}</Ficha>
}
function Alerta({a,passo}){return <section className="alerta-agente" aria-label={a.titulo}><h4>{a.titulo}</h4><p>{a.regra}</p><ul>{a.fatos.map((f,i)=><li key={i}>{f}</li>)}</ul><p>Limite configurado: {a.limite}. Último fato em {local(a.quando)}.</p>{a.atividade&&<Botao type="button" onClick={()=>passo(a.atividade)}>Ver passo a passo</Botao>}</section>}
function Numeros({itens,amostra}){
  return <dl className="numeros">{itens.map(n=><div key={n.chave}><dt>{n.rotulo}</dt><dd><strong>{medida(n.valor,n.tipo)}</strong>{n.amostra>0&&<span>{casos(n.amostra)}{n.pequena&&' · amostra pequena'}</span>}<small>{n.formula}{n.nota&&' '+n.nota}</small></dd></div>)}</dl>
}
function Resumo({d,passo}){
  return <>{d.alertas.length>0&&<><h3>O que merece atenção</h3>{d.alertas.map((a,i)=><Alerta key={i} {...{a,passo}}/>)}</>}
    <h3>Com o agente agora{d.total_abertas?` · ${d.total_abertas}`:''}</h3>{d.abertas.length?<ul className="ligados">{d.abertas.map(x=><li key={x.id}><strong>{x.demanda||x.tipo}{x.titulo&&' · '+x.titulo}</strong><span><Sinal s={x.fase}/> · {ha(x.desde)}{x.tentativa>1&&` · tentativa ${x.tentativa}`}</span><Botao type="button" onClick={()=>passo(x.id)}>Ver passo a passo</Botao></li>)}</ul>:<p>Nada em aberto.</p>}{d.total_abertas>d.abertas.length&&<p>As {d.abertas.length} mais recentes aparecem aqui.</p>}
    <h3>Números do período</h3><p className="ajuda">De {local(d.de)} a {local(d.ate)}. Menos de {d.amostra} casos é amostra pequena: não serve para concluir. “Sem dado” não é zero. Os fatos ficam consultáveis por {d.retencao} dias.</p><Numeros itens={d.numeros}/>
    <h3>O que você pode fazer</h3><ul className="ligados">{d.acoes.map(a=><li key={a.id}><strong>{a.nome}</strong><span>{a.efeito}</span>{a.pode?<Elo para={rotaDe('Pessoas e agentes',d.id)}>Abrir no cadastro</Elo>:<span>{a.motivo||'Não vale para a situação do cadastro.'}</span>}</li>)}</ul><Dados itens={[['Responsável',d.responsavel],['Chefe',d.chefe],['Situação do cadastro',d.cadastro],['Código',d.codigo]]}/></>
}
// Lê de novo quando o pedido muda. A última resposta é a que vale.
function useLeitura(ler,marca){
  const [d,set]=useState(null),[erro,fail]=useState(''),vez=useRef(0)
  useEffect(()=>{const n=++vez.current;fail('');ler().then(r=>n===vez.current&&set(r)).catch(e=>n===vez.current&&fail(e.message));return ()=>{vez.current++}},[marca])
  return [d,erro,set]
}
const Falta=({erro})=>erro?<Estado tipo="erro" texto={erro}/>:<Estado tipo="carregando"/>
function Vira({d,vai,nome}){return d.paginas>1?<nav className="paginas" aria-label={nome}><Botao type="button" disabled={d.pagina<2} onClick={()=>vai(d.pagina-1)}>Anterior</Botao><span>Página {d.pagina} de {d.paginas}</span><Botao type="button" disabled={d.pagina>=d.paginas} onClick={()=>vai(d.pagina+1)}>Próxima</Botao></nav>:null}
function Atividades({chama,id,periodo,passo}){
  const [p,muda]=useState({pagina:1,resultado:''}),[d,erro]=useLeitura(()=>chama('atividades',{id,periodo,pagina:p.pagina,filtros:p.resultado?{resultado:p.resultado}:{}}),JSON.stringify(p))
  if(!d)return <Falta erro={erro}/>
  return <><Campo rotulo="Resultado">{l=><Selecao {...l} value={p.resultado} onChange={e=>muda({pagina:1,resultado:e.target.value})}><option value="">Todos</option>{d.opcoes.resultado.map(o=><option key={o.id} value={o.id}>{o.nome}</option>)}</Selecao>}</Campo>{erro&&<Estado tipo="erro" texto={erro}/>}
    <p role="status">{d.total} {d.total===1?'atividade':'atividades'} no período.</p>{d.itens.length>0&&<ul className="ligados soltos">{d.itens.map(x=><li key={x.id}><strong>{x.demanda||x.tipo}{x.titulo&&' · '+x.titulo}</strong><Etiqueta>{x.situacao}</Etiqueta>
      <span>{x.tipo} · {x.duracao===null?'sem entrega':'entregue em '+duration(x.duracao*1000)} · {x.tentativas} {x.tentativas===1?'tentativa':'tentativas'}{x.falhas>0&&` · ${x.falhas} com falha`} · cadastro versão {x.versao||1} · {local(x.ultima)}</span>
      <span>{x.decisao?`${x.decisao}${x.quem?' por '+x.quem:''}${x.devolucoes>1?`, ${x.devolucoes} devoluções`:''}.`:'Sem decisão de uma pessoa.'} {x.arquivos>0&&`${x.arquivos} ${x.arquivos===1?'arquivo':'arquivos'}.`}</span>
      <div className="acoes"><Botao type="button" onClick={()=>passo(x.id)}>Ver passo a passo<span className="so-leitor"> de {x.demanda||x.tipo}</span></Botao><Elo para={rotaDe('Minha fila',x.id)}>Ver entrada e resultado<span className="so-leitor"> de {x.demanda||x.tipo}</span></Elo></div></li>)}</ul>}<Vira d={d} vai={pagina=>muda({...p,pagina})} nome="Páginas de atividades"/></>
}
function Fato({x}){return <li data-nivel={x.nivel}><strong>{x.texto||x.fato}</strong><small>{local(x.quando)}{x.tentativa&&` · tentativa ${x.tentativa}`}{x.ms!=null&&` · ${duration(x.ms)}`}{x.nivel!=='Informação'&&` · ${x.nivel}`}</small><span>{x.fase&&<Sinal s={x.fase}/>}{(x.de||x.para)&&` ${x.de?'De '+x.de:''}${x.para?(x.de?' para ':'Para ')+x.para:''}`}</span></li>}
function Passos({chama,id,periodo,passo,atividade}){
  const [o]=useLeitura(()=>chama('atividades',{id,periodo,tamanho:50}),id+periodo),qual=atividade||o?.itens[0]?.id||'',[d,erro]=useLeitura(()=>qual?chama('passos',{id,atividade:qual}):Promise.resolve(null),qual)
  if(!o)return <Falta/>;if(!qual)return <p>Nenhuma atividade no período. Escolha um período maior.</p>
  const fora=!o.itens.some(x=>x.id===qual)
  return <><Campo rotulo="Atividade">{l=><Selecao {...l} value={qual} onChange={e=>passo(e.target.value)}>{fora&&<option value={qual}>{d?.demanda||d?.tipo||'Atividade escolhida'}</option>}{o.itens.map(x=><option key={x.id} value={x.id}>{`${x.demanda||x.tipo} · ${x.situacao} · ${local(x.ultima)}`}</option>)}</Selecao>}</Campo>
    {!d?<Falta erro={erro}/>:<><p>{d.tipo}{d.titulo&&` · ${d.titulo}`}. Aparecem ações e fatos registrados, não o raciocínio do modelo.</p><ol className="historico passos">{d.passos.map(x=><Fato key={x.n} x={x}/>)}</ol>{d.cortada&&<p>Só os primeiros 500 passos aparecem.</p>}
      {d.arquivos.length>0&&<><h3>Arquivos</h3><ul className="ligados">{d.arquivos.map(f=><li key={f.id}><Elo para={rotaDe('Arquivos',f.id)}>{f.nome}</Elo></li>)}</ul></>}{d.abrir&&<p><Elo para={rotaDe('Minha fila',d.abrir)}>Abrir a atividade, com entrada e resultado</Elo></p>}</>}</>
}
function Erros({chama,id,periodo,passo}){
  const [pagina,vai]=useState(1),[d,erro]=useLeitura(()=>chama('erros',{id,periodo,pagina}),pagina);if(!d)return <Falta erro={erro}/>
  return <><h3>Repetições</h3>{d.lacos.length?d.lacos.map((a,i)=><Alerta key={i} {...{a,passo}}/>):<p>Nenhuma repetição fora do limite.</p>}<details><summary>Quando um alerta de repetição aparece</summary><ul>{d.regras.map(x=><li key={x}>{x}</li>)}</ul></details>
    <h3>Erros · {d.total}</h3>{d.itens.length?<ul className="ligados soltos">{d.itens.map(x=><li key={x.n} data-nivel={x.nivel}><strong>{x.demanda||'Tarefa'}{x.tentativa&&` · tentativa ${x.tentativa}`}</strong><span>{local(x.quando)}</span><span><b>Causa provável:</b> {x.causa}</span><span><b>Registro:</b> {x.texto}</span><span><b>O que foi feito:</b> {x.depois}</span><div className="acoes"><Botao type="button" onClick={()=>passo(x.atividade)}>Ver passo a passo</Botao></div></li>)}</ul>:<p>Nenhum erro no período.</p>}<Vira {...{d,vai}} nome="Páginas de erros"/></>
}
function Qualidade({chama,id,periodo}){
  const [d,erro]=useLeitura(()=>chama('qualidade',{id,periodo}),periodo);if(!d)return <Falta erro={erro}/>
  return <><h3>Por versão do cadastro</h3><p className="ajuda">Aprovadas na primeira entrega: aceitas sem nenhuma devolução, divididas pelas que uma pessoa decidiu. Menos de {d.amostra} casos é amostra pequena.</p>{d.versoes.length?<div className="cabe"><table className="tabela"><caption>Resultado por versão do cadastro</caption><thead><tr>{['Versão','Entregas','Tentativas com falha','Aprovadas na primeira entrega','Desde'].map(t=><th key={t} scope="col">{t}</th>)}</tr></thead><tbody>{d.versoes.map(v=><tr key={v.versao}><th scope="row">Versão {v.versao}{v.atual&&' · atual'}</th><td data-nome="Entregas">{v.concluidas}</td><td data-nome="Tentativas com falha">{v.falhas} de {v.tentativas}</td><td data-nome="Aprovadas na primeira entrega">{medida(v.primeira,'parte')}<small>{casos(v.decididas)}{v.pequena&&' · amostra pequena'}</small></td><td data-nome="Desde">{local(v.desde)}</td></tr>)}</tbody></table></div>:<p>Sem dado no período.</p>}
    <h3>Motivos de devolução</h3>{d.devolucoes.length?<ul className="ligados soltos">{d.devolucoes.map(x=><li key={x.n}><strong>{x.demanda||'Tarefa'} · {x.fato}{x.de&&' por '+x.de}</strong><span>{local(x.quando)}</span><span>{x.motivo||'O motivo está na atividade de origem.'}</span><Elo para={rotaDe('Minha fila',x.atividade)}>Abrir a atividade</Elo></li>)}</ul>:<p>Nenhuma devolução no período.</p>}
    <h3>Avaliações</h3>{d.avaliacoes.length?<ul className="ligados">{d.avaliacoes.map((x,i)=><li key={i}><strong>{x.titulo}</strong><span>nota {x.nota} · {local(x.quando)}</span></li>)}</ul>:<p>Nenhuma avaliação no período.</p>}</>
}
function Comparar({chama,id,periodo,d}){
  const [com,escolhe]=useState(''),[r,erro]=useLeitura(()=>com?chama('comparar',{id,com,periodo}):Promise.resolve(null),com),v=d.versoes,pares=v.flatMap((a,i)=>v.slice(i+1).map(b=>[b,a])).slice(0,30)
  if(!d.colegas.length&&!pares.length)return <p>Não há outro agente com a mesma função nem outra versão deste cadastro para comparar.</p>
  return <><Campo rotulo="Comparar com" ajuda="Um agente da mesma função ou duas versões deste cadastro.">{l=><Selecao {...l} value={com} onChange={e=>escolhe(e.target.value)}><option value="">Escolha</option>{d.colegas.length>0&&<optgroup label="Agentes da mesma função">{d.colegas.map(c=><option key={c.id} value={c.id}>{c.nome}</option>)}</optgroup>}{pares.length>0&&<optgroup label="Versões deste agente">{pares.map(([a,b])=><option key={a+':'+b} value={`versao:${a}:${b}`}>Versão {a} e versão {b}</option>)}</optgroup>}</Selecao>}</Campo>
    {com&&(!r?<Falta erro={erro}/>:<>{r.pequena&&<p className="aviso-volta" role="note">Amostra pequena: menos de {r.amostra} entregas decididas em um dos lados. A diferença não prova que um é melhor.</p>}<p>{r.periodo}. As duas colunas usam as mesmas contas.</p>
      <div className="cabe"><table className="tabela comparacao"><caption>Comparação</caption><thead><tr><th scope="col">Número</th>{r.lados.map((x,i)=><th key={i} scope="col">{x.nome}</th>)}</tr></thead><tbody>{r.lados[0].numeros.map((n,i)=><tr key={n.chave}><th scope="row">{n.rotulo}<small>{n.formula}</small></th>{r.lados.map((x,k)=>{const y=x.numeros[i];return <td key={k} data-nome={x.nome}>{medida(y.valor,y.tipo)}{y.amostra>0&&<small>{casos(y.amostra)}{y.pequena&&' · amostra pequena'}</small>}</td>})}</tr>)}</tbody></table></div></>)}</>
}
function Registros({chama,id,periodo,d}){
  const [f,muda]=useState({nivel:'',execucao:'',texto:''}),[x,set]=useState(null),[erro,fail]=useState(''),[indo,espera]=useState(false),vez=useRef(0),cheios=Object.fromEntries(Object.entries(f).filter(([,v])=>v.trim())),marca=JSON.stringify(cheios)
  const le=async antes=>{const n=++vez.current;try{const r=await chama('registros',{id,periodo,...cheios,...(antes?{antes}:{})});if(n===vez.current){set(y=>({...r,itens:antes?[...y.itens,...r.itens]:r.itens}));fail('')}}catch(e){if(n===vez.current)fail(e.message)}}
  useEffect(()=>{const t=setTimeout(()=>le(),x?300:0);return ()=>clearTimeout(t)},[marca])
  const baixa=async()=>{espera(true);try{const r=await chama('exportar',{id,periodo,...cheios}),u=URL.createObjectURL(new Blob([r.conteudo],{type:'text/csv;charset=utf-8'})),a=document.createElement('a');a.href=u;a.download=r.nome;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),1000);avisar(`${r.linhas} registros exportados.${r.cortada?' Só os mais novos couberam: use um filtro.':''} A exportação ficou registrada.`)}catch(e){avisar(e.message)}finally{espera(false)}}
  const campo=(k,rotulo,ajuda)=><Campo rotulo={rotulo} ajuda={ajuda}>{l=><Caixa {...l} type="search" maxLength={k==='texto'?80:60} value={f[k]} onChange={e=>muda({...f,[k]:e.target.value})}/>}</Campo>
  return <><div className="consulta" role="search"><Campo rotulo="Nível">{l=><Selecao {...l} value={f.nivel} onChange={e=>muda({...f,nivel:e.target.value})}><option value="">Todos</option>{['Informação','Aviso','Erro'].map(n=><option key={n}>{n}</option>)}</Selecao>}</Campo>{campo('execucao','Demanda ou execução')}{campo('texto','Texto')}</div>
    <div className="acoes"><Botao type="button" disabled={!d.exporta||indo} onClick={baixa}>Exportar CSV</Botao></div><p className="ajuda">{d.exporta?'Sai o que o filtro mostra, até 5.000 linhas. Fica registrado quem exportou.':'Exportar exige a permissão Exportar.'} Senhas, chaves e e-mails são trocados por [oculto] antes de gravar.</p>
    {erro&&<Estado tipo="erro" texto={erro}/>}{!x?!erro&&<Estado tipo="carregando"/>:x.itens.length?<><ol className="historico passos">{x.itens.map(y=><li key={y.n} data-nivel={y.nivel}><strong>{y.texto||y.fato}</strong><small>nº {y.n} · {local(y.quando)} · {y.nivel} · {y.fato}{y.demanda&&` · ${y.demanda}`}{y.execucao&&` · execução ${y.execucao}`}{y.tentativa&&` · tentativa ${y.tentativa}`}</small></li>)}</ol>{x.proximo&&<Botao type="button" onClick={()=>le(x.proximo)}>Mostrar mais antigos</Botao>}</>:<p>Nenhum registro com este filtro.</p>}</>
}
