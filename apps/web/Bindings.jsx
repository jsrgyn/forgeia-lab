import React,{useEffect,useState} from 'react'
import {quem} from './nomes.js'
import {Field,Form,Marca} from './campos.jsx'
import {Campo,Dados} from './Pecas.jsx'
import {Acoes} from './Acoes.jsx'
import {Ato,Colecao,Consulta,Item,Operacao} from './Colecao.jsx'
const ORIGEM={mode:'Modo',budget:'Limite de texto',strategy:'Estratégia',citations:'Citar fontes',suggest:'Permitir sugestões',deny:'Negar',priority:'Prioridade',condition:'Termo da condição'}
const legivel=v=>v===true?'sim':v===false?'não':String(v??'')
export default function Bindings({data,send,selectedAgent,navigate}){
 const [chosen,set]=useState(selectedAgent||''),[proof,show]=useState()
 useEffect(()=>{if(selectedAgent)set(selectedAgent)},[selectedAgent])
 return <section>
 <h2>Conhecimento e RAG</h2>
 <p>Diz qual conhecimento cada agente recebe ao trabalhar. As regras obrigatórias valem mesmo com a busca desligada. Quem cria um vínculo não pode aprovar o mesmo vínculo.</p>
 <Acoes><button type="button" onClick={()=>navigate('Conhecimento · RAG')}>Abrir bases e coleções</button></Acoes>
 <Campo rotulo="Filtrar agente">{l=><select {...l} value={chosen} onChange={e=>{set(e.target.value);show(null)}}><option value="">Todos</option>{Object.entries(data.agents).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select>}</Campo>
 <Colecao key={chosen} de="bases" chave="alias" nome={['base','bases']} titulo="Bases dos agentes" ordem="recentes" fixos={chosen?{agent:chosen}:{}} vazio={['Sem base visível','Crie uma base em Bases e coleções e volte aqui para ligar ao agente.']}>{s=>{const p=s.effective,f=(op,title)=>({op,title,send,extra:{alias:s.alias}})
 return <Item key={s.alias} titulo={`${data.agents[s.agent]||quem(s.agent)} · ${s.alias} · ${s.collection}`} selo={s.active?'Base ativa':'Base inativa'} linhas={[!s.active?'Base inativa':!p?'Sem vínculo aprovado':p.deny?'Negação superior':p.conflict?'Conflito obrigatório':p.mode+' · '+p.budget+' bytes']}>
  {p&&<Consulta titulo="O que vale agora e de onde veio"><Dados itens={[...Object.entries(p.origins).map(([k,v])=>[ORIGEM[k]||k,legivel(p[k])+' · definido em '+v]),['Fontes fixas',Object.keys(p.mandatory).join(', ')||'nenhuma']]}/></Consulta>}
  {s.bindings.length>0&&<><h5>Vínculos</h5><ul>{s.bindings.map(b=><li key={b.id}>{b.scope} · {b.mode} · {b.author} · {b.deny?'negar':'permitir'} · {b.mandatory.join(', ')||'sem fonte fixa'} {b.revoked?'· revogado':b.approved?<Ato op="revoke" args={{alias:s.alias,id:b.id}} confirma="O agente deixa de receber este conhecimento na próxima tarefa.">Revogar vínculo</Ato>:<Ato op="approve" args={{alias:s.alias,id:b.id}} principal>Aprovar vínculo</Ato>}</li>)}</ul></>}
  <Operacao titulo="Adicionar vínculo" op="bind"><Form {...f('bind','Enviar vínculo para revisão')} prepara={(a,d)=>({target:'',condition:'',...a,agent:s.agent,budget:+a.budget,priority:+a.priority,mandatory:d.getAll('mandatory'),optional:d.getAll('optional'),deny:!!a.deny,suggest:!!a.suggest,citations:!!a.citations})}>
   <Field name="scope" label="Escopo" options={data.scopes} value="Agente"/><Field name="target" label="Qual" optional ajuda="Vazio usa o agente desta base."/><Field name="mode" label="Modo" options={data.modes} value="Automático"/><Field name="condition" label="Só buscar quando houver o termo" optional/>
   <Field name="priority" label="Prioridade" type="number" min="0" max="100" value="10"/><Field name="budget" label="Limite de texto, em bytes" type="number" min="100" max="6000" value="1800" ajuda="Quanto conhecimento cabe em cada tarefa."/><Field name="strategy" label="Como buscar" options={[{id:'Textual',name:'Pelas palavras'},{id:'Vetorial',name:'Pelo significado'},{id:'Híbrida',name:'Pelos dois'}]} value="Híbrida"/>
   <fieldset className="varios"><legend>Fontes da coleção</legend>{s.documents.length?s.documents.map(d=><div key={d} className="marcas"><strong>{d}</strong><label><input type="checkbox" value={d} name="mandatory" aria-label={d+' obrigatória'}/> Sempre entra</label><label><input type="checkbox" value={d} name="optional" aria-label={d+' opcional'}/> Entra se ajudar</label></div>):<p>Esta base ainda não tem fontes.</p>}</fieldset>
   <Marca name="deny" label="Negar acesso"/><Marca name="suggest" label="Permitir sugestões"/><Marca name="citations" label="Citar fontes" value/></Form></Operacao>
  <Operacao titulo="Testar contexto" op="try" sobre="Mostra quantas fontes o agente receberia para esta pergunta."><Form {...f('try','Testar contexto')} depois={v=>show({...v,alias:s.alias})}><Field name="question" label="Pergunta de teste" value="Qual o prazo de revisão das mudas?"/></Form></Operacao>
  {proof?.alias===s.alias&&<p role="status">{[proof.refs.length+' fontes',proof.bytes+' bytes',proof.ms+' ms',...proof.warnings,'impressão digital '+proof.input].join(' · ')}</p>}
  <Consulta titulo={`Propostas de conhecimento (${s.proposals.length})`}><Form {...f('propose','Propor para revisão')}><Field name="kind" label="Tipo" options={data.kinds}/><Field name="title" label="Título"/><Field name="text" label="Proposta" type="longo"/></Form>
   {s.proposals.map(x=><section key={x.id}><h5>{x.kind} · {x.title}</h5><p>{x.text}</p>{x.published?<p>Publicado. Reindexe a base para valer.</p>:<Ato op="publish" args={{alias:s.alias,id:x.id}} confirma="O texto entra na biblioteca. Depois reindexe a base.">Aprovar publicação</Ato>}</section>)}</Consulta></Item>}}</Colecao>
 </section>
}
