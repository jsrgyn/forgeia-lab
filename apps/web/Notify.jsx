import React,{useState} from 'react'
import {Selecao} from './componentes/base.jsx'
import {Field,Form,Marca} from './campos.jsx'
import {Campo} from './Pecas.jsx'
import {Ato,Colecao,Item} from './Colecao.jsx'
const CENARIOS={normal:'Tudo funcionando',falha:'Canal com falha',incerto:'Entrega sem confirmação',revogada:'Autorização revogada','modelo ausente':'Modelo de mensagem ausente'}
export default function Notify({data,send}){
 const [scenario,set]=useState('normal'),[event,select]=useState(data.events[0]),pref=data.records.find(x=>x.event===event)||{}
 const escolha=(name,label,options,resto={})=><Field {...{name,label,options}} value={pref[name]||options[0]?.id||options[0]} {...resto}/>
 return <section><h2>Notificações</h2>
 <p>Setor {data.sector}. {data.channels.length>1?'Os canais externos são simulados e não geram cobrança. Fora do portal, o aviso diz só que há uma atualização.':'Os avisos aparecem aqui no portal. Nenhum canal externo está autorizado.'}</p>
 <h3>Minha preferência</h3>
 <Campo rotulo="Evento">{l=><Selecao {...l} value={event} onChange={e=>select(e.target.value)}>{data.events.map(x=><option key={x}>{x}</option>)}</Selecao>}</Campo>
 <Form key={event+data.version} op="save" send={send} title="Salvar preferência" prepara={(f,d)=>({fallback:'',...f,event,...Object.fromEntries(['minutes','start','end','budget'].map(k=>[k,+f[k]])),...Object.fromEntries(['consent','summary','reminder'].map(k=>[k,d.has(k)]))})}>
  {escolha('channel','Canal',data.channels)}
  <Field name="account" label="Conta" value={pref.account||'local'} ajuda="Apelido da conta que recebe o aviso."/>
  <Field name="fallback" label="Canal alternativo" options={data.channels} value={pref.fallback} optional ajuda="Usado quando o canal escolhido falhar."/>
  {escolha('severity','Severidade',['Todas','Alta','Média','Baixa'])}
  {escolha('language','Idioma',[{id:'pt-BR',name:'Português'},{id:'en',name:'Inglês'}])}
  {escolha('zone','Fuso horário',data.zones)}
  <Field name="start" label="Silêncio a partir da hora" type="number" min="0" max="23" value={pref.start??22}/><Field name="end" label="Silêncio até a hora" type="number" min="0" max="23" value={pref.end??7}/>
  <Field name="minutes" label="Intervalo em minutos" type="number" min="1" max="1440" value={pref.minutes??30}/><Field name="budget" label="Limite de tentativas" type="number" min="0" max="100" value={pref.budget??10} ajuda={`Usadas até agora: ${pref.used||0}.`}/>
  <Marca name="consent" value={pref.consent} label="Autorizo os canais selecionados" ajuda="Vale para o canal escolhido e o alternativo. Para cancelar, desmarque e salve."/><Marca name="summary" value={pref.summary} label="Agrupar em resumo"/><Marca name="reminder" value={pref.reminder} label="Lembrar e escalonar aprovações"/>
 </Form>
 <div className="conteudo-acoes">{data.scenarios.length>1&&<Campo rotulo="Situação simulada">{l=><Selecao {...l} value={scenario} onChange={e=>set(e.target.value)}>{data.scenarios.map(x=><option key={x} value={x}>{CENARIOS[x]||x}</option>)}</Selecao>}</Campo>}
 <Ato op="process" args={{scenario}}>Processar fila local</Ato></div>
 <Colecao de="jobs" nome={['aviso','avisos']} titulo="Meus avisos" ordem="recentes" filtros={{state:'Situação',channel:'Canal'}} vazio={['Nenhum aviso','Quando algo do seu interesse acontecer, o aviso aparece aqui.']}>{j=>
  <Item key={j.id} titulo={`${j.code} · ${j.event}`} selo={j.state} linhas={[[j.channel||'Canal pendente',j.reason].filter(Boolean).join(' · '),j.count>1&&`Resumo de ${j.count} avisos`]} acoes={j.state==='Entregue'&&j.channel==='Interna'&&<Ato op="read" args={{id:j.id}}>Confirmar leitura</Ato>}/>}</Colecao>
 </section>
}
