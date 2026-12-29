import React,{useState} from 'react'
import {Botao} from './componentes/base.jsx'
import {Field,Form} from './campos.jsx'
import {Ato,Colecao,Item,Operacao,Resultado,baixar} from './Colecao.jsx'
const ler=f=>new Promise((ok,no)=>{const r=new FileReader();r.onload=()=>ok(r.result.split(',')[1]);r.onerror=()=>no(Error('Não foi possível ler o arquivo.'));r.readAsDataURL(f)})
export default function Interop({data,send}){
  const [pack,set]=useState()
  return <section>
    <h2>Interoperabilidade</h2>
    <p>Leva um kit com sua persona de um ambiente para outro, em pacote assinado. Contrato {data.contract}. Conectores externos ficam na Central de APIs e na Central MCP.</p>
    {data.env==='staging'&&<Operacao titulo="Importar pacote" op="import" principal sobre="Antes, habilite Personas e kits e cadastre a área. O kit chega para revisão: ativar exige aprovação.">
      <Form op="import" send={send} title="Validar e importar" prepara={async(f,d)=>{const x=d.get('file');if(x.size>2000000)throw Error('O arquivo passa de 2 MB.');return {file:undefined,archive:await ler(x),binding:'staging-local'}}} depois={set}>
      <Field name="file" label="Pacote ZIP" type="file" accept=".zip"/></Form></Operacao>}
    {pack&&<Resultado titulo={pack.archive?'Pacote pronto':'Pacote importado para revisão'} r={{impressao_digital:pack.fingerprint}} fechar={()=>set()}>
      {pack.archive&&<Botao type="button" className="principal" onClick={()=>baixar(pack.archive,'kit.zip',true,'application/zip')}>Baixar pacote assinado</Botao>}</Resultado>}
    <Colecao de="packages" nome={['kit','kits']} titulo="Kits disponíveis" vazio={['Nenhum kit disponível','Os kits instalados aparecem aqui para exportação.']}>{k=>
      <Item key={k.id} titulo={k.name} selo={'Versão '+k.version} linhas={['Licença '+k.license+' · compatível com '+k.compatible]} rotulo="Ver dependências" detalhe={()=><ul>{k.dependencies.map(x=><li key={x}>{x}</li>)}</ul>}
       acoes={data.env==='simulation'&&k.personas.map(p=><Ato key={p.id} op="export" args={{kit:k.id,persona:p.id}} depois={set} nome="Exportar">{`Exportar ${k.name} com ${p.name}`}</Ato>)}/>}</Colecao>
  </section>
}
