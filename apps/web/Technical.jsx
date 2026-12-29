import React,{useState} from 'react'
import {Selecao} from './componentes/base.jsx'
import {Field,Form} from './campos.jsx'
import {Campo,Tabela} from './Pecas.jsx'
import {Ato,Colecao,Item} from './Colecao.jsx'
const PROVA=[{variables:{tema:'Vendas',limite:'3'},expected:'Resuma Vendas em português, em até 3 frases.'}]
const Texto=({nome,t})=>t?<pre tabIndex={0} aria-label={nome}>{t}</pre>:null
export default function Technical({data,send}){
  const [kind,pick]=useState('HTML5'),[result,show]=useState(),tool=data.tools[kind],n=Object.keys(data.registered||{}).length,todas=Object.keys(data.tools).length
  return <section>
    <h2>Ferramentas técnicas</h2>
    <p>Confere código e comandos em um serviço isolado: sem rede, sem gravar no disco e com limite por pedido. O texto que você cola é tratado como dado, nunca como ordem.</p>
    {!data.enabled&&<p role="status">Indisponível neste ambiente.</p>}
    <Campo rotulo="Ferramenta">{l=><Selecao {...l} name="kind" value={kind} onChange={e=>{pick(e.target.value);show(null)}}>{Object.keys(data.tools).map(k=><option key={k}>{k}</option>)}</Selecao>}</Campo>
    <p>{tool.linter} · risco {tool.risk} · permissão {tool.scope} · custo zero{tool.executes?' · executa no serviço isolado':''}</p>
    <Form key={kind} op="lint" send={send} title="Analisar entrada" prepara={f=>({type:kind,source:f.source,...(kind==='SQL'?{alias:f.alias}:{}),...(kind==='Prompts'?{name:f.name,variables:JSON.parse(f.variables),tests:JSON.parse(f.tests)}:{})})} depois={show}>
      <Field name="source" label="Entrada" type="longo" rows={8} maxLength={tool.limit} value={tool.example}/>
      {kind==='SQL'&&<Field name="alias" label="Banco registrado" ajuda="O nome de uso que está em Bancos de dados."/>}
      {kind==='Prompts'&&<><Field name="name" label="Nome na biblioteca" value="Resumo de projeto" maxLength={40}/><Field name="variables" label="Variáveis" type="longo" value={JSON.stringify(PROVA[0].variables)} ajuda="Formato JSON: nome e valor de cada variável."/><Field name="tests" label="Regressão" type="longo" value={JSON.stringify(PROVA)} ajuda="Formato JSON: variáveis e resposta esperada de cada teste."/></>}
    </Form>
    {result&&<article aria-label="Resultado da análise" className="resultado">
      <h3>{result.ok?'Entrada válida':'Entrada recusada'}</h3><p>{result.linter} · {result.detail}</p>
      {result.findings?.length>0&&<ul aria-label="Apontamentos">{result.findings.map((f,i)=><li key={i}>{f.level} · {f.rule} · linha {f.line} · {f.message}</li>)}</ul>}
      <Texto nome="Texto formatado" t={result.formatted}/>{result.run&&<p>Execução isolada · código {result.run.exit} · {result.run.seconds} s</p>}
      <Texto nome="Saída padrão" t={result.run?.stdout}/><Texto nome="Saída de erro" t={result.run?.stderr}/>
      {result.steps&&<ol aria-label="Passos Git">{result.steps.map((s,i)=><li key={i}>{s.line} · {s.exit}<Texto t={s.stdout}/></li>)}</ol>}
      {result.bare&&<p>Repositório descartável · {result.bare.join(' · ')||'vazio'}</p>}
      {result.host_key&&<p>Servidor descartável {result.host_key} · chaves removidas: {result.ephemeral_removed?'sim':'não'}</p>}
      {result.plan&&<p>Plano · {result.plan.join(' · ')}</p>}
      {result.rows?.length>0&&<Tabela titulo="Linhas" colunas={result.rows[0].map((_,i)=>'Coluna '+(i+1))} linhas={result.rows}/>}
      {result.score!=null&&<p>Regressão · {Math.round(result.score*100)}%{result.version?` · salvo como v${result.version}`:''}</p>}<p>{result.label}</p></article>}
    <h3>Biblioteca de prompts</h3>
    <Colecao de="prompts" nome={['prompt','prompts']} vazio={['Nenhum prompt salvo','Escolha a ferramenta Prompts e analise um texto para salvar.']}>{x=>
      <Item key={x.id} titulo={x.id} selo={x.itens.length+' versão(ões)'} rotulo="Ver versões" detalhe={()=>x.itens.map(v=><p key={v.id}>v{v.version} · {v.actor} · regressão {Math.round(v.score*100)}% · {v.template}</p>)}/>}</Colecao>
    <p>{n} de {todas} ferramentas disponíveis em Personas e kits.</p>{n<todas&&<Ato op="register">Registrar no catálogo de kits</Ato>}
  </section>
}
