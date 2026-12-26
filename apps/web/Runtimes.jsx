import React,{useState} from 'react'
import {Field,Form,Marcas} from './campos.jsx'
import {Dados,Tabela} from './Pecas.jsx'
import {Colecao,Consulta,EscolhaDe,Item,Operacao,Resultado,dataHora} from './Colecao.jsx'
const base64=async f=>btoa(Array.from(new Uint8Array(await f.arrayBuffer()),x=>String.fromCharCode(x)).join(''))
export default function Runtimes({data,send}){
 const [check,show]=useState(null),L=data.limits
 return <section><h2>Runtimes e formatos</h2>
  <p>Mostra em quais linguagens a fábrica sabe compilar e testar, e confere arquivos. Tudo roda em um executor isolado, sem rede e sem segredos. Perfil {data.role} · limites de cada execução abaixo.</p>
  <Dados itens={[['Processador',L.cpus],['Memória',L.memory],['Processos',L.pids],['Disco',L.disk],['Tempo',L.seconds+' s']]}/>
  <Operacao titulo="Validar arquivo" op="validate" principal><Form op="validate" send={send} title="Validar formato" prepara={async(f,d)=>({file:undefined,format:f.format,encoding:f.encoding,data:await base64(d.get('file'))})} depois={show}>
   <Field name="file" label="Arquivo até 64 KiB" type="file"/><Field name="format" label="Formato" options={['XML','TXT','CSV','JSON','YAML']} value="XML"/><Field name="encoding" label="Codificação" options={['utf-8','latin-1','utf-16']} value="utf-8" ajuda="Na dúvida, use utf-8."/></Form></Operacao>
  {check&&<Resultado titulo={(check.ok?'Válido':'Inválido')+(typeof check.detail==='string'?' · '+check.detail:'')} r={typeof check.detail==='string'?{}:check.detail} fechar={()=>show(null)}>{typeof check.detail==='string'&&<p>{check.ok?'O arquivo segue as regras do formato.':'Corrija o arquivo e valide de novo.'}</p>}</Resultado>}
  {data.role==='Engenharia'&&<Operacao titulo="Declarar runtime do projeto" op="declare"><Form op="declare" send={send} title="Declarar runtime" prepara={(f,d)=>({runtime:f.runtime,version:f.version,lock:f.lock||'',commands:d.getAll('cmd')})}>
   <Field name="runtime" label="Runtime" options={Object.keys(data.runtimes)}/><Field name="version" label="Versão"/><Field name="lock" label="Impressão do arquivo de travas (SHA-256)" optional ajuda="Garante que as dependências são sempre as mesmas."/>
   <Marcas name="cmd" label="Comandos" options={[{id:'build',name:'Compilar'},{id:'lint',name:'Conferir estilo'},{id:'test',name:'Testar'},{id:'run',name:'Executar'}]}/></Form></Operacao>}
  {['Engenharia','QA'].includes(data.role)&&<Operacao titulo="Importar relatório de execução" op="report"><Form op="report" send={send} title="Importar relatório" prepara={async(f,d)=>({file:undefined,report:JSON.parse(await d.get('file').text())})}><Field name="file" label="Relatório do executor isolado (JSON)" type="file" accept=".json"/></Form></Operacao>}
  <Colecao de="reports" nome={['execução','execuções']} titulo="Execuções" ordem="recentes" vazio={['Nenhum relatório importado','Importe o relatório gerado pelo executor isolado.']}>{r=>
   <Item key={r.id} titulo={`passou ${r.counts.passou} · falhou ${r.counts.falhou} · bloqueado ${r.counts.bloqueado}`} linhas={[r.at&&dataHora(r.at)]} tecnico={{SHA:r.sha}} rotulo="Ver casos" detalhe={()=><ol>{r.cases.map((c,i)=><li key={i}>{c.status} · {c.runtime} {c.step||''} {c.example}{c.duration!==undefined&&' · '+c.duration+' s'}</li>)}</ol>}>
    <Operacao titulo="Encaminhar a um agente" op="assign"><Form op="assign" send={send} title="Encaminhar relatório" extra={{report:r.id}}><EscolhaDe name="agent" label="Agente especializado" de="agents"/></Form></Operacao></Item>}</Colecao>
  <Colecao de="assignments" nome={['encaminhamento','encaminhamentos']} titulo="Encaminhamentos" ordem="recentes" vazio={['Nenhum encaminhamento','Um relatório pode ser entregue a um agente especializado.']}>{x=><Item key={x.id} titulo={'Relatório encaminhado a '+x.name} linhas={[x.note]}/>}</Colecao>
  <Colecao de="declarations" nome={['declaração','declarações']} titulo="Runtimes do projeto" ordem="recentes" vazio={['Nenhum runtime declarado','A Engenharia declara o que o projeto usa.']}>{d=><Item key={d.id} titulo={d.runtime+' '+d.version} linhas={['Comandos: '+(d.commands.join(', ')||'nenhum')]} tecnico={{Cache:d.cache}}/>}</Colecao>
  <h3>Registro de runtimes</h3>
  <Tabela titulo="Registro de runtimes" colunas={['Runtime','Imagem','Situação','Versão','Comandos aprovados','Licença']} linhas={Object.entries(data.runtimes).map(([k,r])=>[k,r.reference,r.image?(r.installed?'Instalado e verificado':'Sem relatório'):'Não instalado · bloqueado',r.version||'—',Object.keys(r.commands).join(', '),r.license])}/>
  {Object.entries(data.runtimes).filter(([,r])=>r.note).map(([k,r])=><p key={k}>{k} · {r.note}</p>)}
  <Consulta titulo="Regras de cada formato"><Dados itens={Object.entries(data.formats).map(([k,f])=>[k,f.rule])}/></Consulta>
 </section>
}
