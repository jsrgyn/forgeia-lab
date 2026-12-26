import React from 'react'
import Elo from './Elo.jsx'
import {Field,Form} from './campos.jsx'
import {Colecao,Item,Operacao} from './Colecao.jsx'
const TODAS=t=>({id:'*',name:t})
export default function Acessos({data,send}){
  const {people,profiles,accounts,actions}=data,name=k=>people.find(p=>p.id===k)?.name||profiles.find(p=>p.id===k)?.name||k
  return <section>
    <h2>Pessoas e acesso · {accounts[0].project}</h2>
    <p>Cadastro, perfis e suspensão ficam em <Elo para="/cadastros/usuarios">Usuários</Elo>. Aqui você confere o que cada pessoa pode fazer e cria exceções para esta fábrica.</p>
    <Colecao de="accounts" chave="person" nome={['pessoa','pessoas']} titulo="Acesso de cada pessoa" filtros={{sector:'Setor'}}>{r=>
      <Item key={r.person} titulo={r.name} selo={r.blocked?'Bloqueado nesta fábrica':'Com acesso'} linhas={['Perfis: '+(r.profiles.join(', ')||'sem perfil'),'Pode: '+(r.effective.join(', ')||'nada')]}/>}</Colecao>
    <h3>Regras adicionais</h3>
    <p>Negar vale mais do que o que os perfis permitem. O acesso do administrador não é limitado por regra.</p>
    <Operacao titulo="Nova regra" op="rule" principal><Form op="rule" title="Salvar regra" send={send} confirm="A regra vale agora para todas as telas desta fábrica.">
      <Field label="Pessoa ou perfil" name="subject" options={[...people,...profiles]}/><Field label="Ação" name="action" options={actions.filter(x=>x!=='Acesso')}/>
      <Field label="Unidade" name="unit" options={[TODAS('Todas'),'Unidade padrão']} value="*"/><Field label="Setor" name="sector" options={[TODAS('Todos'),...new Set(accounts.map(x=>x.sector))]} value="*"/>
      <Field label="Classificação" name="classification" options={[TODAS('Todas'),'Interna','Restrita']} value="*"/><Field label="Efeito" name="effect" options={['Negar','Permitir']}/></Form></Operacao>
    <Colecao de="rules" nome={['regra','regras']} ordem="recentes" vazio={['Sem regras adicionais','Vale só o que os perfis permitem.']}>{(r)=>
      <Item key={[r.subject,r.action,r.unit,r.sector,r.classification].join()} titulo={name(r.subject)+' · '+r.action} selo={r.allowed?'Permitir':'Negar'} linhas={[`Unidade: ${r.unit==='*'?'todas':r.unit} · setor: ${r.sector==='*'?'todos':r.sector} · classificação: ${r.classification==='*'?'todas':r.classification}`]}/>}</Colecao>
  </section>
}
