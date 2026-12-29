import React from 'react'
import {Botao} from './componentes/base.jsx'
import {AreaKit} from './AreaKit.jsx'
import {Field,Form} from './campos.jsx'
import {Dados,Detalhes} from './Pecas.jsx'
import {Colecao,Item,Operacao,baixar} from './Colecao.jsx'
export default function DataKit({data,send}){
  return <AreaKit title="Kit de Dados" data={data}>
    <Operacao titulo="Gerar e analisar dados" op="analyze" principal sobre="Cria um conjunto inventado com dois grupos, A e B, procura valores fora do comum e compara as médias.">
     <Form op="analyze" send={send} title="Gerar e analisar" prepara={f=>({...f,n:+f.n,seed:+f.seed})}>
      <Field name="alias" label="Banco de leitura" value="dados73" ajuda="O nome de uso que está em Bancos de dados."/><Field name="seed" label="Semente" type="number" min="0" max="999999" value="42" ajuda="O mesmo número repete os mesmos dados."/>
      <Field name="n" label="Quantidade de linhas" type="number" min="100" max="500" value="120"/><Field name="distribution" label="Distribuição" options={['Uniforme','Normal']} value="Uniforme" ajuda="Como os valores se espalham."/></Form></Operacao>
    <Colecao de="reports" nome={['análise','análises']} titulo="Análises" ordem="recentes" vazio={['Nenhuma análise','Gere o primeiro conjunto de dados.']}>{r=>
      <Item key={r.id} titulo={`Semente ${r.seed} · ${r.distribution}`} linhas={[`Origem com ${r.quality.total} linhas, ${r.quality.nulls} nula e ${r.quality.duplicates} duplicada`,...['A','B'].map(g=>`Média do grupo ${g} sem valores fora do comum: ${r.metrics['Média '+g+' sem anomalias']}`)]}
        acoes={<Botao type="button" onClick={()=>baixar(JSON.stringify(r,null,2),'relatorio.json',false,'application/json')}>Baixar relatório rastreável</Botao>} rotulo="Ver análise" detalhe={()=><>
        <p>Valores fora do comum: {r.anomalies.join(', ')||'nenhum'}. São os que se afastam mais de seis desvios absolutos medianos.</p>
        <Dados itens={Object.entries(r.metrics)}/>
        <p>Teste bilateral com 999 permutações da diferença de médias. Ao nível de 5%, {r.metrics['Valor p bilateral']<=0.05?'há':'não há'} diferença entre os grupos. O resultado vale só para estes dados.</p>
        <Detalhes titulo="De onde vieram os números" itens={{Conjunto:r.dataset,Consulta:r.id,Banco:r.origin.alias,SQL:r.origin.sql}}/></>}/>}</Colecao>
  </AreaKit>
}
