import React from 'react'
import {Ato,Colecao,Consulta,Item,Leitura} from './Colecao.jsx'
export default function Software({data}){
 return <section>
  <h2>Fábrica de Software</h2>
  <p>Acompanha o caminho de uma mudança, do pedido à volta segura. Etapas: {data.steps.map(n=>n.queue).join(' → ')}.</p>
  <Ato op="install" confirma="Cria no Designer um processo de simulação com estas etapas, para você editar.">Criar simulação no Designer</Ato>
  <Colecao de="cards" chave="code" nome={['demanda','demandas']} titulo="Demandas atuais" ordem="recentes" filtros={{state:'Situação'}} vazio={['Nenhuma demanda','As demandas da fábrica aparecem aqui.']}>{r=>
   <Item key={r.code} titulo={r.code+' · '+r.state} selo={'Versão '+r.version} linhas={[r.criteria,r.reason,'Depende de: '+(r.deps.join(', ')||'nenhuma')]} tecnico={{Impressão:r.hash}}/>}</Colecao>
  <Colecao de="records" chave="run" nome={['ensaio','ensaios']} titulo="Janela e suporte" ordem="recentes" vazio={['Sem evidências verificadas','Os ensaios de publicação com volta segura aparecem aqui.']}>{r=>
   <Item key={r.run} titulo={Object.keys(r.manifest.demandas).join(', ')+' · retorno concluído'} linhas={['Janela: '+r.auth.janela,`Revisão ${r.review.pessoa} · QA ${r.qa.pessoa} · autorização simulada ${r.auth.pessoa}`,r.incident+' · correção '+r.hotfix,'Retorno ao pacote '+r.rollback]} tecnico={{Execução:r.run,Base:r.manifest.base,Mudança:r.patch,Versão:r.manifest.sha,Pacote:r.digest,Prova:r.qa.prova}}>
    <Consulta titulo="Regras, migrações e manual"><p>Regras conferidas: {r.rules.join(' · ')}</p><h5>Migrações</h5><Leitura r={r.migration}/><p>Mantenha a leitura anterior até concluir o preenchimento.</p><pre tabIndex={0}>{r.manual}</pre><p>Aguardando conciliação: {r.branches.join(', ')||'nada'}</p></Consulta></Item>}</Colecao>
 </section>
}
