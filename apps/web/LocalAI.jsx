import React from 'react'
import {Dados} from './Pecas.jsx'
import {Field,Form} from './campos.jsx'
import {Ato,Colecao,Item,Operacao} from './Colecao.jsx'
export default function LocalAI({data,send}){
 const h=data.hardware
 return <section>
  <h2>IA · Local</h2>
  <p>Modelos que rodam nesta máquina, sem sair da rede interna. Baixar modelos está desativado.</p>
  <h3>Capacidade desta máquina</h3>
  <Dados itens={[['Resumo',`CPU ${h.cpu} · RAM ${h.free} de ${h.ram} MiB livres`],['Disco livre',h.disk+' MiB'],['Placa de vídeo',h.gpu],['Programa',h.runtime],['Processos',h.pids],['Limite por modelo','1 CPU e 2048 MiB']]}/>
  <Operacao titulo="Cadastrar modelo" op="create" principal><Form op="create" title="Cadastrar no catálogo" send={send}>
   <Field label="Servidor interno autorizado" name="server" options={data.servers}/><Field label="Modelo" name="model"/><Field label="Origem" name="source" ajuda="De onde o modelo veio."/>
   <Field label="Revisão" name="revision" ajuda="Código hexadecimal que identifica a versão exata."/><Field label="Licença" name="license"/><Field label="Quantização" name="quantization" ajuda="Quanto o modelo foi comprimido. Por exemplo: Q4."/>
   {[['context','Contexto','Quanto texto ele lê, em tokens.'],['memory','Memória em MiB'],['size','Tamanho em MiB'],['concurrency','Pedidos ao mesmo tempo'],['timeout','Tempo limite em segundos']].map(([name,label,ajuda])=><Field key={name} {...{name,label,ajuda}} type="number" min="1"/>)}
  </Form></Operacao>
  <Colecao de="records" nome={['modelo','modelos']} titulo="Catálogo local" ordem="recentes" filtros={{server:'Servidor',status:'Situação'}} vazio={['Catálogo local vazio','Cadastre um modelo já instalado para conferir e testar.']}>{r=>
   <Item key={r.id} titulo={r.model} selo={r.status} linhas={[`${r.model} · ${r.server} · ${r.status}`,`${r.location} · licença ${r.license} · ${r.size} MiB`,'Instalados: '+(r.installed?.join(', ')||'nenhum confirmado'),`Resposta em ${r.latency_ms??'—'} ms · pico de memória ${r.api_peak_kib??'—'} KiB · ${r.tokens??'sem contagem de'} tokens`,`Download bloqueado · ${r.size} MiB`]} tecnico={{Origem:r.source,Revisão:r.revision,Quantização:r.quantization}} acoes={<>
     <Ato op="discover" args={{id:r.id}}>Descobrir modelos</Ato>
     {!r.reviewed?<Ato op="review" args={{id:r.id}} confirma="Você confirma que conferiu de onde o modelo veio e que a licença permite este uso.">Confirmar conferência de origem e licença</Ato>:<Ato op="test" args={{id:r.id}} confirma="Faz um pedido curto ao modelo nesta máquina e mede tempo e memória.">Testar localmente</Ato>}</>}/>}</Colecao>
 </section>
}
