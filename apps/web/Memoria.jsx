// Memória: o que se aprendeu no trabalho. Proposta por uma pessoa, conferida por outra, com prazo e com direito de contestar e esquecer.
import React,{useEffect,useState} from 'react'
import {Botao,Caixa,Selecao} from './componentes/base.jsx'
import {chama} from './chamada.js'
import {ir,comRegistro} from './rotas.js'
import {allowed} from './permissao.js'
import {local} from './metrics.mjs'
import {Acoes} from './Acoes.jsx'
import {Preview} from './Markdown.jsx'
import {Dados,Detalhes,Estado} from './Pecas.jsx'
import {avisar,Dialog} from './Dialogo.jsx'
import Lista,{Quadro} from './Lista.jsx'
import Formulario from './Formulario.jsx'
import Ficha,{Historico,useRegistro,doHistorico} from './Ficha.jsx'
import Elo from './Elo.jsx'
import Autoria from './Autoria.jsx'

const AREA='Memória e provas',CURTAS=['curta','sessão'],dia=v=>v&&local(v).split(',')[0]
const SOBRE={curta:'Some em minutos.',sessão:'Vale até o fim do assunto.','longo prazo':'Fato que continua valendo.',episódio:'O que aconteceu em um caso.',projeto:'Vale para esta fábrica.',equipe:'Vale para a sua equipe.',decisão:'O que foi decidido e por quê.','erro e solução':'O que falhou e como se resolveu.'}
const FAZ={assume:['Começar revisão','Quem propôs passa a ver que a revisão começou. A memória continua fora de uso.','Revisão iniciada.'],contest:['Contestar','A memória sai de uso agora e volta para quem revisa.','Memória contestada e fora de uso.'],forget:['Esquecer','O texto, o índice e as provas que o repetem são apagados. Não dá para desfazer. O registro de que existiu continua.','Memória esquecida.']}
const FATO={'propor memória':'Proposta','aprovar memória':'Aprovada','recusar memória':'Recusada','começar revisão':'Revisão iniciada','contestar memória':'Contestada','esquecer memória':'Esquecida','expirar memória':'Venceu','resolver conflito':'Substituída por outra',propose:'Proposta',review:'Revisada',assume:'Revisão iniciada',contest:'Contestada',forget:'Esquecida',responsavel:'Responsável trocado'}
export default function Memoria({session,registro}){
  const api=(op,args)=>chama(session,AREA,op,args),novo=registro==='novo'
  const [pode,setPode]=useState(null),[o,setO]=useState(null),[vez,recarrega]=useState(0),[janela,abre]=useState(''),[achado,mostra]=useState(null)
  const r=useRegistro(id=>api('ver',{id}),novo?'':registro),d=r.dado,grava=pode?allowed(pode,'propose'):false
  useEffect(()=>{api('opcoes').then(setO).catch(()=>{})},[vez]);useEffect(()=>abre(''),[registro])
  const feito=async t=>{avisar(t);recarrega(n=>n+1);await r.reler()},fecha=()=>ir(comRegistro())
  const lista=<Lista nome={['memória','memórias']} ler={p=>api('lista',p).then(x=>{setPode(x.permissao);return x})} aberto={registro} vez={vez} busca="Buscar por assunto, texto ou origem" padrao={{ordem:'situacao'}} topo={()=>pode&&!pode.gravar&&<p>Seu perfil só consulta este módulo.</p>}
    colunas={[{chave:'assunto',nome:'Assunto',ordem:true,abaixo:x=>x.texto},{chave:'situacao',nome:'Situação',ordem:true,mostra:x=>x.minha?<strong>{x.situacao} · espera você</strong>:x.situacao},{chave:'escopo',nome:'Vale para',mostra:x=>x.escopo.replace(/^Projeto$/,'Fábrica')},{chave:'origem',nome:'Origem'},{chave:'confirmou',nome:'Confirmada por'},{chave:'vence',nome:'Vence em',ordem:true,mostra:x=>dia(x.vence)}]}
    filtros={[{chave:'situacao',nome:'Situação',todos:'Todas'},{chave:'tipo',nome:'Tipo'},{chave:'alcance',nome:'Vale para'}]} vazio={{titulo:'Nenhuma memória ainda',texto:'Memória é o que se aprendeu no trabalho. Proponha a primeira; ela vale depois que outra pessoa conferir.'}}/>
  const curta=v=>CURTAS.includes(v.kind),minutos=v=>(o?.limites[v.kind]||525600)<2880
  const grupos=o&&[{campos:[{nome:'subject',rotulo:'Assunto',obrigatorio:true,min:3,max:120,ajuda:'Duas memórias com o mesmo assunto são comparadas antes de aprovar.'},{nome:'text',rotulo:'O que se aprendeu',tipo:'markdown',compacta:true,rascunho:'memoria:nova',obrigatorio:true,min:10,max:2000},{nome:'origin',rotulo:'De onde veio',obrigatorio:true,min:3,max:200,ajuda:'Reunião, chamado, documento ou pessoa.'},{nome:'fonte',rotulo:'Quem escreveu o texto',obrigatorio:true,opcoes:o.fontes,ajuda:'Texto que nasceu de documento, página, e-mail ou agente continua marcado como conteúdo externo.'},
      {nome:'kind',rotulo:'Tipo',obrigatorio:true,opcoes:o.tipos.map(t=>({...t,sobre:SOBRE[t.id]})),puxa:()=>({prazo:''})},{nome:'scope',rotulo:'Vale para',obrigatorio:true,opcoes:o.escopos,se:v=>!curta(v)&&v.kind!=='equipe'},{nome:'reviewer',rotulo:'Quem confere',obrigatorio:true,opcoes:o.revisores.map(p=>({...p,sobre:p.funcao})),semOpcao:'Não há outra pessoa ativa com acesso.',se:v=>!curta(v),ajuda:'Precisa ser outra pessoa.'},
      {nome:'responsavel',rotulo:'Responsável',opcoes:o.pessoas.map(p=>({...p,sobre:p.funcao})),vazio:'Eu mesmo',se:v=>!curta(v)&&v.scope!=='Pessoal',ajuda:'Quem mantém a memória em dia.'},
      {nome:'setor',rotulo:'Setor de origem',opcoes:o.setores,vazio:'Nenhum: vale para a fábrica inteira',se:v=>!curta(v)&&v.scope!=='Pessoal'&&o.setores.length>0,ajuda:'Com um setor, os agentes de outros setores não a consultam sem um compartilhamento aprovado.'}]},
    {titulo:'Prazo e dados pessoais',avancado:true,campos:[{nome:'prazo',rotulo:'Vence depois de',tipo:'numero',de:1,ate:365,ajuda:'Vazio usa o prazo do tipo. Vencida, ela é apagada.',unidade:'dias',se:v=>!minutos(v)},{nome:'prazo',rotulo:'Vence depois de',tipo:'numero',de:1,ate:1440,unidade:'minutos',se:minutos},{nome:'class',rotulo:'Classe dos dados',obrigatorio:true,opcoes:o.classes,ajuda:'Dado sensível não entra em memória.'},{nome:'basis',rotulo:'Base ou consentimento',obrigatorio:true,min:5,max:200,se:v=>v.class==='Pessoal'},{nome:'session',rotulo:'Sessão',obrigatorio:true,max:60,se:curta,ajuda:'Nome do assunto em que ela vale.'}]}]
  let painel=null
  if(novo)painel=<article className="registro" aria-label="Propor memória">{!o?<Estado tipo="carregando"/>:<Formulario titulo="Propor memória" botao="Enviar para conferência" fechar={fecha} grupos={grupos} inicial={{subject:'',text:'',origin:'',fonte:'Pessoa',kind:'projeto',scope:'Projeto',reviewer:'',responsavel:'',setor:'',prazo:'',class:'Interna',basis:'',session:''}}
      salvar={(v,_,chave)=>{const {prazo,...x}=v,n=prazo&&(minutos(v)?prazo:prazo*1440);return api('propose',{...Object.fromEntries(Object.entries(x).filter(([,k])=>k!==''&&k!==undefined)),...(n?{minutes:Math.min(n,o.limites[v.kind])}:{}),chave})}} depois={x=>{avisar(x.situacao==='Proposta'?'Proposta enviada. Ela vale depois da conferência.':'Memória guardada para esta sessão.');recarrega(n=>n+1);return ir(comRegistro(x.id),{forcar:true})}}/>}</article>
  else if(registro){
    const p=d?.pode||{}
    painel=<Ficha {...r} resumido={d&&{responsaveis:[['Titular',d.titular]],ultimas:doHistorico(p=>api('historico',{...p,registro}),x=>FATO[x.action])}} titulo={d?.assunto} resumo={d&&`${SOBRE[d.tipo]||''} Titular: ${d.titular}`} situacao={d?.situacao}
      acoes={grava&&d?[{nome:'Começar revisão',some:!p.comecar,fazer:()=>abre('assume')},{nome:'Decidir',principal:true,some:!p.decidir,fazer:()=>abre('review')},{nome:'Contestar',some:!p.contestar,fazer:()=>abre('contest')},{nome:'Esquecer',some:!p.esquecer,fazer:()=>abre('forget')}]:[]}
      abas={d?{dados:{nome:'Dados',mostra:()=><>{d.texto?<Preview value={d.texto} label="O que se aprendeu" indice={false}/>:<p>O texto não está mais guardado ou você não pode lê-lo.</p>}{d.contestacao&&<section role="note" className="atencao"><h3>Contestada por {d.contestacao.quem}</h3><p>{d.contestacao.motivo}</p></section>}
            {d.conflitos.length>0&&<section role="note" className="atencao"><h3>Já vale outra com este assunto</h3>{d.conflitos.map(c=><p key={c.id}><Elo para={comRegistro(c.id)}>{c.assunto}</Elo>: {c.texto} · origem: {c.origem}</p>)}</section>}
            <Dados itens={[['Tipo',d.tipo],['Vale para',d.escopo==='Projeto'?'Fábrica':d.escopo+(d.equipe?' '+d.equipe:'')],['Origem',d.origem],['Quem confere',d.revisor],['Criada em',d.criada&&local(d.criada)],['Vence em',d.vence&&local(d.vence)],['Classe dos dados',d.classe],['Base ou consentimento',d.base],['Motivo da última decisão',d.nota],['Retirado do texto por segurança',d.removidos.join(', ')]]}/>
            {d.responde&&<Autoria session={session} tipo="Memórias" id={registro} mudou={()=>feito('Responsável trocado.')}/>}<Detalhes itens={{Identificador:d.id}}/></>},historico:{nome:'Histórico',mostra:()=><Historico key={d.versao} ler={q=>api('historico',{...q,registro})} frase={x=>FATO[x.action]}/>}}:{}}/>
  }
  const [nome,texto,ok]=FAZ[janela]||[]
  return <><Acoes principal={grava&&{nome:'Propor memória',fazer:()=>ir(comRegistro('novo'))}} outras={[pode&&{nome:'O que seria lembrado',fazer:()=>{mostra(null);abre('recall')}}]}/><Quadro lista={lista} registro={painel}/>
    {nome&&<Dialog title={nome+'?'} confirm={nome} danger={janela!=='assume'} close={()=>abre('')} run={async v=>{await api(janela,{id:registro,versao:d.versao,...(v.motivo?{note:v.motivo}:{})});await feito(ok)}}><p>{texto}</p>{janela!=='assume'&&<div className="campo"><label htmlFor="jan-motivo">Motivo</label><Caixa id="jan-motivo" name="motivo" required maxLength={janela==='forget'?100:300}/></div>}</Dialog>}
    {janela==='review'&&<Dialog title={'Decidir sobre '+d.assunto} confirm="Registrar decisão" close={()=>abre('')} run={async v=>{await api('review',{id:registro,versao:d.versao,result:v.decisao,note:v.motivo,...(v.troca?{replace:true}:{})});await feito(v.decisao==='aprovar'?'Memória em vigor.':'Memória recusada.')}}><Preview value={d.texto} label="O que se aprendeu" indice={false}/>
      <div className="campo"><label htmlFor="jan-decisao">Decisão</label><Selecao id="jan-decisao" name="decisao" required defaultValue=""><option value="">Selecione</option><option value="aprovar">Aprovar: passa a valer</option><option value="recusar">Recusar: fica fora de uso</option></Selecao></div><div className="campo"><label htmlFor="jan-motivo">Motivo</label><Caixa id="jan-motivo" name="motivo" required maxLength={300}/></div>
      {d.conflitos.length>0&&<div className="campo marcar"><label><Caixa type="checkbox" name="troca" value="1"/> Aprovar esta e tirar de vigor a que já vale: {d.conflitos.map(c=>c.texto).join(' / ')}</label></div>}</Dialog>}
    {janela==='recall'&&<Dialog title="O que seria lembrado" confirm="Buscar" cancel="Fechar" close={()=>abre('')} run={async v=>{const x=await api('recall',{query:v.busca,...(v.sessao?{session:v.sessao}:{})});mostra(Array.isArray(x.memorias)?x.memorias:[]);return 'fica'}}><p>Mostra as memórias em vigor que combinam com um assunto. A busca compara palavras; não reconhece sinônimos.</p><div className="campo"><label htmlFor="jan-busca">Assunto</label><Caixa id="jan-busca" name="busca" required maxLength={300}/></div><div className="campo"><label htmlFor="jan-sessao">Sessão (opcional)</label><Caixa id="jan-sessao" name="sessao" maxLength={60}/></div>
      {achado&&<div role="status">{achado.length?<ul className="ligados">{achado.map(m=><li key={m.id}><strong>{m.assunto}</strong><small>{m.texto} · origem: {m.origem}</small></li>)}</ul>:<p>Nada em vigor sobre isso.</p>}</div>}</Dialog>}</>
}
