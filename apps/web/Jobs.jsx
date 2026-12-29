// Execuções de agentes de uma demanda: pedir, acompanhar e ver o resultado com as fontes usadas.
import React,{useEffect,useState} from 'react'
import {Botao,Caixa} from './componentes/base.jsx'
import {post} from './api.js'
import {Dados,Detalhes,Estado,Valor} from './Pecas.jsx'
import {avisar} from './Dialogo.jsx'
import {ir} from './rotas.js'
import {rotaDe} from './telas.js'
import {zone,local} from './metrics.mjs'

const CONTROLES={fila:['pausar','cancelar'],executando:['pausar','cancelar'],pausado:['retomar','cancelar'],falhas:['reprocessar','cancelar'],aguardando:['cancelar']}
const NOME={fila:'Na fila',executando:'Em execução',pausado:'Pausado',falhas:'Falhou',aguardando:'Aguardando',concluido:'Concluído','concluído':'Concluído',cancelado:'Cancelado'}
const verbo=x=>x[0].toUpperCase()+x.slice(1)
export default function Jobs({session,item,edit}){
  const [d,set]=useState(null),[busy,wait]=useState(false),[erro,fail]=useState(''),[pressa,muda]=useState(false),[ver,mostra]=useState(null)
  async function load(action='listar',specialty='',id=0,reason=''){
    wait(true)
    try{set(await post('jobs/'+session.project,{code:item.code,version:item.version,action,specialty,id,reason,emergency:pressa},session.csrf));fail('');if(action==='rascunho')avisar('Rascunho enviado para revisão das regras da fábrica.')}
    catch(e){fail(e.message)}finally{wait(false)}
  }
  const abre=id=>post('jobs/'+session.project,{code:item.code,version:item.version,action:'conteudo',id},session.csrf).then(r=>mostra({id,lista:r.conteudo})).catch(e=>fail(e.message))
  const conectar=!session.trial&&<Botao type="button" onClick={()=>ir(rotaDe('IA · Conexões'))}>Conectar um modelo</Botao>
  useEffect(()=>{load()},[])
  useEffect(()=>{if(!busy&&d?.jobs.some(j=>['fila','executando'].includes(j.state))){const t=setTimeout(()=>load(),1800);return ()=>clearTimeout(t)}},[d,busy])
  const ops=d?.role==='Operações',autor=d?.role==='Autoria'
  if(!d)return erro?<Estado tipo="erro" texto={erro}><Botao type="button" onClick={()=>load()}>Tentar de novo</Botao></Estado>:<Estado tipo="carregando"/>
  const pede=d.choices.filter(s=>ops||autor||(s==='QA'&&d.role==='QA'))
  return <fieldset className="grupo" disabled={busy}><p>{session.trial?'Agentes simulados':'Agentes'} trabalhando na versão {item.version}. {d.vagas.comuns===1?'Há 1 vaga comum':`Há ${d.vagas.comuns} vagas comuns`} e 1 de emergência.</p>
    {d.equipe.length>0&&<><h3>Quem trabalhou nesta versão</h3><ul className="ligados">{d.equipe.map(x=><li key={x.trabalho}><span><strong>{x.especialidade}{x.agente?' · '+x.agente:''}</strong><br/>{x.modelo} · {x.conexao} · {x.tokens} tokens · {x.custo}{x.troca?' · usou o modelo reserva':''}</span></li>)}</ul></>}
    {erro&&<p role="alert" className="erro">{erro}</p>}{d.blocked.length>0&&<p>Aguarda a publicação de {d.blocked.join(', ')}.</p>}
    {ops&&<div className="campo marcar"><label><Caixa type="checkbox" checked={pressa} onChange={e=>muda(e.target.checked)}/> Usar a vaga de emergência</label></div>}
    <div className="acoes">{pede.map(s=>{const ja=d.jobs.some(j=>j.version===item.version&&j.specialty===s);return <Botao type="button" key={s} disabled={ja} title={ja?'Já há um trabalho deste tipo nesta versão':undefined} onClick={()=>load('solicitar',s)}>Solicitar · {s}</Botao>})}<Botao type="button" onClick={()=>load()}>Atualizar trabalhos</Botao></div>
    {!session.trial&&Object.entries(d.engines||{}).map(([k,e])=><p key={k}>{k} · quem responde: <strong>{e.name}</strong>{e.apt?'.':<>. Se você solicitar, o trabalho fica aguardando: {e.reason} {conectar}</>}</p>)}
    {!d.jobs.length&&<Estado titulo="Nenhum trabalho ainda" texto="Quando um agente trabalhar nesta demanda, o resultado aparece aqui."/>}
    {d.jobs.map(j=>{
      const pergunta=j.audit.find(a=>a.saida?.pergunta)?.saida.pergunta,s=j.result?.saida,{fontes,agente,metricas,recuperacao,sugestao}=s||{},{proposta_DNA,...resto}=j.entrega||{},atual=j.version===item.version
      return <section key={j.id} className="execucao" aria-label={`Trabalho ${j.id}`}><h3>{j.specialty} · {NOME[j.state]||j.state}</h3><p className="ajuda">Trabalho {j.id} · versão {j.version} · tentativa {j.attempts} de 3{j.emergency?' · emergência':''}{j.lease?' · em uso até '+new Date(j.lease).toLocaleTimeString('pt-BR',{timeZone:zone}):''}</p>
        {pergunta&&<p><strong>O agente pergunta:</strong> {pergunta}</p>}{j.conferir&&<><p role="status"><strong>Esta entrega espera conferência.</strong> Leia, confira o que está abaixo e libere ou cancele.</p><ul>{j.conferir.motivos.map(x=><li key={x}>{x}</li>)}</ul><h3>Entrega segurada</h3><Valor v={j.conferir.entrega}/>
          {atual&&<form className="formulario" onSubmit={e=>{e.preventDefault();load('liberar','',j.id,new FormData(e.currentTarget).get('motivo'))}}><div className="campo"><label htmlFor={'conferi'+j.id}>O que você conferiu</label><Caixa id={'conferi'+j.id} name="motivo" maxLength={350} required/><small>Quem pediu o trabalho não libera a entrega.</small></div><Botao className="principal">Liberar entrega</Botao></form>}</>}{j.waits&&<p role="status">Aguardando provedor. {j.waits} {conectar}</p>}
        {j.erro&&!session.trial&&<p role="status"><strong>Motivo:</strong> {j.erro}</p>}
        {j.parcial&&<><h3>O que já foi produzido</h3><p className="ajuda">Não é uma entrega. O trabalho parou antes de terminar.</p>{j.parcial.texto&&<Valor v={j.parcial.texto}/>}<Dados itens={[['Voltas',j.parcial.voltas],j.parcial.ferramentas.length>0&&['Ferramentas',j.parcial.ferramentas.join('; ')],['Custo até aqui',j.parcial.custo]]}/></>}
        {j.state==='aguardando'&&!j.waits&&!j.conferir&&autor&&edit&&<Botao type="button" onClick={edit}>Responder em Regras e salvar nova versão</Botao>}
        {j.result&&<><Dados itens={[['Setor',j.result.setor],agente&&['Agente',agente.nome],['Responde a',j.chefe_nome],['Responsável',j.responsavel_nome],['Tempo',j.result.duracao_ms+' ms'],metricas?.conexao&&['Modelo',`${metricas.modelo} · ${metricas.conexao}`],metricas?.conexao&&['Custo',metricas.custo]]}/>{metricas?.cache&&<p role="status">{metricas.cache.replace(/(\d{4}-\d\d-\d\dT\S+)/,x=>local(x))}.</p>}{metricas?.troca?.map((t,i)=><p role="status" key={i}>Modelo trocado: de {t.de} para {t.para}. {t.motivo}</p>)}{metricas?.nao_coube?.length>0&&<p>Ficou fora do pedido: {metricas.nao_coube.join('; ')}.</p>}{metricas?.origens?.length>0&&<p>O agente leu conteúdo externo: {metricas.origens.join(', ')}. Ele não pode agir para fora sem a aprovação de uma pessoa.</p>}{metricas?.protecao?.length>0&&<><h3>Proteções que agiram</h3><ul>{metricas.protecao.map(x=><li key={x}>{x}</li>)}</ul></>}{metricas?.conselhos?.length>0&&<><h3>Parecer do agente conferente</h3><ul>{metricas.conselhos.map(x=><li key={x}>{x}</li>)}</ul></>}{j.pessoal&&<p className="ajuda">{j.pessoal}</p>}<h3>Resultado</h3><Valor v={resto}/>
          {fontes?.length>0&&<><h3>Fontes usadas</h3><ul className="ligados">{fontes.map((f,i)=><li key={i}><span><strong>{f.titulo||f.fonte.replace(/^md:/,'')} · v{f.versao}</strong>{f.obrigatoria?' · regra obrigatória':''}<br/>{f.trecho}</span></li>)}</ul></>}
          {j.result.incertezas.length>0&&<><h3>O que ficou em dúvida</h3><ul>{j.result.incertezas.map(x=><li key={x}>{x}</li>)}</ul></>}</>}
        {atual&&proposta_DNA&&session.editorial==='autor'&&<Botao type="button" onClick={()=>load('rascunho','',j.id)}>Enviar sugestão de regra para revisão</Botao>}
        {atual&&<div className="acoes">{(j.waits?['retomar','cancelar']:CONTROLES[j.state]||[]).filter(x=>ops||(autor&&x!=='reprocessar')).map(x=><Botao type="button" key={x} onClick={()=>load(x,'',j.id)}>{verbo(x)} trabalho</Botao>)}</div>}
        {j.passos?.length>0&&<details><summary>Passos do agente ({j.passos.length})</summary><ol>{j.passos.map(p=><li key={p.n}>{p.texto}</li>)}</ol>{d.verboso&&j.passos.some(p=>p.conteudo)&&<Botao type="button" onClick={()=>abre(j.id)}>Ver o que foi enviado e recebido</Botao>}
          {ver?.id===j.id&&ver.lista.map(p=><section key={p.n}><h4>{p.n+1}. {p.titulo}</h4>{Object.entries(p.partes).map(([k,v])=><div key={k}><strong>{k}</strong>{typeof v==='string'?<pre tabIndex={0}>{v}</pre>:<Valor v={v}/>}</div>)}</section>)}</details>}
        <details><summary>Regras da fábrica usadas</summary><ul>{Object.entries(j.contexto.documentos).map(([n,x])=><li key={n}>{n} · versão {x.version}</li>)}</ul></details>
        <Detalhes itens={{'Impressão das regras usadas':Object.entries(j.contexto.documentos).map(([n,x])=>`${n} #${x.id} · ${x.hash}`).join('\n'),'Contexto':j.contexto,'Evidências':j.result?.evidencias,'Proposta de regra':proposta_DNA,'Agente como estava':agente,'Medidas':metricas,'Busca nas fontes':recuperacao,'Sugestão de regra':sugestao,'Tentativas':j.audit}}/></section>
    })}</fieldset>
}
