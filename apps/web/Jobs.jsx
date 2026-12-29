// Execuções de agentes de uma demanda: pedir, acompanhar e ver o resultado com as fontes usadas.
import React,{useEffect,useState} from 'react'
import {Botao,Caixa} from './componentes/base.jsx'
import {post} from './api.js'
import {Dados,Detalhes,Estado,Valor} from './Pecas.jsx'
import {avisar} from './Dialogo.jsx'
import {zone} from './metrics.mjs'

const CONTROLES={fila:['pausar','cancelar'],executando:['pausar','cancelar'],pausado:['retomar','cancelar'],falhas:['reprocessar','cancelar'],aguardando:['cancelar']}
const NOME={fila:'Na fila',executando:'Em execução',pausado:'Pausado',falhas:'Falhou',aguardando:'Aguardando',concluido:'Concluído','concluído':'Concluído',cancelado:'Cancelado'}
const verbo=x=>x[0].toUpperCase()+x.slice(1)
export default function Jobs({session,item,edit}){
  const [d,set]=useState(null),[busy,wait]=useState(false),[erro,fail]=useState(''),[pressa,muda]=useState(false)
  async function load(action='listar',specialty='',id=0){
    wait(true)
    try{set(await post('jobs/'+session.project,{code:item.code,version:item.version,action,specialty,id,emergency:pressa},session.csrf));fail('');if(action==='rascunho')avisar('Rascunho enviado para revisão das regras da fábrica.')}
    catch(e){fail(e.message)}finally{wait(false)}
  }
  useEffect(()=>{load()},[])
  useEffect(()=>{if(!busy&&d?.jobs.some(j=>['fila','executando'].includes(j.state))){const t=setTimeout(()=>load(),1800);return ()=>clearTimeout(t)}},[d,busy])
  const ops=d?.role==='Operações',autor=d?.role==='Autoria'
  if(!d)return erro?<Estado tipo="erro" texto={erro}><Botao type="button" onClick={()=>load()}>Tentar de novo</Botao></Estado>:<Estado tipo="carregando"/>
  const pede=d.choices.filter(s=>ops||autor||(s==='QA'&&d.role==='QA'))
  return <fieldset className="grupo" disabled={busy}><p>{session.trial?'Agentes simulados':'Agentes'} trabalhando na versão {item.version}. Há 2 vagas comuns e 1 de emergência.</p>
    {erro&&<p role="alert" className="erro">{erro}</p>}{d.blocked.length>0&&<p>Aguarda a publicação de {d.blocked.join(', ')}.</p>}
    {ops&&<div className="campo marcar"><label><Caixa type="checkbox" checked={pressa} onChange={e=>muda(e.target.checked)}/> Usar a vaga de emergência</label></div>}
    <div className="acoes">{pede.map(s=>{const ja=d.jobs.some(j=>j.version===item.version&&j.specialty===s);return <Botao type="button" key={s} disabled={ja} title={ja?'Já há um trabalho deste tipo nesta versão':undefined} onClick={()=>load('solicitar',s)}>Solicitar · {s}</Botao>})}<Botao type="button" onClick={()=>load()}>Atualizar trabalhos</Botao></div>
    {!session.trial&&Object.entries(d.engines||{}).map(([k,e])=><p key={k}>{k} · quem responde: <strong>{e.name}</strong>{e.apt?'.':'. Se você solicitar, o trabalho fica aguardando: '+e.reason}</p>)}
    {!d.jobs.length&&<Estado titulo="Nenhum trabalho ainda" texto="Quando um agente trabalhar nesta demanda, o resultado aparece aqui."/>}
    {d.jobs.map(j=>{
      const pergunta=j.audit.find(a=>a.saida?.pergunta)?.saida.pergunta,s=j.result?.saida,{fontes,agente,metricas,recuperacao,sugestao}=s||{},{proposta_DNA,...resto}=j.entrega||{},atual=j.version===item.version
      return <section key={j.id} className="execucao" aria-label={`Trabalho ${j.id}`}><h3>{j.specialty} · {NOME[j.state]||j.state}</h3><p className="ajuda">Trabalho {j.id} · versão {j.version} · tentativa {j.attempts} de 3{j.emergency?' · emergência':''}{j.lease?' · em uso até '+new Date(j.lease).toLocaleTimeString('pt-BR',{timeZone:zone}):''}</p>
        {pergunta&&<p><strong>O agente pergunta:</strong> {pergunta}</p>}{j.waits&&<p role="status">Aguardando provedor. {j.waits}</p>}
        {j.state==='aguardando'&&!j.waits&&autor&&edit&&<Botao type="button" onClick={edit}>Responder em Regras e salvar nova versão</Botao>}
        {j.result&&<><Dados itens={[['Setor',j.result.setor],agente&&['Agente',agente.nome],['Responde a',j.chefe_nome],['Responsável',j.responsavel_nome],['Tempo',j.result.duracao_ms+' ms']]}/><h3>Resultado</h3><Valor v={resto}/>
          {fontes?.length>0&&<><h3>Fontes usadas</h3><ul className="ligados">{fontes.map((f,i)=><li key={i}><span><strong>{f.titulo||f.fonte.replace(/^md:/,'')} · v{f.versao}</strong>{f.obrigatoria?' · regra obrigatória':''}<br/>{f.trecho}</span></li>)}</ul></>}
          {j.result.incertezas.length>0&&<><h3>O que ficou em dúvida</h3><ul>{j.result.incertezas.map(x=><li key={x}>{x}</li>)}</ul></>}</>}
        {atual&&proposta_DNA&&session.editorial==='autor'&&<Botao type="button" onClick={()=>load('rascunho','',j.id)}>Enviar sugestão de regra para revisão</Botao>}
        {atual&&<div className="acoes">{(j.waits?['retomar','cancelar']:CONTROLES[j.state]||[]).filter(x=>ops||(autor&&x!=='reprocessar')).map(x=><Botao type="button" key={x} onClick={()=>load(x,'',j.id)}>{verbo(x)} trabalho</Botao>)}</div>}
        <details><summary>Regras da fábrica usadas</summary><ul>{Object.entries(j.contexto.documentos).map(([n,x])=><li key={n}>{n} · versão {x.version}</li>)}</ul></details>
        <Detalhes itens={{'Impressão das regras usadas':Object.entries(j.contexto.documentos).map(([n,x])=>`${n} #${x.id} · ${x.hash}`).join('\n'),'Contexto':j.contexto,'Evidências':j.result?.evidencias,'Proposta de regra':proposta_DNA,'Agente como estava':agente,'Medidas':metricas,'Busca nas fontes':recuperacao,'Sugestão de regra':sugestao,'Tentativas':j.audit}}/></section>
    })}</fieldset>
}
