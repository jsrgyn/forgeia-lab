import React,{useState} from 'react'
import {Field,Form} from './campos.jsx'
import {avisar} from './Dialogo.jsx'
import {Ato,Colecao,Item,Operacao} from './Colecao.jsx'
// Destino e chave de uma conexão. A chave vai uma vez, o campo é limpo e a tela só volta a mostrar os quatro últimos caracteres.
function Destino({r,data,send}){
 const fixo=data.conhecidos[r.provider],[onde,mudar]=useState(r.destino?.nome==='mac'?'mac':'internet'),mac=!fixo&&onde==='mac'
 return <Operacao titulo={r.credencial?'Trocar a chave':'Destino e chave'} op="chave"><Form op="chave" title="Guardar" send={send} extra={{id:r.id}} limpa confirm={r.credencial?.situacao==='Credencial guardada'?'A chave anterior deixa de valer no próximo pedido.':false}>
  {fixo?<p>Destino: <strong>{fixo}</strong>, por HTTPS. Só este endereço é liberado para esta conexão.</p>:<Field name="onde" label="Onde está o servidor" options={[{id:'internet',name:'Endereço na internet'},{id:'mac',name:'Este Mac'}]} value={onde} mudar={v=>v&&mudar(v)}/>}
  {!fixo&&!mac&&<><Field name="nome" label="Nome do servidor" placeholder="api.exemplo.com.br" value={r.destino?.nome&&r.destino.nome!=='mac'?r.destino.nome:''} ajuda="Só o nome público, sem https:// e sem endereço por número."/>
   <Field name="porta" label="Porta" type="number" min="443" max="65535" value="443"/><Field name="base" label="Caminho base" value="/v1" ajuda="Como o servidor documenta. O mais comum é /v1."/></>}
  {mac&&<Field name="servidor" label="Servidor de modelos" options={data.mac} ajuda="O programa precisa estar aberto neste Mac."/>}
  <Field name="valor" label="Chave" type="password" autoComplete="new-password" spellCheck={false} minLength={8} optional={mac} ajuda={mac?'Deixe vazio se o servidor não pede chave.':'Vai cifrada para o cofre e nunca mais aparece. Não cole a chave em nenhum outro lugar.'}/>
 </Form></Operacao>
}
function guardada(r){
 const k=r.credencial
 return !r.destino?'Sem destino: nenhum pedido sai por esta conexão':[`Destino: ${r.onde}`,k?`${k.situacao}${k.final?` · termina em ${k.final}`:''} · cadastrada em ${k.em}${k.usada?` · usada em ${k.usada}`:''}`:'sem chave'].join(' · ')
}
export default function Connections({data,send,trial}){
 const [provider,pick]=useState(data.providers[0]),pessoal=data.personal.includes(provider)
 return <section>
  <h2>IA · Conexões · {data.scope}</h2>
  <p>{trial?'Somente simulação: nenhum provedor é chamado e nada é cobrado. Cadastrar uma conexão não autoriza tarefas.':`Quem responde agora: ${data.engine.name}. Uma conexão só envia pedido ao destino cadastrado nela, com fornecedor aprovado em Segurança e privacidade.`}</p>
  {!trial&&data.saida&&<p role="status">{data.saida}</p>}
  <Operacao titulo="Cadastrar conexão" op="create" principal>
   <Form op="create" title="Configurar" send={send}>
    <Field name="provider" label="Provedor" options={[...data.providers,...data.personal]} value={provider} mudar={v=>v&&pick(v)} ajuda={pessoal?'Entre pelo aplicativo oficial, com seu próprio login. Aqui fica só um apelido: nunca envie senha, token ou arquivo.':trial?'A credencial fica no cofre local. Aqui aparece só a referência.':'Depois de cadastrar, abra a conexão e use Destino e chave.'}/>
    <Field name="account" label="Apelido" value="conta-lab"/>
    <Field name="model" label={trial?'Modelo simulado':'Modelo'} value={trial?'modelo-lab':''} ajuda="O nome do modelo como o provedor escreve."/>
    <Field name="region" label="Região" value="local"/><Field name="quota" label="Cota de testes" type="number" min="1" value="10"/><Field name="expires" label="Válida até" type="date"/>
   </Form></Operacao>
  <Colecao de="records" nome={['conexão','conexões']} titulo="Conexões" ordem="recentes" filtros={{provider:'Provedor',status:'Situação'}} vazio={['Sem conexões','Cadastre a primeira para os modelos terem de onde responder.']}>{r=>
   <Item key={r.id} titulo={`${r.provider} · ${r.account}`} selo={r.status} linhas={[`${r.provider} · ${r.account} · ${r.status} · ${r.real}`,`${r.product} · modelo ${r.model} · ${r.used} de ${r.quota} testes · vale até ${r.expires}`,...(trial||!r.ref?[]:[guardada(r),r.last])].filter(Boolean)} tecnico={{Referência:r.ref,Execução:r.runtime,Escopo:r.scope,Região:r.region,'Último teste':r.last}} acoes={<>
     {r.ref&&trial&&<Ato op="rotate" args={{id:r.id}} confirma="A credencial guardada é trocada e a conexão precisa de novo teste.">Rotacionar</Ato>}
     {!trial&&r.destino&&r.status!=='Revogado'&&<Ato op="conferir" args={{id:r.id}} confirma={`A plataforma pede a lista de modelos a ${r.onde}. O pedido não leva conteúdo seu.`} depois={x=>avisar(x.texto)}>Conferir conexão</Ato>}
     {r.credencial?.situacao==='Credencial guardada'&&<Ato op="revogar_chave" args={{id:r.id}} perigo confirma="O valor cifrado é apagado. A conexão fica sem chave até você cadastrar outra.">Revogar a chave</Ato>}
     {r.status!=='Revogado'&&<Ato op="revoke" args={{id:r.id}} perigo confirma={`${r.provider} · ${r.account} deixa de responder para esta fábrica.`}>Revogar</Ato>}</>}>
    {r.ref&&trial&&<Operacao titulo="Testar simulação" op="test"><Form op="test" title="Testar simulação" send={send} extra={{id:r.id}}><Field name="case" label="Resposta simulada" options={[{id:'200',name:'Funciona'},{id:'401',name:'Credencial inválida'},{id:'403',name:'Sem permissão'},{id:'429',name:'Limite atingido'},{id:'timeout',name:'Demora demais'}]} value="200"/></Form></Operacao>}
    {r.ref&&!trial&&<Destino r={r} data={data} send={send}/>}
   </Item>}</Colecao>
 </section>
}
