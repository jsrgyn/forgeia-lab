// Configuração efetiva: o valor que vale no lugar aberto, de onde veio e onde mudar. A mesma visão na fábrica, no lugar e no agente.
// Também o setor de origem de cada item e o compartilhamento entre setores.
import React,{useEffect,useState} from 'react'
import {Etiqueta} from './componentes/selo.jsx'
import {Botao,Caixa} from './componentes/base.jsx'
import {chama} from './chamada.js'
import {rotaDe} from './telas.js'
import {local} from './metrics.mjs'
import Elo from './Elo.jsx'
import {Estado} from './Pecas.jsx'
import {avisar,confirmar,Dialog} from './Dialogo.jsx'
import Formulario from './Formulario.jsx'

const AREA='Configuração por escopo'
const MODO={especifico:'Vale o valor do nível mais próximo.',restritivo:'Todos os níveis contam. Aqui só dá para restringir mais.'}
const TELA={Lugar:'Estrutura',Agente:'Pessoas e agentes',Orquestrador:'Pessoas e agentes'}
function useLer(ler,dep){
  const [d,set]=useState(null),[erro,fail]=useState(''),reler=()=>ler().then(r=>{set(r);fail('')}).catch(e=>fail(e.message))
  useEffect(()=>{set(null);reler()},dep)
  return [d,erro,reler]
}
/* niveis: [[tipo, nome do botão]] quando a ficha mostra mais de um nível. */
export default function Configuracao({session,tipo,id='',niveis=[]}){
  const [nivel,escolhe]=useState(tipo),[muda,abre]=useState(''),api=(op,args)=>chama(session,AREA,op,args),onde={tipo:nivel,...(id&&nivel!=='instancia'&&nivel!=='fabrica'?{id}:{})}
  const [d,erro,reler]=useLer(()=>api('ver',onde),[nivel,id,session.project])
  if(!d)return <Estado tipo={erro?'erro':'carregando'} texto={erro}/>
  const opcoes=niveis.filter(([k])=>k!=='instancia'||d.admin),p=d.parametros.find(x=>x.id===muda)
  async function herda(x){if(await confirmar({titulo:`Voltar a herdar ${x.nome.toLowerCase()}?`,texto:'O valor definido aqui sai, e passa a valer o que vem de cima. A mudança fica no histórico.',botao:'Voltar a herdar'})){try{await api('limpar',{...onde,param:x.id,versao:d.versao});avisar('Este nível voltou a herdar.')}catch(e){avisar(e.message)}await reler()}}
  if(p)return <Mudar {...{p}} fechar={()=>abre('')} salvar={v=>api('definir',{...onde,param:p.id,valor:v.valor,fixo:v.fixo,versao:d.versao})} depois={async()=>{abre('');avisar('Configuração salva. Vale na próxima leitura.');await reler()}}/>
  return <section className="configuracao" aria-label="Configuração efetiva"><p className="ajuda">O valor que vale aqui e quem o definiu. A ordem é: {d.cadeia.join(' → ')}.</p>
    {opcoes.length>1&&<div className="acoes" role="group" aria-label="Nível">{opcoes.map(([k,n])=><Botao key={k} type="button" aria-pressed={nivel===k} onClick={()=>escolhe(k)}>{n}</Botao>)}</div>}
    <ul className="ligados parametros">{d.parametros.map(x=><li key={x.id} data-param={x.id}><div><strong>{x.nome}</strong> <span className="valor">{x.texto}</span></div>
      <small>Vem de: {TELA[x.origem_tipo]&&x.origem_id!==id?<Elo para={rotaDe(TELA[x.origem_tipo],x.origem_id)}>{x.origem}</Elo>:x.origem}{x.fonte&&x.fonte!=='Configuração'?' · '+x.fonte:''}{x.quem?' · por '+x.quem:''}{x.fixado?` · Fixado em ${x.fixado.onde} por ${x.fixado.quem}`:''}</small>
      <details><summary>Níveis e uso</summary><p>{MODO[x.modo]}</p>{x.niveis.length?<ol>{x.niveis.map((n,i)=><li key={i}>{n.onde}: {n.texto}{n.fonte!=='Configuração'?' · '+n.fonte:''}{n.fixo?' · fixado':''}{n.ativo?'':' · inativo'}</li>)}</ol>:<p>Nenhum nível definiu. Vale o padrão da plataforma.</p>}<p>{x.usa}</p></details>
      <div className="acoes">{x.muda?<><Botao type="button" aria-label={'Mudar '+x.nome.toLowerCase()} onClick={()=>abre(x.id)}>Mudar</Botao>{x.aqui&&<Botao type="button" aria-label={'Voltar a herdar '+x.nome.toLowerCase()} onClick={()=>herda(x)}>Voltar a herdar</Botao>}</>:<small>{x.motivo}</small>}</div></li>)}</ul></section>
}
function Mudar({p,fechar,salvar,depois}){
  const base=p.aqui?p.aqui.valor:p.tipo==='lista'?p.valor||[]:p.valor??'',tipo={numero:'numero',sim:'sim',lista:'varios'}[p.tipo]
  const campo={nome:'valor',rotulo:p.nome,tipo,ajuda:MODO[p.modo],obrigatorio:!['sim','lista'].includes(p.tipo),...(p.tipo==='numero'?{de:p.de,ate:p.ate,decimal:p.decimal,unidade:p.unidade||undefined}:{}),...(p.opcoes.length||tipo==='varios'||!tipo?{opcoes:p.opcoes,semOpcao:'Nenhuma opção cadastrada ainda.'}:{})}
  return <Formulario titulo={'Mudar '+p.nome.toLowerCase()} fechar={fechar} inicial={{valor:base,fixo:!!p.aqui?.fixo}} depois={depois}
    grupos={[{campos:[campo,{nome:'fixo',rotulo:'Fixar para os níveis abaixo',tipo:'sim',ajuda:'Os níveis abaixo mostram este valor e não podem mudá-lo.'}]}]}
    salvar={v=>salvar({...v,valor:p.tipo==='numero'?Number(String(v.valor).replace(',','.')):v.valor})}/>
}

