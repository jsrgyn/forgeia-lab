import React,{useState} from 'react'
import {Caixa} from './componentes/base.jsx'
import {Field,Form} from './campos.jsx'
import {Dados} from './Pecas.jsx'
import {Ato,Colecao,Item,Operacao,dataHora} from './Colecao.jsx'
const AMOSTRA={code:'D00',state:'Teste',version:1}
export default function Webhooks({data,send}){
 const [fields,choose]=useState(['code'])
 return <section><h2>Webhooks de saída</h2>
 <p>Avisa outro programa quando algo acontece no setor {data.sector}. Neste ambiente os avisos vão para um receptor local, no formato CloudEvents v1.</p>
 <Operacao titulo="Criar assinatura" op="subscribe" principal sobre="Escolha o acontecimento e quais dados podem sair.">
  <Form op="subscribe" send={send} title="Criar assinatura" prepara={f=>{if(!fields.length)throw Error('Marque pelo menos um dado para enviar.');return {action:f.action,priority:f.priority,sector:data.sector,fields,destination:'local:reference'}}}>
   <Field name="action" label="Evento" options={data.events} value={data.events[0]}/>
   <Field name="priority" label="Prioridade" options={[{id:'*',name:'Todas'},'Alta','Média','Baixa']} value="*"/>
   <fieldset className="varios"><legend>Dados enviados</legend><div className="marcas">{Object.entries(data.fields).map(([k,v])=><label key={k}><Caixa type="checkbox" checked={fields.includes(k)} onChange={e=>choose(e.target.checked?[...fields,k]:fields.filter(x=>x!==k))}/> {v}</label>)}</div></fieldset>
   <section><h3>Prévia dos dados</h3><Dados itens={fields.map(k=>[data.fields[k],AMOSTRA[k]])}/></section>
  </Form></Operacao>
 <Colecao de="records" nome={['assinatura','assinaturas']} titulo="Assinaturas ativas" ordem="recentes" fixos={{active:'True'}} vazio={['Nenhuma assinatura','Crie uma para começar a avisar outro programa.']}>{x=>
  <Item key={x.id} titulo={x.action} selo="Ativa" linhas={['Prioridade: '+(x.priority==='*'?'todas':x.priority)]} tecnico={{Assinatura:x.id}} acoes={<>
   <Ato op="test" args={{id:x.id}}>Enfileirar teste</Ato>
   <Ato op="rotate" args={{id:x.id}} confirma="O segredo que assina os avisos muda agora. Quem recebe precisa usar o novo.">Rotacionar segredo</Ato>
   <Ato op="pause" args={{id:x.id}} perigo confirma="Os próximos acontecimentos deixam de ser enviados por esta assinatura.">Encerrar assinatura</Ato></>}/>}</Colecao>
 <Colecao de="jobs" nome={['entrega','entregas']} titulo="Entregas e falhas" ordem="recentes" filtros={{status:'Situação'}} vazio={['Nenhuma entrega','Cada aviso enviado, com o resultado, aparece aqui.']}>{x=>
  <Item key={x.id} titulo={`${x.event.action} · ${x.status}`} selo={x.status} linhas={[`${x.tries} tentativa(s) · resposta ${x.code??'ainda não recebida'}`,x.status!=='Entregue'&&x.due>0&&'Disponível a partir de '+dataHora(x.due)]} tecnico={{Assinatura:x.sub,'Conteúdo enviado':x.event}}
   acoes={x.status!=='Entregue'&&!data.records.some(s=>!s.active&&s.id===x.sub)&&<Ato op={x.status==='Falha'?'retry':'dispatch'} args={{id:x.id}}>{x.status==='Falha'?'Reenfileirar':'Enviar agora'}</Ato>}/>}</Colecao>
 </section>
}
