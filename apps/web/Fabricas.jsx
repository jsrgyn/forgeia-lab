// Fábricas da instância. Só o administrador abre; criar leva a pessoa para dentro da fábrica nova.
import React,{useEffect,useState} from 'react'
import {Botao,Caixa} from './componentes/base.jsx'
import {post} from './api.js'
import {local} from './metrics.mjs'
import {ir,comRegistro} from './rotas.js'
import {Acoes} from './Acoes.jsx'
import {Dados,Estado} from './Pecas.jsx'
import {avisar,Dialog} from './Dialogo.jsx'
import Lista,{Quadro} from './Lista.jsx'
import Formulario from './Formulario.jsx'
import Ficha,{useRegistro} from './Ficha.jsx'
import Configuracao from './Configuracao.jsx'

export default function Fabricas({session,registro,enter}){
  const api=(op,args={})=>post('fabricas/'+op,args,session.csrf),novo=registro==='novo'
  const [vez,recarrega]=useState(0),[o,setO]=useState(null),[janela,abre]=useState(''),r=useRegistro(id=>api('ver',{id}),novo?'':registro),d=r.dado
  useEffect(()=>{api('opcoes').then(setO).catch(()=>{})},[])
  const fecha=()=>ir(comRegistro()),feito=async t=>{avisar(t);recarrega(n=>n+1);await r.reler()}
  // Mudou a fábrica aberta: a sessão traz de novo o nome, o fuso e a situação.
  const renova=id=>id===session.project?post('account/trocar',{fabrica:id},session.csrf).then(enter):null
  const campos=fusos=>[{nome:'nome',rotulo:'Nome',obrigatorio:true,min:2,max:80},{nome:'ramo',rotulo:'Ramo',max:80,ajuda:'O que ela faz. Por exemplo: alimentos, software, marketing.'},{nome:'sobre',rotulo:'Descrição',tipo:'longo',linhas:2,max:500},
    {nome:'fuso',rotulo:'Fuso horário',obrigatorio:true,opcoes:fusos||[],ajuda:'Prazos, telas e relatórios desta fábrica usam este horário.'}]
  const valores=x=>({nome:x.nome,ramo:x.ramo,sobre:x.sobre,fuso:x.fuso,responsavel:x.responsavel})
  const lista=<Lista nome={['fábrica','fábricas']} ler={p=>api('lista',p)} aberto={registro} vez={vez} busca="Buscar por nome ou ramo" padrao={{ordem:'nome'}}
    colunas={[{chave:'nome',nome:'Nome',ordem:true},{chave:'ramo',nome:'Ramo'},{chave:'responsavel_nome',nome:'Responsável',mostra:l=>l.responsavel_nome&&!l.responsavel_ativo?l.responsavel_nome+' · sem acesso':l.responsavel_nome},{chave:'fuso_nome',nome:'Fuso'},{chave:'pessoas',nome:'Pessoas',ordem:true},{chave:'lugares',nome:'Lugares',ordem:true},{chave:'situacao',nome:'Situação',ordem:true}]}
    filtros={[{chave:'situacao',nome:'Situação',opcoes:['Ativa','Inativa'],todos:'Todas'}]}/>
  let painel=null
  if(novo)painel=<article className="registro" aria-label="Nova fábrica">{!o?<Estado tipo="carregando"/>:<Formulario titulo="Nova fábrica" botao="Criar fábrica" fechar={fecha} inicial={{nome:'',ramo:'',sobre:'',fuso:o.fusos[0].id,funcao:''}}
      grupos={[{titulo:'Identificação',ajuda:'Ela nasce com um escritório e cinco setores de exemplo, que você ajusta ou inativa. Você começa como responsável e pode trocar depois de incluir as pessoas.',campos:[...campos(o.fusos),{nome:'funcao',rotulo:'Sua função no processo',opcoes:o.funcoes,vazio:'Nenhuma por enquanto',ajuda:'Diz quais etapas de uma demanda você decide.'}]}]}
      salvar={v=>post('account/fabrica',v,session.csrf)} depois={async(s,v)=>{await ir(comRegistro(s.project),{forcar:true});enter(s);avisar(`Fábrica ${v.nome} criada. Você já está nela.`)}}/>}</article>
  else if(registro)painel=<Ficha {...r} resumido={d&&{responsaveis:[['Responsável',d.responsavel_nome]],ultimas:d.historico.map(x=>({titulo:x.acao,quando:local(x.quando)+' · por '+x.quem}))}} titulo={d?.nome} resumo={d?.ramo} situacao={d?.situacao} acoes={d?[{nome:'Entrar nesta fábrica',some:!d.participo||d.id===session.project,fazer:()=>post('account/trocar',{fabrica:d.id},session.csrf).then(enter)},{nome:'Inativar',some:d.situacao!=='Ativa',fazer:()=>abre('inativar')},{nome:'Reativar',principal:true,some:d.situacao==='Ativa',fazer:()=>abre('reativar')}]:[]}
      abas={d?{dados:{nome:'Dados',mostra:()=><Formulario key={d.versao} inicial={valores(d)} versao={d.versao} botao="Salvar alterações" reler={async()=>{const x=await api('ver',{id:registro});return {valores:valores(x),versao:x.versao}}}
          grupos={[{campos:[...campos(d.fusos),{nome:'responsavel',rotulo:'Responsável',obrigatorio:true,opcoes:[...d.pessoas.map(p=>({id:p.id,nome:p.nome,sobre:p.funcao})),...(d.responsavel_ativo||!d.responsavel?[]:[{id:d.responsavel,nome:d.responsavel_nome,sobre:'sem acesso'}])],ajuda:'Só aparecem pessoas ativas desta fábrica. Para incluir outras, use Usuários.'}]}]}
          salvar={(v,versao)=>api('salvar',{...v,id:registro,versao})} depois={async()=>{await feito('Alterações salvas.');await renova(registro)}}/>},
        numeros:{nome:'Números',mostra:()=><Dados itens={[['Pessoas ativas',d.numeros.pessoas],['Escritórios',d.numeros.escritorios],['Setores',d.numeros.setores],['Demandas abertas',d.numeros.demandas],['Trabalhos na fila ou em execução',d.numeros.trabalhos],['Criada em',local(d.criada)]]}/>},
        configuracao:{nome:'Configuração efetiva',mostra:()=>d.id===session.project?<Configuracao session={session} tipo="fabrica" niveis={[['fabrica','Esta fábrica'],['instancia','Toda a instância']]}/>:<p>Entre nesta fábrica para ver e mudar a configuração dela.</p>},
        historico:{nome:'Histórico',mostra:()=>d.historico.length?<ol className="historico">{d.historico.map(x=><li key={x.seq}><strong>{x.acao}</strong><small>{local(x.quando)} · por {x.quem}{x.motivo&&' · '+x.motivo}</small></li>)}</ol>:<p>Nenhuma mudança registrada.</p>}}:{}}>{d?.falta.length>0&&<section role="note" className="atencao"><h3>O que falta</h3><ul>{d.falta.map(x=><li key={x}>{x}</li>)}</ul></section>}</Ficha>
  const muda=async(ativa,motivo='')=>{await api('situacao',{id:registro,versao:d.versao,ativa,motivo});await feito(ativa?'Fábrica reativada.':'Fábrica inativada.');await renova(registro)}
  return <><Acoes><Botao type="button" className="principal" onClick={()=>ir(comRegistro('novo'))}>Nova fábrica</Botao></Acoes><Quadro lista={lista} registro={painel}/>
    {janela==='inativar'&&<Dialog title={`Inativar ${d.nome}?`} confirm="Inativar" danger close={()=>abre('')} run={v=>muda(false,v.motivo)}><p>Trabalho novo não começa: demandas, execuções e envios são recusados. {d.numeros.trabalhos?`${d.numeros.trabalhos} trabalho(s) na fila esperam a fábrica voltar.`:'Não há trabalho na fila agora.'} O histórico e as consultas continuam.</p>
      <div className="campo"><label htmlFor="jan-motivo">Motivo</label><Caixa id="jan-motivo" name="motivo" required maxLength={300}/></div></Dialog>}
    {janela==='reativar'&&<Dialog title={`Reativar ${d.nome}?`} confirm="Reativar" close={()=>abre('')} run={()=>muda(true)}><p>Trabalho novo volta a ser aceito, e a fila continua de onde parou.</p></Dialog>}</>
}
