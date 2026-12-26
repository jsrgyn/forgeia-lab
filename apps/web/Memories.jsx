import React,{useState} from 'react'
import {Dados,Tabela} from './Pecas.jsx'
import {Field,Form} from './campos.jsx'
import {Ato,EscolhaDe,Leitura,Operacao,Resultado} from './Colecao.jsx'
export default function Memories({data,send}){
 const s=data.state,[r,show]=useState(null),fontes=Object.fromEntries(data.sources.map(x=>[x.id,x.name])),p=s.policies
 return <section>
  <h2>Memórias</h2>
  <p>Decide o que os agentes podem procurar nos documentos aprovados. As regras obrigatórias da fábrica sempre entram. Experiência nova só vale depois de revisada.</p>
  <Operacao titulo="Buscar fontes" op="search" principal><Form op="search" send={send} title="Buscar fontes" depois={show}><Field label="Pergunta" name="query"/><Field label="Pesquisa" name="mode" options={data.modes.slice(1)} value={data.modes[1]}/></Form></Operacao>
  <Resultado titulo="Trechos encontrados" r={r} fechar={()=>show(null)}/>
  <h3>Política de busca</h3>
  {p&&Object.keys(p).length?<Tabela titulo="Modo em cada escopo" colunas={['Escopo','Modo']} linhas={Object.entries(p).map(([k,v])=>[k,v])}/>:<p>Nenhuma política definida.</p>}
  <Operacao titulo="Definir política" op="policy"><Form op="policy" send={send} title="Salvar política"><Field label="Escopo" name="scope" options={data.scopes}/><Field label="Modo" name="mode" options={data.modes}/></Form></Operacao>
  <h3>Índice de busca por significado</h3>
  {s.active?<Leitura r={s.active}/>:<p>Sem índice ativo. A busca usa só as palavras do texto.</p>}
  {s.staged&&<Ato op="switch" args={{id:s.staged.id}} principal confirma="As próximas buscas passam a usar o índice preparado.">Ativar índice preparado</Ato>}
  <Operacao titulo="Preparar índice" op="index"><Form op="index" send={send} title="Preparar índice"><EscolhaDe label="Perfil de embeddings" name="profile" de="profiles" ajuda="O modelo que transforma texto em números para buscar por significado."/></Form></Operacao>
  <Ato op="purge" perigo confirma="O índice e a memória temporária são apagados. Os documentos continuam. A busca por significado para até preparar outro índice.">Expurgar índice e cache</Ato>
  <h3>Fontes fora da busca</h3>
  {s.excluded.length?<Dados itens={s.excluded.map(x=>[fontes[x]||x,<Ato key={x} op="restore" args={{source:x}} nome="Restaurar" confirma="A fonte volta a aparecer nas buscas.">{'Restaurar '+(fontes[x]||x)}</Ato>])}/>:<p>Nenhuma fonte excluída.</p>}
  <Operacao titulo="Excluir uma fonte" op="exclude"><Form op="exclude" send={send} title="Excluir da busca" confirm="Os agentes deixam de achar esta fonte. O documento não é apagado."><Field label="Fonte técnica" name="source" options={data.sources.filter(x=>['codigo','metamodelo','fisico'].includes(x.id))}/></Form></Operacao>
 </section>
}
