import React from 'react'
import {AreaKit,reais} from './AreaKit.jsx'
import {Field,Form} from './campos.jsx'
import {Dados,Tabela} from './Pecas.jsx'
import {Ato,Colecao,Consulta,Item,Operacao,baixar} from './Colecao.jsx'
const CAMPOS={revenue:'Receita',cost:'Custos',expense:'Despesas',budget:'Orçamento de receita',unit:'Custo unitário',income:'Entradas mensais',outflow:'Saídas mensais'}
const valor=v=>typeof v==='number'?reais(v):v
export default function FinanceKit({data,send}){
  return <AreaKit title="Kit de Finanças" data={data}>
    <p>{data.label}</p>
    <Operacao titulo="Calcular fechamento" op="close" principal sobre="O cenário começa com capital de R$ 5.000,00, R$ 2.000,00 a receber em janeiro de 2027 e nenhuma dívida.">
     <Form op="close" send={send} title="Calcular fechamento" prepara={f=>({...f,...Object.fromEntries(Object.keys(CAMPOS).map(k=>[k,Math.round(+f[k]*100)]))})}>
      {Object.entries(CAMPOS).map(([k,l])=><Field key={k} name={k} label={l+' (R$)'} type="number" min={k==='revenue'?2000:k==='unit'?0.01:0} max="1000000" step=".01" value={data.defaults[k]/100}/>)}
      <Field name="tone" label="Tom de cobrança" options={['Cordial','Direto']} value="Cordial"/></Form></Operacao>
    <Colecao de="reports" nome={['fechamento','fechamentos']} titulo="Fechamentos" ordem="recentes" vazio={['Nenhum fechamento','Informe os valores do mês e calcule o primeiro.']}>{item=>{const r=item.report
      return <Item key={item.id} titulo="Resultado, fluxo de caixa e balanço" selo={`${item.checked} fórmulas conferidas`} linhas={[item.label,'Banco menos livro: '+reais(r.reconciliation.delta)]} rotulo="Ver fechamento" acoes={<Ato op="files" args={{id:item.id}} depois={f=>baixar(f.content,'financas.xlsx')}>Baixar planilha</Ato>} detalhe={()=><>
        {['financial-statements','variance-analysis'].map(k=><Dados key={k} itens={Object.entries(r[k]).map(([n,v])=>[n,valor(v)])}/>)}
        <Tabela titulo="Diferenças do extrato" colunas={['Lançamento','Livro','Banco']} linhas={r.reconciliation.differences.map(x=>[x.id,reais(x.ledger),reais(x.bank)])}/>
        <h5>Projeção de caixa, com o valor pendente recebido no primeiro mês</h5><Dados itens={Object.entries(r['cash-flow-snapshot']).map(([d,v])=>[d+' dias',reais(v)])}/>
        <h5>Cobrança simulada · tom {r['invoice-chase'].tone}</h5><ol>{r['invoice-chase'].steps.map(s=><li key={s.day}>{s.day} · {s.text}</li>)}</ol>
        <Tabela titulo="Cenários de preço" colunas={['Plano','Quantidade','Margem alvo','Preço','Lucro']} linhas={r.pricing.plans.map(p=>[p.plan,p.quantity,p.margin+'%',reais(p.price),reais(p.profit)])}/></>}/>}}</Colecao>
    <Consulta titulo="Extrato usado, em centavos"><pre tabIndex={0}>{data.statement}</pre></Consulta>
  </AreaKit>
}
