import React,{useState} from 'react'
import {Form,Field} from './campos.jsx'
import {Antes} from './Dependencias.jsx'
import {Ato,Colecao,EscolhaDe,Item,Operacao,Resultado} from './Colecao.jsx'
const NEXT={Rascunho:['validate','Validar'],Validado:['review','Revisar'],Revisado:['publish','Publicar']}
const EFEITO={suspend:['Suspender novos usos','Quem já usa continua. Ninguém novo pode usar.'],deprecate:['Depreciar','O item fica marcado como antigo. Prefira a versão nova.'],revoke:['Revogar imediatamente','Quem usa este item perde o acesso agora.'],rotate:['Gerar ou rotacionar referência','A referência anterior deixa de valer.']}
const SOBRE={Ferramentas:'Ferramentas são ações que um agente pode executar.',Integrações:'Integrações ligam a fábrica a outro sistema por uma referência guardada no cofre.',Regras:'Regras decidem quando um valor é aceito.'}
export default function Library({data,send,navigate,session}){
  const abas=Object.keys(data.options),[tab,pick]=useState(abas[0]),[r,show]=useState(null)
  return <section>
    <h2>Biblioteca</h2>
    <p>Cadastre o que os agentes podem usar. Cada item passa por validação, revisão e publicação antes de valer.</p>
    <div className="conteudo-acoes" role="group" aria-label="Tipo de item">{abas.map(t=><button type="button" key={t} aria-pressed={t===tab} onClick={()=>{pick(t);show(null)}}>{t}</button>)}<button type="button" onClick={()=>navigate('Skills')}>Ir para Habilidades</button></div>
    {SOBRE[tab]&&<p>{SOBRE[tab]}</p>}
    <Operacao titulo="Novo item" op="draft" principal><Antes {...{session}} cadastro="ferramenta" titulo="Criar rascunho">{()=><Form key={tab} send={send} op="draft" title="Criar rascunho" extra={{tab}}>
      <Field label="Nome do item" name="name"/><Field label="Adaptador" name="adapter" options={data.options[tab]} ajuda="A peça pronta que executa este item."/>
      {tab==='Regras'&&<><Field label="Comparação" name="comparison" options={['mínimo','máximo','igual']}/><Field label="Prioridade de 0 a 10" name="threshold" type="number" min="0" max="10"/></>}
      <EscolhaDe label="Dependência" name="dependency" optional de="records" filtro={x=>x.status==='Publicado'} opcao={x=>({id:x.id,name:x.name+' v'+x.version})} ajuda="Outro item que precisa estar publicado para este funcionar."/></Form>}</Antes></Operacao>
    <Colecao key={tab} de="records" fixos={{tab}} nome={['item','itens']} ordem="recentes" filtros={{status:'Situação',adapter:'Adaptador'}} vazio={['Nenhum item aqui','Crie o primeiro rascunho.']}>{x=>{const a=(op,extra={})=>({op,args:{id:x.id},depois:v=>show({id:x.id,op,v}),...extra}),passo=NEXT[x.status],efeito=op=><Ato key={op} {...a(op,{confirma:EFEITO[op][1],perigo:op==='revoke'})}>{EFEITO[op][0]}</Ato>
      return <Item key={x.id} titulo={`${x.name} · v${x.version}`} selo={x.status} linhas={[`${x.adapter} · risco ${x.risk} · ${x.permission} · responsável ${x.owner}`,tab==='Regras'&&`Aceita quando a prioridade é ${x.comparison} ${x.threshold}`]} rotulo="Abrir item" acoes={passo&&<Ato {...a(passo[0])} principal>{passo[1]}</Ato>} tecnico={{Impressão:x.digest,Referência:x.ref}} detalhe={()=><>
        <p>Vale para {x.scope} · {x.classification} · {x.limit}</p><p>Recebe {x.input} · entrega {x.output} · exemplo: {x.example}</p>
        {x.status==='Publicado'&&<Form title="Executar" extra={{id:x.id}} op="run" send={send} depois={v=>show({id:x.id,op:'run',v})}><Field label="Entrada" name="value" optional/></Form>}
        <div className="acoes"><Ato {...a('clone')}>Clonar sem segredo</Ato><Ato {...a('preview')}>Ver quem depende</Ato>{x.status==='Publicado'&&['suspend','deprecate'].map(efeito)}{tab==='Integrações'&&['Rascunho','Publicado'].includes(x.status)&&efeito('rotate')}{x.status!=='Revogado'&&efeito('revoke')}</div>
        {r?.id===x.id&&['run','preview'].includes(r.op)&&<Resultado titulo={r.op==='run'?'Resultado da execução':'Quem depende'} r={r.v} fechar={()=>show(null)}/>}</>}/>}}</Colecao>
  </section>
}
