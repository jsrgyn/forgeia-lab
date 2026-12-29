// O que a plataforma traz pronto e a lista de todas as telas por natureza. As duas só mostram.
import React,{useEffect,useState} from 'react'
import {Botao} from './componentes/base.jsx'
import {post} from './api.js'
import {categorias,telas,endereco,partes,sem} from './telas.js'
import {Dados,Estado,NATUREZAS} from './Pecas.jsx'
import Elo from './Elo.jsx'
import Lista,{Quadro} from './Lista.jsx'

export function Padroes({session}){
  const [d,set]=useState(null),[erro,fail]=useState(''),ler=()=>post('profiles/padroes',{},session.csrf).then(r=>{set(r);fail('')}).catch(e=>fail(e.message))
  useEffect(()=>{ler()},[])
  if(!d)return <div className="padrao">{erro?<Estado tipo="erro" texto={erro}><Botao type="button" onClick={ler}>Tentar de novo</Botao></Estado>:<Estado tipo="carregando"/>}</div>
  return <div className="padrao">{d.grupos.map((g,i)=><details key={g.nome} className="grupo-p" open={i===0}><summary>{g.nome} · {g.itens.length}</summary><p>{g.sobre}</p>
    {g.itens.some(x=>x.sobre)?<Dados itens={g.itens.map(x=>[x.nome,x.sobre||'—'])}/>:<ul>{g.itens.map(x=><li key={x.nome}>{x.nome}</li>)}</ul>}</details>)}</div>
}
const NOME=Object.fromEntries(categorias.map(c=>[c.chave,c.nome])),mesmo=(a,b)=>sem(a).trim()===sem(b).trim()
export function Telas({session,rights}){
  const linhas=telas.filter(t=>!t.simulacao||session.trial).map((t,i)=>({id:t.categoria+'/'+t.chave,t,nome:t.nome,categoria:NOME[t.categoria],natureza:t.natureza,sobre:t.sobre,abre:partes(t,rights,session)[0],
    reune:t.partes.length>1?t.partes.map(p=>p.nome).join(', '):'',antes:t.partes.map(p=>p.modulo||p.pagina).filter(n=>!mesmo(n,t.nome)).join(', '),posicao:String(i).padStart(3,'0')}))
  async function ler(p){
    const b=sem(p.busca),k=(p.ordem||'').replace('-','')||'posicao',s=p.ordem?.startsWith('-')?-1:1
    const x=linhas.filter(l=>sem([l.nome,l.sobre,l.reune,l.antes,l.t.palavras].join(' ')).includes(b)&&(!p.filtros.natureza||l.natureza===p.filtros.natureza)&&(!p.filtros.categoria||l.t.categoria===p.filtros.categoria)).sort((a,c)=>a[k].localeCompare(c[k],'pt-BR')*s||a.posicao.localeCompare(c.posicao))
    const paginas=Math.max(1,Math.ceil(x.length/p.tamanho)),pagina=Math.min(p.pagina,paginas),de=(pagina-1)*p.tamanho,itens=x.slice(de,de+p.tamanho)
    return {itens,total:x.length,pagina,paginas,tamanho:p.tamanho,de:de+1,ate:de+itens.length}
  }
  return <Quadro lista={<Lista nome={['tela','telas']} ler={ler} busca="Buscar por nome ou assunto" padrao={{}}
    rota={id=>{const l=linhas.find(x=>x.id===id);return endereco(l.t,l.abre||l.t.partes[0])}} colunas={[{chave:'nome',nome:'Tela',ordem:true,abaixo:l=>l.sobre},{chave:'natureza',nome:'Natureza',ordem:true},{chave:'categoria',nome:'Categoria',ordem:true},{chave:'reune',nome:'Partes'},{chave:'antes',nome:'Também conhecida como'}]}
    filtros={[{chave:'natureza',nome:'Natureza',opcoes:Object.keys(NATUREZAS),todos:'Todas'},{chave:'categoria',nome:'Categoria',opcoes:categorias.map(c=>({id:c.chave,nome:c.nome})),todos:'Todas'}]}/>}/>
}
