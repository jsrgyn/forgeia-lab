// Roteiro de implantação, prontidão da fábrica e modelos prontos. Tudo é calculado dos registros; nada aqui se marca à mão.
import React,{useEffect,useState} from 'react'
import {Progresso} from './componentes/progresso.jsx'
import {Etiqueta} from './componentes/selo.jsx'
import {Botao} from './componentes/base.jsx'
import {rotaDe} from './telas.js'
import {ir} from './rotas.js'
import {Acoes} from './Acoes.jsx'
import {Estado} from './Pecas.jsx'
import {avisar,Dialog} from './Dialogo.jsx'
import Elo from './Elo.jsx'
import {partir,roteiro} from './Dependencias.jsx'

const NOME={feito:'Feito',pendente:'Pendente',aguarda:'Falta algo antes'}
function useGuia(session,op,args){
  const [d,set]=useState(null),[erro,fail]=useState(''),ler=()=>roteiro(session,op,args).then(r=>{set(r);fail('');return r}).catch(e=>fail(e.message))
  useEffect(()=>{ler()},[op]);return [d,erro,ler]
}
export const abre=(session,s,titulo)=>s.item&&s.chave!=='fabrica'?partir(session,{item:s.item,tela:s.tela,novo:s.novo.split('?')[1]||'',titulo}):ir(rotaDe(s.tela,s.novo))
export default function Roteiro({session}){
  const [d,erro,ler]=useGuia(session,'ver'),pode=s=>s.situacao!=='aguarda'&&(s.chave!=='regras'||!!session.editorial)&&(!s.item||s.chave==='fabrica'||d.pode[s.item])
  if(!d)return <Estado tipo={erro?'erro':'carregando'} texto={erro}/>
  return <div className="padrao"><Acoes><Botao type="button" onClick={ler}>Conferir de novo</Botao></Acoes>
    <p className="andamento" role="status"><strong>{d.feitos} de {d.total}</strong> passos obrigatórios feitos.{d.completo?' A fábrica está implantada.':d.proximo?` Próximo: ${d.passos.find(s=>s.chave===d.proximo).titulo}.`:''}</p>
    <Progresso className="max-w-xl" rotulo="Passos obrigatórios feitos" valor={d.feitos} max={d.total} texto={`${d.feitos} de ${d.total}`}/>
    <ol className="roteiro">{d.passos.map(s=><li key={s.chave} data-passo={s.chave} data-situacao={s.situacao} aria-current={s.chave===d.proximo?'step':undefined}><div><h2>{s.titulo}</h2><p className="etiquetas"><Etiqueta situacao={NOME[s.situacao]}>{NOME[s.situacao]}</Etiqueta> {s.obrigatorio?'Obrigatório':'Recomendado'}</p><p>{s.porque}</p><p className="ajuda">{s.detalhe}</p>
        {s.espera.length>0&&<p className="ajuda">Antes: {s.espera.join(', ')}.</p>}{s.falta.map(t=><p key={t} className="ajuda">{t}</p>)}</div>
      <div className="acoes">{pode(s)&&<Botao type="button" className={s.chave===d.proximo?'principal':undefined} onClick={()=>abre(session,s,'Roteiro de implantação')}>{s.botao}</Botao>}
        {s.chave==='equipe'&&s.situacao!=='feito'&&s.situacao!=='aguarda'&&<Elo para={rotaDe('Kits de trabalho')} className="botao">Instalar kit</Elo>}{s.chave!=='fabrica'&&(!s.novo||s.situacao==='feito')?<Elo para={rotaDe(s.tela)} className="botao">Abrir a tela</Elo>:null}</div></li>)}</ol></div>
}
export function Prontidao({session}){
  const [d,erro,ler]=useGuia(session,'prontidao')
  if(!d)return <Estado tipo={erro?'erro':'carregando'} texto={erro}/>
  return <div className="padrao"><Acoes><Botao type="button" onClick={ler}>Conferir de novo</Botao></Acoes>
    {d.pronta?<Estado titulo="Nada impede o trabalho de andar" texto="Setores, agentes, funções, regras, bases, motor e processo foram conferidos agora."/>:<><p role="status"><strong>{d.problemas.length}</strong> {d.problemas.length===1?'problema impede':'problemas impedem'} o trabalho de andar.</p>
      <ul className="problemas">{d.problemas.map(p=><li key={p.chave} data-problema={p.chave}><h2>{p.titulo}</h2><p>{p.porque}</p>{p.itens.length?<ul>{p.itens.map((x,i)=><li key={i}>{x.registro?<Elo para={rotaDe(p.tela,x.registro)}>{x.nome}</Elo>:x.nome}{x.sobre&&<small> · {x.sobre}</small>}</li>)}</ul>:<p className="ajuda">{p.quantos} item(ns). Você não tem acesso aos nomes.</p>}<Elo para={rotaDe(p.tela)} className="botao">Resolver</Elo></li>)}</ul></>}</div>
}
export function Modelos({session}){
  const [d,erro]=useGuia(session,'modelos'),[aberto,abrir]=useState(null),[falha,fail]=useState(''),[on,confirma]=useState(false)
  const ver=id=>roteiro(session,'modelo',{id}).then(r=>{abrir(r);fail('')}).catch(e=>fail(e.message))
  if(!d)return <Estado tipo={erro?'erro':'carregando'} texto={erro}/>
  const m=aberto,novos=m&&[m.setores.filter(x=>!x.existe).length,m.agentes.filter(x=>!x.existe).length,m.processo.existe?0:1],marca=x=>x.existe?<small> · já existe, não muda</small>:null
  return <div className="padrao"><ul className="modelos">{d.modelos.map(x=><li key={x.id}><h2>{x.nome}</h2><p>{x.sobre}</p><Botao type="button" aria-expanded={m?.chave===x.id} onClick={()=>ver(x.id)}>Ver o que será criado</Botao></li>)}</ul>{falha&&<p role="alert" className="erro">{falha}</p>}
    {m&&<section className="execucao" aria-label={'Prévia de '+m.nome}><h2>{m.nome}: o que será criado</h2><p>Tudo nasce como rascunho e em seu nome: agentes inativos e processo sem publicar. Você ajusta e ativa depois. Nenhuma pessoa é criada.</p>
      <h3>Setores</h3><ul>{m.setores.map(x=><li key={x.nome}>{x.nome}{marca(x)}</li>)}</ul><h3>Agentes</h3><ul>{m.agentes.map(x=><li key={x.nome}>{x.nome}<small> · {x.nivel}, {x.funcao}, em {x.setor}</small>{marca(x)}</li>)}</ul>
      <h3>Processo {m.processo.nome}{marca(m.processo)}</h3><ol>{m.processo.etapas.map((x,i)=><li key={i}>{x.nome}<small> · {x.pessoa||`falta uma pessoa com a função ${x.funcao}`}</small></li>)}</ol>
      <Botao type="button" className="principal" disabled={!novos.some(Boolean)} onClick={()=>confirma(true)}>Criar rascunhos</Botao>{!novos.some(Boolean)&&<p className="ajuda">Tudo deste modelo já existe nesta fábrica.</p>}</section>}
    {on&&<Dialog title={`Criar os rascunhos de ${m.nome}?`} confirm="Criar rascunhos" close={()=>confirma(false)} run={async()=>{const r=await roteiro(session,'aplicar',{id:m.chave});avisar(`Criados: ${r.criados.setores} setor(es), ${r.criados.agentes} agente(s) e ${r.criados.processo} processo(s), como rascunho.`);await ver(m.chave)}}><p>{novos[0]} setor(es), {novos[1]} agente(s) inativo(s) e {novos[2]} processo(s) em rascunho. Nada começa a trabalhar sozinho.</p></Dialog>}</div>
}
