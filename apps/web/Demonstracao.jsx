// Todas as peças e estados do padrão, com dados inventados na própria tela. Só existe na simulação e não grava nada.
import React,{useRef,useState} from 'react'
import Vitrine from './Vitrine.jsx'
import {Botao,Caixa} from './componentes/base.jsx'
import {Acoes} from './Acoes.jsx'
import {ir,comRegistro} from './rotas.js'
import {sem} from './telas.js'
import {Dados,Detalhes,Estado,NATUREZAS,Selo,Valor} from './Pecas.jsx'
import {avisar,confirmar,Dialog} from './Dialogo.jsx'
import Lista,{Quadro} from './Lista.jsx'
import Formulario from './Formulario.jsx'
import Ficha,{Historico} from './Ficha.jsx'

const CORES=['Azul','Verde','Âmbar'],inicio=Array.from({length:137},(_,i)=>({id:'m'+(i+1),nome:`Amostra ${String(i+1).padStart(3,'0')}`,cor:CORES[i%3],situacao:i%9?'Ativo':'Inativo',peso:(i*37)%100,versao:1}))
const PESSOAS=['Iara Souza','Olavo Pires','Mina Sá','Téo Lima'].map((nome,i)=>({id:'p'+i,nome,sobre:['QA','Autoria','Produto','Operações'][i]})),espera=ms=>new Promise(ok=>setTimeout(ok,ms))
const GRUPOS=[{titulo:'Identificação',ajuda:'Um grupo reúne campos do mesmo assunto.',campos:[{nome:'nome',rotulo:'Nome',obrigatorio:true,min:3,max:60,ajuda:'De 3 a 60 caracteres.'},{nome:'cor',rotulo:'Escolha curta',obrigatorio:true,opcoes:CORES},{nome:'pessoa',rotulo:'Pessoa',tipo:'pessoa',procurar:async q=>{await espera(150);return PESSOAS.filter(p=>sem(p.nome).includes(sem(q)))},nomeDe:v=>PESSOAS.find(p=>p.id===v)?.nome,ajuda:'Escolha com busca.'},{nome:'quando',rotulo:'Data',tipo:'data'},
    {nome:'peso',rotulo:'Número com unidade',tipo:'numero',de:0,ate:100,unidade:'quilos'},{nome:'nada',rotulo:'Escolha sem opções',opcoes:[],semOpcao:'Não há opções. A tela diz o que fazer.'}]},
  {titulo:'Detalhes',campos:[{nome:'marcas',rotulo:'Escolha múltipla',tipo:'varios',opcoes:['Leve','Frágil','Urgente','Reciclável']},{nome:'texto',rotulo:'Texto longo',tipo:'longo',max:500},{nome:'arquivo',rotulo:'Arquivo',tipo:'arquivo',ajuda:'Até 1,2 MB.'},{nome:'avisa',rotulo:'Avisar por mensagem',tipo:'sim',ajuda:'Marcar ou não.'}]},
  {avancado:true,titulo:'Configuração avançada',ajuda:'O valor padrão é seguro. Mude só se souber por quê.',campos:[{nome:'limite',rotulo:'Limite',tipo:'numero',de:1,ate:50,unidade:'por minuto',ajuda:'Padrão: 10.'}]}]
