import React from 'react'
import Elo from './Elo.jsx'
import {Field,Form} from './campos.jsx'

export default function Acessos({data,send}){
  const {people,profiles,accounts,actions,rules}=data,name=k=>people.find(p=>p.id===k)?.name||profiles.find(p=>p.id===k)?.name||k
  return <>
    <h2>Pessoas e acesso · {accounts[0].project}</h2>
    <p>Cadastro, perfis e suspensão ficam em <Elo para="/cadastros/usuarios">Usuários</Elo>. Aqui você confere o acesso efetivo e cria exceções para esta fábrica.</p>
    <ul>{accounts.map(r=><li key={r.person}>{r.name} · {r.profiles.join(', ')||'Sem perfil'}{r.blocked?' · Bloqueado nesta fábrica':''} · Acesso efetivo — {r.effective.join(', ')||'Nenhum'}</li>)}</ul>
    <h3>Regras adicionais</h3>
    <p>Uma negação prevalece sobre o que os perfis permitem. O acesso do administrador não é limitado por regra.</p>
    <Form op="rule" title="Salvar regra" send={send} confirm>
      <Field label="Pessoa ou perfil" name="subject" options={[...people,...profiles]}/>
      <Field label="Ação" name="action" options={actions.filter(x=>x!=='Acesso')}/>
      <Field label="Unidade" name="unit" options={['*','Unidade padrão']}/>
      <Field label="Setor" name="sector" options={['*',...new Set(accounts.map(x=>x.sector))]}/>
      <Field label="Classificação" name="classification" options={['*','Interna','Restrita']}/>
      <Field label="Efeito" name="effect" options={['Negar','Permitir']}/>
    </Form>
    {rules.length?rules.map((r,i)=><p key={i}>{[name(r.subject),r.action,r.unit,r.sector,r.classification,r.allowed?'Permitir':'Negar'].join(' · ')}</p>):'Sem regras adicionais.'}
  </>
}
