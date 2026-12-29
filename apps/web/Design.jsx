import React,{useState} from 'react'
import {Botao} from './componentes/base.jsx'
import {Field,Form,Marca,Marcas} from './campos.jsx'
import {Dados} from './Pecas.jsx'
import {Ato,Colecao,Consulta,Item,Operacao,Resultado} from './Colecao.jsx'
const base64=async f=>btoa(Array.from(new Uint8Array(await f.arrayBuffer()),x=>String.fromCharCode(x)).join(''))
const ESTADOS=['principal','vazio','erro']
function Preview({d}){
 const [state,pick]=useState('principal'),t=k=>d.tokens[k]?.value,screen=d.screens.find(s=>s.state===state),svg=Object.values(d.assets).map(v=>v.at(-1)).find(a=>a.kind==='svg')
 return <figure aria-label="Protótipo local">
  <div role="tablist">{d.screens.map(s=><button type="button" key={s.state} role="tab" aria-selected={s.state===state} onClick={()=>pick(s.state)}>{s.state}</button>)}</div>
  <div style={{background:t('color.background'),color:t('color.text'),padding:16}}>
   <h4 style={{color:'inherit'}}>{screen.title}</h4>
   {state==='principal'&&svg&&<img alt={svg.alt} src={'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg.content)}/>}
   {screen.message&&<p role={state==='erro'?'alert':'status'} style={{color:t('color.text'),fontWeight:600}}>{screen.message}</p>}
   <Botao type="button" style={{minHeight:t('size.target'),outlineColor:t('color.focus')}}>Ação principal</Botao></div>
  <figcaption>Protótipo local · versão {d.version} · sem publicação externa</figcaption></figure>
}
function Etapas({d,data,send}){
 const p={send,extra:{id:d.id}}
 return <Operacao titulo="Editar etapas" sobre="Siga a ordem: jornada, telas, cores e imagens, tamanhos, protótipo e revisão.">
  <Form {...p} op="journey" title="Salvar jornada" prepara={f=>({steps:f.steps.split('\n').map(x=>x.trim()).filter(Boolean)})}><Field name="steps" label="Jornada, um passo por linha" type="longo" value={d.journey.join('\n')}/></Form>
  <Form {...p} op="wireframe" title="Salvar wireframe" prepara={f=>({...Object.fromEntries(Object.keys(f).map(k=>[k,undefined])),screens:ESTADOS.map(s=>({state:s,title:f['t_'+s],message:f['m_'+s]||''}))})}>
   {ESTADOS.map(s=>{const x=d.screens?.find(k=>k.state===s);return <fieldset key={s}><legend>Estado {s}</legend><Field name={'t_'+s} label={'Título '+s} value={x?.title}/><Field name={'m_'+s} label={'Mensagem '+s} optional={s==='principal'} value={x?.message}/></fieldset>})}</Form>
  <Form {...p} op="tokens" title="Importar tokens" prepara={async(f,x)=>({file:undefined,tokens:JSON.parse(await x.get('file').text())})}><Field name="file" label="Tokens de design (JSON W3C)" type="file" accept=".json,application/json" ajuda="Cores e medidas exportadas da ferramenta de design."/></Form>
  <Form {...p} op="asset" title="Importar ativo" prepara={async(f,x)=>{const a=x.get('file');return {...f,file:undefined,alt:f.alt||'',name:a.name.toLowerCase(),data:await base64(a)}}}><Field name="file" label="Ativo SVG ou PNG" type="file" accept=".svg,.png"/><Field name="adapter" label="Ferramenta de origem" options={Object.keys(data.adapters)} value={Object.keys(data.adapters)[0]}/><Field name="origin" label="Origem ou link"/><Field name="license" label="Licença" options={data.licenses} value={data.licenses[0]}/><Field name="alt" label="Texto alternativo" optional ajuda="Descreve a imagem para quem não a vê."/></Form>
  <Form {...p} op="responsive" title="Salvar especificação" prepara={(f,x)=>({bp:undefined,layout:f.layout,breakpoints:x.getAll('bp').map(Number)})}><Marcas name="bp" label="Larguras previstas" options={data.breakpoints.map(b=>({id:String(b),name:b+' px'}))} value={(d.responsive.breakpoints||[]).map(String)}/><Field name="layout" label="Especificação responsiva" value={d.responsive.layout} ajuda="Como a tela se ajusta. Por exemplo: coluna única até 768 px."/></Form>
  <div className="conteudo-acoes"><Ato op="prototype" args={{id:d.id}}>Gerar protótipo local</Ato><Ato op="review" args={{id:d.id}}>Executar revisão automática</Ato></div></Operacao>
}
export default function Design({data,send}){
 const [contract,show]=useState(null)
 return <section><h2>Design e UX</h2>
  <p>Leva uma ideia até o desenho aprovado e pronto para programar. Nada é publicado fora daqui. Seu perfil: {data.role}.</p>
  {data.role==='Autoria'&&<Operacao titulo="Novo briefing" op="create" principal><Form op="create" send={send} title="Criar briefing" limpa prepara={f=>({demand:'',...f})}>
   <Field name="title" label="Título"/><Field name="goal" label="Objetivo"/><Field name="audience" label="Público"/><Field name="constraints" label="Restrições"/><Field name="demand" label="Demanda" optional placeholder="D01"/></Form></Operacao>}
  <Colecao de="records" nome={['design','designs']} titulo="Designs" ordem="recentes" filtros={{stage:'Etapa',author:'Autoria'}} vazio={['Nenhum design registrado','A Autoria começa com um briefing.']}>{d=>{const id=d.id,p={send,extra:{id}}
   return <Item key={id} titulo={`${d.briefing.title} · ${d.stage} · v${d.version}`} selo={d.stage} linhas={[`Autoria ${d.author}${d.demand?' · demanda '+d.demand:''} · ${d.briefing.goal}`,d.approval&&`Aprovado por ${d.approval.actor} na versão ${d.approval.version}`,d.handoff&&`Entrega recebida por ${d.handoff.receiver} · pacote ${d.handoff.hash.slice(0,12)} · ${d.handoff.package.publication}`]}
     acoes={data.role==='Engenharia'&&d.approval&&!d.handoff&&<Ato op="deliver" args={{id}} principal>Receber entrega para desenvolvimento</Ato>}>
    <ol className="trilha-etapas" aria-label="Fluxo">{data.stages.map(s=><li key={s} aria-current={s===d.stage?'step':undefined}>{s}</li>)}</ol>
    {Object.entries(d.assets).map(([n,v])=>{const a=v.at(-1);return <p key={n}>Ativo {n} · versão {v.length} · {a.adapter} · {a.license}{a.removed?` · ${a.removed} itens removidos na sanitização`:''}</p>})}
    {d.prototype&&<Preview d={d}/>}
    {d.review&&<section aria-label="Revisão automática"><h4>{d.review.kind} · {d.review.passed?'aprovada':'reprovada'} · contraste {d.review.ratio}:1</h4>
     <ul>{Object.entries(d.review.checks).map(([k,v])=><li key={k}>WCAG {k} {v.name} · {v.ok?'atende':'não atende'}</li>)}</ul><p>A conferência olha a especificação. Não substitui teste com pessoas.</p></section>}
    <p>Teste com pessoas · {d.usability?`${d.usability.participants} participantes, registrado por ${d.usability.actor}`:'não realizado'}</p>
    {d.author===data.self&&data.role==='Autoria'&&<Etapas {...{d,data,send}}/>}
    {data.role==='QA'&&d.review?.passed&&!d.usability&&<Operacao titulo="Registrar teste com pessoas" op="usability"><Form {...p} op="usability" title="Registrar teste com pessoas" prepara={v=>({...v,participants:+v.participants,consent:v.consent==='on'})}>
     <Field name="participants" label="Participantes" type="number" min="1" max="20"/><Field name="tasks" label="Tarefas"/><Field name="findings" label="Achados"/><Marca name="consent" label="Consentimento registrado" obrigatorio/></Form></Operacao>}
    {data.role==='Produto'&&d.stage==='Aprovação'&&!d.approval&&<Operacao titulo="Aprovar design" op="approve"><Form {...p} op="approve" title="Aprovar design"><Field name="reason" label="Motivo da aprovação"/></Form></Operacao>}</Item>}}</Colecao>
  <Consulta titulo="Perfis da equipe de design"><Dados itens={Object.entries(data.profiles).map(([k,v])=>[k,v.stages.join(', ')+' · '+v.limits])}/><p>Agentes cadastrados: {data.team.map(x=>x.name+' ('+x.function+')').join(', ')||'nenhum'}</p></Consulta>
  <Consulta titulo="Ferramentas e limites">{Object.entries(data.adapters).map(([k,v])=><section key={k}><h4>{k} · {v.level}</h4><p>{v.limit} Integração externa não verificada. Fonte: {v.source}</p>{v.requests.length>0&&<Ato op="contract" args={{adapter:k}} depois={r=>show(r.projection)}>{'Validar contrato '+k}</Ato>}</section>)}
   <Resultado titulo="Contrato conferido" r={contract} fechar={()=>show(null)}/></Consulta>
 </section>
}
