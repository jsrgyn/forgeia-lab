import React,{useState} from 'react'
import {Field,Form} from './campos.jsx'
import {Ato,Colecao,EscolhaDe,Item,Operacao,Resultado} from './Colecao.jsx'
const SN=[{id:'false',name:'Não'},{id:'true',name:'Sim'}]
export default function Models({data,send,trial}){
 const [r,show]=useState(null),nome=x=>({id:x.id,name:x.name+' · '+x.status})
 return <section>
  <h2>IA · Modelos e perfis</h2>
  <p>Um perfil diz qual modelo atende cada tipo de trabalho, com seus limites e custo. Só perfil validado deve ir para o trabalho.</p>
  <Operacao titulo="Cadastrar perfil" op="create" principal><Form op="create" title="Cadastrar perfil" send={send}>
    <Field label="Perfil" name="profile" options={data.profiles} ajuda="O tipo de trabalho que o modelo vai fazer."/><EscolhaDe label="Conexão" name="connection" de="sources"/>
    <Field label="Nome do modelo" name="model"/><Field label="Revisão" name="revision" ajuda="A versão exata, para repetir o resultado."/><Field label="Parâmetros" name="parameters" ajuda="Tamanho do modelo. Por exemplo: 7B."/>
    <Field label="Contexto" name="context" type="number" ajuda="Quanto texto ele lê de uma vez, em tokens (pedaços de palavra)."/><Field label="Saída" name="output" type="number" ajuda="Quanto texto ele escreve de uma vez, em tokens."/>
    <Field name="tools" label="Usa ferramentas" options={SN} value="false"/><Field name="structured" label="Responde em formato fixo" options={SN} value="false"/><Field name="embeddings" label="Gera embeddings" options={SN} value="false" ajuda="Embeddings são números que permitem buscar por significado."/>
    <Field label="Unidade com moeda" name="unit" ajuda="Por exemplo: BRL por milhão de tokens."/><Field label="Preço" name="price" optional ajuda="Deixe vazio se não souber."/><Field label="Data do preço" name="pricing" type="date"/>
    <Field label="Política de dados" name="policy" options={[{id:'Somente local',name:'Somente local'},{id:'Sintéticos',name:'Só dados inventados'}]}/><Field label="Variante" name="variant" options={['A','B']} value="A"/>
  </Form></Operacao>
  <Colecao de="records" nome={['perfil','perfis']} titulo="Perfis cadastrados" ordem="recentes" filtros={{status:'Situação'}} vazio={['Sem perfis cadastrados','Cadastre uma conexão e depois o primeiro perfil.']}>{x=>
   <Item key={x.id} titulo={x.name} selo={x.status} linhas={[`Contexto ${x.context} · saída ${x.output} · ${x.policy}`,`${x.price??'Custo desconhecido'} ${x.unit} · preço de ${x.pricing}`,'Capacidades testadas: '+(x.verified.join(', ')||'nenhuma')]} tecnico={{Revisão:x.revision,Parâmetros:x.parameters}}
    acoes={<Ato op="validate" args={{id:x.id}} depois={show} confirma="Faz um teste curto no modelo local e registra o que ele conseguiu fazer.">Validar com teste local real</Ato>}/>}</Colecao>
  {trial&&<Operacao titulo="Comparar perfis" op="compare" sobre="Compara dois perfis com perguntas inventadas. Não substitui a validação."><Form op="compare" send={send} title="Comparar perfis" depois={show}>
    <EscolhaDe label="Primeiro perfil" name="id" de="records" opcao={nome}/><EscolhaDe label="Segundo perfil" name="other" de="records" opcao={nome}/></Form></Operacao>}
  <Resultado titulo="Resultado do teste" r={r} fechar={()=>show(null)}/>
  {data.candidates.length>0&&<details><summary>Modelos que a plataforma recomenda avaliar</summary><ul>{data.candidates.map(x=><li key={x}>{x}</li>)}</ul></details>}
 </section>
}
