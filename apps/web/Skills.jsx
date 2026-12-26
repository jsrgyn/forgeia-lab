import React,{useState} from 'react'
import {Field,Form} from './campos.jsx'
import {Antes} from './Dependencias.jsx'
import {Ato,Bloco,Colecao,EscolhaDe,Item,Operacao,Resultado} from './Colecao.jsx'
const CAMPOS={name:['Nome'],purpose:['Finalidade','Para que esta habilidade serve.'],instructions:['Instruções','O que o agente deve fazer, passo a passo.'],examples:['Exemplos'],variables:['Variáveis','Separe por vírgula. O sistema troca cada uma pelo valor do trabalho.'],sources:['Fontes'],contracts:['Contratos','O que entra e o que sai.'],tests:['Testes','Como saber se deu certo.'],target:['Destino','Para a organização, o nome da fábrica. Para os outros, o nome do setor, processo ou agente.']}
const EFEITO={activate:['Ativar','Os agentes passam a seguir esta versão.'],disable:['Inativar','Os próximos trabalhos deixam de usar esta habilidade.'],restore:['Restaurar como rascunho','Nasce um rascunho igual a esta versão.'],block:['Bloquear por segurança','Ninguém usa mais esta versão, nem trabalhos em andamento.']}
const POR={Rascunho:['block'],Aprovada:['activate','block'],Ativa:['disable','restore','block'],Inativa:['restore','block'],Bloqueada:[]}
const nome=x=>({id:x.id,name:`${x.name} v${x.version} · ${x.status}`})
export default function Skills({data,send,session}){
 const [r,show]=useState(null)
 const editor=(x={})=><Form send={send} title={x.id?'Salvar edição':'Criar habilidade'} op={x.id?'edit':'draft'} extra={x.id?{id:x.id}:{}}>
  {Object.entries(CAMPOS).map(([name,[label,ajuda]])=><Field key={name} {...{name,label,ajuda}} type={['instructions','examples'].includes(name)?'longo':'text'} value={x[name]||(name==='variables'?'demanda,projeto':'')}/>)}
  <Field name="scope" label="Vale para" options={data.scopes} value={x.scope}/><Field name="tools" label="Ferramenta pedida" optional options={data.tools} value={x.tools}/><EscolhaDe name="dependency" label="Depende da habilidade" de="records" opcao={nome} optional value={x.dependency}/></Form>
 const escopos=data.scopes.slice(1).map(k=><Field key={k} label={k} name={k} optional/>)
 return <section>
  <h2>Habilidades</h2>
  <p>Uma habilidade é uma instrução com nome, versão e teste. Ela orienta o agente, mas não dá acesso a nada: quem executa são as ferramentas. As regras da fábrica sempre vêm primeiro.</p>
  <Operacao titulo="Nova habilidade" op="draft" principal><Antes {...{session}} cadastro="ferramenta" titulo="Criar habilidade">{()=>editor()}</Antes></Operacao>
  <Colecao de="records" nome={['habilidade','habilidades']} ordem="recentes" filtros={{status:'Situação',scope:'Vale para'}} vazio={['Nenhuma habilidade','Crie a primeira para orientar um agente.']}>{x=>{const a=(op,mais={})=>({op,args:{id:x.id},...mais})
   return <Item key={x.id} titulo={`${x.name} · v${x.version}`} selo={x.status} linhas={[`${x.scope} · ${x.target} · escrita por ${x.author}`,x.purpose]} rotulo="Abrir habilidade" acoes={x.status==='Rascunho'&&<Ato {...a('review')} principal confirma="Você confirma que leu as instruções e os testes.">Aprovar</Ato>} detalhe={()=><>
    <p className="quebras">{x.instructions}</p>{x.tests&&<p>Teste: {x.tests}</p>}
    <div className="acoes"><Ato {...a('experiment')} depois={v=>show({id:x.id,titulo:'Como fica na prática',v})}>Experimentar</Ato>{Object.entries(EFEITO).filter(([op])=>POR[x.status]?.includes(op)).map(([op,[t,e]])=><Ato key={op} {...a(op,{confirma:e,perigo:op==='block'})}>{t}</Ato>)}</div>
    {x.status==='Rascunho'&&<Operacao titulo="Editar rascunho" op="edit">{editor(x)}</Operacao>}
    <Operacao titulo="Comparar e verificar conflitos" op="preview"><Form send={send} op="preview" title="Comparar" extra={{id:x.id}} depois={v=>show({id:x.id,titulo:'Comparação',v})}><EscolhaDe name="other" label="Comparar com" de="records" opcao={nome} optional/></Form></Operacao>
    {r?.id===x.id&&<Resultado titulo={r.titulo} r={r.v} fechar={()=>show(null)}/>}</>}/>}}</Colecao>
  <Bloco titulo="Combinar habilidades" sobre={`Quando duas servem para a mesma finalidade, vale a mais específica. Da mais geral para a mais específica: ${data.scopes.join(', ')}.`} aberto={false}>
   <Operacao titulo="Ver a combinação final" op="compose"><Form send={send} op="compose" title="Compor" depois={v=>show({id:'c',titulo:'Combinação final',v})}>{escopos}</Form></Operacao>
   <Operacao titulo="Iniciar um trabalho com versões fixas" op="start"><Form send={send} op="start" title="Fixar versões" depois={v=>show({id:'c',titulo:'Trabalho iniciado',v})}>{escopos}</Form></Operacao>
   {data.pins.length>0&&<><h4>Trabalhos com versões fixas</h4><Colecao de="pins" itens={data.pins.map(id=>({id}))} so nome={['trabalho','trabalhos']}>{x=><Item key={x.id} titulo={'Trabalho '+x.id.slice(0,8)} acoes={<Ato op="resume" args={{id:x.id}} depois={v=>show({id:'c',titulo:'Trabalho retomado',v})}>Retomar</Ato>} tecnico={{Identificador:x.id}}/>}</Colecao></>}
   {r?.id==='c'&&<Resultado titulo={r.titulo} r={r.v} fechar={()=>show(null)}/>}</Bloco>
  <Operacao titulo="Importar de um arquivo" op="import"><Form send={send} op="import" title="Importar declaração" limpa><Field name="json" label="Declaração (JSON)" type="longo" ajuda="Cole o texto exportado de outro ambiente."/></Form></Operacao>
  <Bloco titulo="Exemplos do que é cada coisa" aberto={false}><ul>{Object.entries(data.examples).map(([k,v])=><li key={k}><strong>{k}</strong>: {v}</li>)}</ul></Bloco>
 </section>
}
