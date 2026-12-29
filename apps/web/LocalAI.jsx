import React from 'react'
import {Dados,Tabela} from './Pecas.jsx'
import {Colecao,Item} from './Colecao.jsx'
const milhar=v=>Number(v).toLocaleString('pt-BR'),dia=v=>v.split('-').reverse().join('/')
// Situação e guia. O cadastro é a conexão, na primeira aba: um modelo deste Mac segue o mesmo caminho dos outros.
export default function LocalAI({data}){
 const s=data.sugestoes
 return <section>
  <h2>Modelos locais</h2>
  <p>Modelos que rodam neste Mac, sem cobrança e sem enviar dado para fora. {data.trial?'Na simulação eles não respondem: use a homologação.':'Instale um servidor de modelos, abra-o e cadastre a conexão na aba Conexões.'}</p>
  <Dados itens={[['Memória deste Mac',data.memoria||'não informada. Use sh lab32 up'],['Regra para caber','o modelo aberto pede cerca de 20% além do arquivo. Até metade da memória, cabe; até 70%, aperta']]}/>
  <Colecao de="servidores" nome={['servidor','servidores']} titulo="Servidores cadastrados" vazio={['Nenhum servidor cadastrado','Siga o guia abaixo e cadastre a conexão na aba Conexões.']}>{r=><Item key={r.id} titulo={r.titulo} selo={r.situacao} linhas={[r.onde,`Versão: ${r.versao}`,r.em?`Conferido em ${r.em}`:'Ainda não conferido. Use Conferir conexão, na aba Conexões']}>
   {r.modelos.length>0?<Tabela titulo={`Modelos instalados em ${r.titulo}`} colunas={['Modelo','Tamanho','Contexto','O que faz','Licença','Memória','Uso']} linhas={r.modelos.map(m=>[m.id,m.tamanho,m.contexto?milhar(m.contexto)+' tokens':'não informado',m.capacidades.join(', ')||'não informado',m.licenca,m.cabe.texto,m.liberado?'Liberado':'Não liberado'])}/>:<p>Nenhum modelo informado.</p>}</Item>}</Colecao>
  <h3>Como instalar</h3>
  <p>A plataforma não instala programa nem baixa modelo. Escolha um dos três.</p>
  {data.guias.map(g=><details key={g.id}><summary>{g.nome}</summary><p>{g.exige}</p><ol>{g.instalar.map(p=><li key={p}>{p}</li>)}</ol>
   <Dados itens={[['Baixar um modelo',g.baixar],['Conferir se está no ar',g.conferir],['Desligar',g.desligar],['Espaço',g.ocupa],['Porta',g.porta]]}/><p><strong>Atenção:</strong> {g.atencao}</p>
   <p>Conferido em {dia(g.em)}: {g.paginas.map((p,i)=><React.Fragment key={p}>{i>0&&', '}<a href={p} target="_blank" rel="noreferrer noopener">{p.replace('https://','')}</a></React.Fragment>)}</p></details>)}
  <h3>Sugestões para {s.memoria} GB de memória</h3>
  <Tabela titulo="Modelos sugeridos por tarefa" colunas={['Tarefa','Modelo','Tamanho','Contexto','Licença','Neste Mac','Fonte']} linhas={s.modelos.map(m=>[m.tarefa,m.modelo,`${milhar(m.tamanho)} GB`,milhar(m.contexto)+' tokens',m.licenca,m.cabe.texto,<a href={m.fonte} target="_blank" rel="noreferrer noopener">{m.fonte.replace('https://','')}</a>])}/>
  <p>Tamanho e licença lidos na página do Ollama em {dia(s.conferido)}. Nenhum destes modelos foi testado aqui: confira a resposta em Testar modelo.</p>
  {data.antigos.length>0&&<details><summary>Cadastros antigos</summary><p>Ficam só para consulta. Cadastre a conexão para voltar a usar.</p><ul>{data.antigos.map(a=><li key={a.id}>{a.modelo} · {a.servidor} · licença {a.licenca} · {a.origem}</li>)}</ul></details>}
 </section>
}