export default function Demonstracao({registro}){
  const base=useRef(inicio),[vez,muda]=useState(0),[on,abre]=useState(false),mudou=()=>muda(n=>n+1),d=base.current.find(x=>x.id===registro)
  // Imita o servidor: mesma resposta, com página, total e ordem estável.
  async function ler(p){
    await espera(120);const b=sem(p.busca),k=(p.ordem||'nome').replace('-',''),s=p.ordem?.startsWith('-')?-1:1
    const x=base.current.filter(l=>sem(l.nome).includes(b)&&Object.entries(p.filtros).every(([c,v])=>l[c]===v)).sort((a,c)=>(a[k]<c[k]?-1:a[k]>c[k]?1:0)*s||(a.id<c.id?-1:1)),paginas=Math.max(1,Math.ceil(x.length/p.tamanho)),pagina=Math.min(p.pagina,paginas),de=(pagina-1)*p.tamanho,itens=x.slice(de,de+p.tamanho)
    return {itens,total:x.length,pagina,paginas,tamanho:p.tamanho,de:de+1,ate:de+itens.length}
  }
  const troca=m=>{base.current=base.current.map(x=>x.id===registro?{...x,...m,versao:x.versao+1}:x);mudou()}
  const nova=async(v,versao)=>{await espera(400);if(d&&versao!==base.current.find(x=>x.id===registro).versao)throw Object.assign(Error('Versão antiga'),{status:409});if(v.nome==='Amostra 001'&&!d)throw Object.assign(Error('Confira'),{status:422,fields:{nome:'Já existe uma amostra com este nome'}});return v}
  const lista=<Lista nome={['amostra','amostras']} ler={ler} vez={vez} aberto={registro} padrao={{ordem:'nome',situacao:'Ativo'}} colunas={[{chave:'nome',nome:'Nome',ordem:true},{chave:'cor',nome:'Cor',ordem:true},{chave:'peso',nome:'Peso',ordem:true},{chave:'situacao',nome:'Situação'}]} filtros={[{chave:'cor',nome:'Cor',opcoes:CORES,todos:'Todas'},{chave:'situacao',nome:'Situação',opcoes:['Ativo','Inativo'],todos:'Todas'}]} acoes={l=><Botao type="button" onClick={()=>avisar('Ação em '+l.nome)}>Avisar</Botao>} vazio={{texto:'Sem amostras.'}}/>
  const ficha=d&&{nome:d.nome,cor:d.cor,peso:d.peso,limite:10,marcas:[],avisa:false}
  const painel=registro==='novo'?<article className="registro" aria-label="Nova amostra"><Formulario titulo="Nova amostra" grupos={GRUPOS} inicial={{limite:10}} botao="Criar" salvar={nova} fechar={()=>ir(comRegistro())} depois={v=>{base.current=[{id:'m'+Date.now(),situacao:'Ativo',peso:0,...v,versao:1},...base.current];mudou();avisar('Amostra criada só nesta tela.');return ir(comRegistro(),{forcar:true})}}/></article>:
    d&&<Ficha dado={d} resumido={{responsaveis:[['Responsável','Iara Souza']],ultimas:[{titulo:'Mudança 40',quando:'05/01/2026, 09:00 · por Iara Souza'}],atalhos:[{nome:'Ver as amostras azuis',para:'/sistema/pecas?cor=Azul'}]}} titulo={d.nome} situacao={d.situacao} reler={async()=>{}} acoes={[{nome:'Duplicar',fazer:()=>ir(comRegistro('novo'))},{nome:'Inativar',some:d.situacao!=='Ativo',fazer:async()=>{if(await confirmar({titulo:'Inativar '+d.nome+'?',texto:'Sai das listas de escolha. Dá para reativar.',botao:'Inativar',perigo:true}))troca({situacao:'Inativo'})}},{nome:'Reativar',principal:true,some:d.situacao==='Ativo',fazer:()=>troca({situacao:'Ativo'})},{nome:'Ação parada',fazer(){},motivo:'o botão diz por que não pode ser usado.'}]}
      abas={{dados:{nome:'Dados',mostra:()=><><Botao type="button" onClick={()=>troca({nome:d.nome.split(' · ')[0]+' · mudado por outra pessoa',cor:'Âmbar'})}>Simular mudança de outra pessoa</Botao><Formulario key={registro} grupos={GRUPOS} inicial={ficha} versao={d.versao} salvar={nova} reler={async()=>{const x=base.current.find(x=>x.id===registro);return {valores:{nome:x.nome,cor:x.cor,peso:x.peso},versao:x.versao}}} depois={v=>{troca({nome:v.nome,cor:v.cor,peso:v.peso});avisar('Alterações salvas só nesta tela.')}}/></>},vinculos:{nome:'Vínculos',mostra:()=><Dados itens={[['Fica em','Prateleira A'],['Sem valor','']]}/>},
        historico:{nome:'Histórico',mostra:()=><Historico ler={async p=>{const n=p.antes||41;return {itens:Array.from({length:Math.min(20,n-1)},(_,i)=>({seq:n-1-i,action:'Mudança '+(n-1-i),actor:'Iara Souza',created:'2026-01-05T12:00:00Z'})),proximo:n>21?n-20:null}}}/>}}}/>
  return <><Quadro lista={lista} registro={painel}/><Acoes principal={{nome:'Nova amostra',fazer:()=>ir(comRegistro('novo'))}} outras={[{nome:'Mostrar um aviso',fazer:()=>avisar('Aviso de exemplo.')},{nome:'Ação parada no menu',motivo:'O menu diz por que não pode.'}]}/><div className="padrao">
    <Vitrine/>
    <h2>Selos de natureza</h2><ul className="ligados">{Object.entries(NATUREZAS).map(([k,v])=><li key={k}><Selo natureza={k}/><span>{v}</span></li>)}</ul>
    <h2>Estados</h2><Estado tipo="carregando"/><Estado titulo="Nenhuma amostra" texto="Crie a primeira."><Botao type="button">Criar</Botao></Estado><Estado tipo="erro" texto="O servidor não respondeu. Tente de novo."/><Estado tipo="sem-permissao" texto="Peça a um administrador."/>
    <h2>Diálogos e avisos</h2><div className="acoes"><Botao type="button" onClick={async()=>avisar(await confirmar({titulo:'Confirmar a ação?',texto:'O diálogo sempre diz o efeito.',botao:'Entendi'})?'Você confirmou.':'Você desistiu.')}>Pedir confirmação</Botao><Botao type="button" onClick={()=>abre(true)}>Diálogo com campo</Botao></div>
    {on&&<Dialog title="Por que mudar?" confirm="Registrar" close={()=>abre(false)} run={async v=>avisar('Motivo: '+v.motivo)}><div className="campo"><label htmlFor="demo-motivo">Motivo</label><Caixa id="demo-motivo" name="motivo" required/></div></Dialog>}
    <h2>Dado técnico</h2><Valor v={{resultado:'aprovado',itens_vistos:3,passos:['ler','conferir']}}/><Detalhes itens={{'Impressão':'9f2c…exemplo'}}/></div></>
}