// O que é do setor e o que ele divide com outros. Só na ficha de setor.
export function Compartilhamento({session,id}){
  const api=(op,args)=>chama(session,AREA,op,args),[d,erro,reler]=useLer(()=>api('setor',{id}),[id]),[janela,abre]=useState('')
  if(!d)return <Estado tipo={erro?'erro':'carregando'} texto={erro}/>
  const feito=async t=>{abre('');avisar(t);await reler()},alvo=typeof janela==='object'?janela:null
  if(janela==='incluir')return <Formulario titulo="Dizer que um item é deste setor" botao="Incluir no setor" fechar={()=>abre('')} inicial={{item:''}} grupos={[{campos:[{nome:'item',rotulo:'Item',obrigatorio:true,opcoes:d.livres,ajuda:'Hoje ele vale para a fábrica inteira. Depois disso, só os agentes deste setor o consultam.'}]}]} salvar={v=>api('origem',{item:v.item,setor:id})} depois={()=>feito('Item incluído no setor.')}/>
  if(janela==='oferecer'||janela==='pedir'){const pede=janela==='pedir';return <Formulario titulo={pede?'Pedir um item de outro setor':'Compartilhar com outro setor'} botao="Pedir compartilhamento" fechar={()=>abre('')} inicial={{item:'',para:pede?id:'',motivo:'',dias:30}}
    grupos={[{campos:[{nome:'item',rotulo:'Item',obrigatorio:true,opcoes:pede?d.pedir:d.oferecer},...(pede?[]:[{nome:'para',rotulo:'Setor que vai usar',obrigatorio:true,opcoes:d.setores,semOpcao:'Não há outro setor ativo.'}]),{nome:'motivo',rotulo:'Motivo',tipo:'longo',linhas:2,obrigatorio:true,min:5,max:300,ajuda:'Quem aprova lê este texto.'},{nome:'dias',rotulo:'Por quantos dias',tipo:'numero',de:1,ate:365,obrigatorio:true}]}]}
    salvar={v=>api('compartilhar',{...v,dias:Number(v.dias)})} depois={r=>feito(`Pedido registrado. Quem decide: ${r.espera}.`)}/>}
  const linha=x=><li key={x.id}><span><strong>{x.nome}</strong> <Etiqueta situacao={x.situacao}>{x.situacao}</Etiqueta></span><small>{x.tipo_nome} · {x.de===id?'para '+x.para_nome:'de '+x.de_nome} · até {local(x.ate)} · pedido por {x.pediu}: {x.motivo}{x.decidiu?' · decidido por '+x.decidiu:''}{x.nota?' · '+x.nota:''}{x.encerrou?' · encerrado por '+x.encerrou:''}{x.situacao==='Aguardando'?' · decide: '+x.espera:''}</small>
    <div className="acoes">{x.decide&&<><Botao type="button" className="principal" onClick={()=>abre({...x,faz:'aprovar'})}>Aprovar compartilhamento</Botao><Botao type="button" onClick={()=>abre({...x,faz:'recusar'})}>Recusar</Botao></>}{x.encerra&&<Botao type="button" onClick={()=>abre({...x,faz:'encerrar'})}>Encerrar compartilhamento</Botao>}</div></li>
  return <><p className="ajuda">O que é de um setor não aparece para agente de outro. Compartilhar tem motivo, prazo e aprovação de quem responde pelo setor de origem.</p>
    {d.pode&&<div className="acoes"><Botao type="button" onClick={()=>abre('oferecer')} disabled={!d.oferecer.length} title={d.oferecer.length?undefined:'Este setor ainda não tem itens próprios'}>Compartilhar com outro setor</Botao>{d.pedir.length>0&&<Botao type="button" onClick={()=>abre('pedir')}>Pedir de outro setor</Botao>}{d.livres.length>0&&<Botao type="button" onClick={()=>abre('incluir')}>Incluir item no setor</Botao>}</div>}
    <h3>Compartilhamentos</h3>{d.partilhas.length?<ul className="ligados">{d.partilhas.map(linha)}</ul>:<p>Nenhum.</p>}
    <h3>Itens deste setor</h3>{d.itens.length?<ul className="ligados">{d.itens.map(x=><li key={x.tipo+x.id}><span>{x.nome}</span><small>{x.tipo_nome}</small>{d.solta&&x.tipo!=='entrega'&&<div className="acoes"><Botao type="button" aria-label={'Soltar '+x.nome} onClick={()=>abre({...x,faz:'soltar'})}>Soltar para a fábrica inteira</Botao></div>}</li>)}</ul>:<p>Nenhum item é só deste setor.</p>}
    {alvo&&alvo.faz!=='soltar'&&<Dialog title={{aprovar:'Aprovar o compartilhamento?',recusar:'Recusar o compartilhamento?',encerrar:'Encerrar o compartilhamento?'}[alvo.faz]} confirm={{aprovar:'Aprovar',recusar:'Recusar pedido',encerrar:'Encerrar'}[alvo.faz]} danger={alvo.faz!=='aprovar'} close={()=>abre('')} run={async v=>{await (alvo.faz==='encerrar'?api('encerrar',{id:alvo.id,nota:v.nota||''}):api('decidir',{id:alvo.id,aprovar:alvo.faz==='aprovar',nota:v.nota||''}));await feito({aprovar:'Compartilhamento em vigor.',recusar:'Pedido recusado.',encerrar:'Compartilhamento encerrado. Já não vale na próxima leitura.'}[alvo.faz])}}>
      <p>{alvo.nome}, de {alvo.de_nome} para {alvo.para_nome}, até {local(alvo.ate)}.</p><div className="campo"><label htmlFor="jan-nota">{alvo.faz==='recusar'?'Por que recusou':'Observação (opcional)'}</label><Caixa id="jan-nota" name="nota" maxLength={300} required={alvo.faz==='recusar'}/></div></Dialog>}
    {alvo?.faz==='soltar'&&<Dialog title={`Soltar ${alvo.nome}?`} confirm="Soltar" danger close={()=>abre('')} run={async()=>{await api('origem',{item:alvo.tipo+':'+alvo.id,setor:''});await feito('O item vale para a fábrica inteira.')}}><p>Todos os agentes da fábrica passam a poder consultá-lo, conforme as ligações de cada um. Os compartilhamentos dele são encerrados.</p></Dialog>}</>
}

// O que um agente alcança agora, lido como ele leria.
export function Visao({session,id}){
  const [d,erro]=useLer(()=>chama(session,AREA,'visao',{id}),[id])
  if(!d)return <Estado tipo={erro?'erro':'carregando'} texto={erro}/>
  const fora=Object.entries(d.fora)
  return <><p className="ajuda">{d.setor?`Este agente é do setor ${d.setor}. Ele alcança o que é do setor, o que é da fábrica inteira e o que foi compartilhado.`:'Este agente não tem setor. Ele alcança só o que é da fábrica inteira.'} Para consultar uma base, ele ainda precisa de uma ligação aprovada.</p>
    {d.itens.length?<ul className="ligados">{d.itens.map(x=><li key={x.tipo+x.id}><span>{x.nome}</span><small>{x.tipo_nome} · {x.de}{x.compartilhado?' · compartilhado':''}</small></li>)}</ul>:<p>Nada por enquanto.</p>}
    <p>{fora.length?'De outros setores, fora do alcance dele: '+fora.map(([k,n])=>`${k.toLowerCase()}: ${n}`).join('; ')+'.':'Não há item de outro setor fora do alcance dele.'}</p></>
}
