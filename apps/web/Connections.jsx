import React,{useContext,useEffect,useRef,useState} from 'react'
import {Field,Form,Marca,Marcas} from './campos.jsx'
import {avisar} from './Dialogo.jsx'
import {Ato,Colecao,Item,Operacao,Tela} from './Colecao.jsx'
import {Campo,Procura,Tabela} from './Pecas.jsx'
import {chama} from './chamada.js'
import {idle,lost} from './api.js'
import {Botao} from './componentes/base.jsx'
const SENHA={type:'password',autoComplete:'new-password',spellCheck:false,minLength:8}
const ANO=()=>{const d=new Date();d.setFullYear(d.getFullYear()+1);return d.toISOString().slice(0,10)}
const numero=v=>Number(v).toLocaleString('pt-BR',{maximumFractionDigits:4}),dia=v=>v?v.split('-').reverse().join('/'):''
// Cada provedor segue o padrão ou tem regra própria: a tela mostra item a item, com a página lida e o que ninguém confirmou.
function Ficha({f}){
 const [todas,ver]=useState(false),regras=todas?f.regras:f.regras.filter(r=>r.regra==='regra própria')
 return <div className="ficha-provedor">
  <h4>O que {f.nome} faz com os dados</h4>
  {f.midia?.length>0&&<><p><strong>Imagem, vídeo e áudio:</strong></p><ul>{f.midia.map(x=><li key={x}>{x}</li>)}</ul></>}
  <p><strong>Treino:</strong> {f.dados.treino}.</p><p><strong>Guarda:</strong> {f.dados.guarda}.</p>
  {f.termos&&<p>Termos: <a href={f.termos} target="_blank" rel="noreferrer noopener">{f.termos}</a></p>}
  {f.nao_confirmado.length>0&&<><p><strong>Não confirmado na documentação:</strong></p><ul>{f.nao_confirmado.map(x=><li key={x}>{x}</li>)}</ul></>}
  {f.regras.length>0&&<details><summary>Regras deste provedor</summary>{regras.length?<Tabela titulo={`Regras de ${f.nome}`} colunas={['Item','Como é','Origem']} linhas={regras.map(r=>[r.item,r.texto,r.regra])}/>:<p>Tudo segue o padrão.</p>}<Botao type="button" onClick={()=>ver(!todas)}>{todas?'Mostrar só as regras próprias':'Mostrar todas as regras'}</Botao>
   {f.conferido&&<><p>Conferido em {dia(f.conferido.em)}. Páginas lidas:</p><ul>{f.conferido.paginas.map(p=><li key={p}><a href={p} target="_blank" rel="noreferrer noopener">{p}</a></li>)}</ul></>}</details>}
 </div>
}
const Servidor=({data,onde,mudar,r})=><><Field name="onde" label="Onde está o servidor" options={[{id:'internet',name:'Endereço na internet'},{id:'mac',name:'Este Mac'}]} value={onde} mudar={v=>v&&mudar(v)}/>
 {onde==='mac'?<Field name="servidor" label="Servidor de modelos" options={data.mac} ajuda="O programa precisa estar aberto neste Mac."/>:<><Field name="nome" label="Nome do servidor" placeholder="api.exemplo.com.br" value={r?.destino?.nome&&r.destino.nome!=='mac'?r.destino.nome:''} ajuda="Só o nome público, sem https:// e sem endereço por número."/><Field name="porta" label="Porta" type="number" min="443" max="65535" value="443"/><Field name="base" label="Caminho base" value="/v1" ajuda="Como o servidor documenta. O mais comum é /v1."/></>}</>
const Chave=({mac,opcional})=><Field name="valor" label="Chave" {...SENHA} optional={mac||opcional} ajuda={mac?'Deixe vazio se o servidor não pede chave.':'Vai cifrada para o cofre e nunca mais aparece. Não cole a chave em nenhum outro lugar.'}/>
function Nova({data,send,trial}){
 const [provider,pick]=useState(data.fichas.length===1?data.fichas[0].id:''),[onde,mudar]=useState('internet'),f=data.fichas.find(x=>x.id===provider),mac=!!f?.local||!!f?.informado&&onde==='mac'
 return <Form op="create" title="Cadastrar" nome="Cadastrar conexão" send={send} prepara={(x,dados)=>({...x,alcance:dados.getAll('alcance')})} limpa depois={()=>avisar('Conexão cadastrada. Siga os passos que faltam, na lista.')}>
  <Field name="provider" label="Provedor" options={data.fichas.map(x=>({id:x.id,name:x.informado?'Outro, compatível com OpenAI':x.local?`${x.nome}, neste Mac`:x.nome}))} value={provider} mudar={pick}/>
  {f&&<Ficha key={f.id} f={f}/>}
  <Field name="account" label="Apelido" maxLength={40} ajuda="Como você reconhece esta conexão. Pode haver várias do mesmo provedor."/>
  {f?.local&&<p>O programa precisa estar aberto neste Mac, na porta {f.porta}. O guia está na aba Modelos locais.</p>}
  {f?.informado&&<Servidor {...{data,onde,mudar}}/>}
  {!trial&&f&&<Chave mac={mac} opcional/>}
  <Field name="expires" label="Válida até" type="date" value={ANO()}/>
  {!mac&&<><Field name="teto" label="Teto por mês" type="number" min="0.01" step="any" ajuda="Ao chegar nele, a plataforma para de enviar. Avisos em 50%, 80% e 100%. Confira também o limite no painel do provedor."/><Field name="moeda" label="Moeda do teto e das tarifas" options={data.moedas} value={trial?'BRL':'USD'} ajuda="Use a moeda em que o provedor publica os preços."/></>}
  {!trial&&!mac&&<Field name="classe" label="Dado mais sensível que pode sair" options={data.classes} value="Interna" ajuda="Vale para o fornecedor. Outra pessoa confere e aprova."/>}
  <Marcas name="alcance" label="Quem pode usar" options={data.alcances} ajuda="Sem marcar nada, vale para toda a fábrica."/>
 </Form>
}
function Destino({r,f,data,send}){
 const [onde,mudar]=useState(r.local?'mac':'internet'),mac=!!f.local||!!f.informado&&onde==='mac'
 return <Operacao titulo={r.credencial?'Trocar a chave':'Destino e chave'} op="chave"><Form op="chave" title="Guardar" send={send} extra={{id:r.id}} limpa confirm={r.credencial?.situacao==='Credencial guardada'?'A chave anterior deixa de valer no próximo pedido.':false}>
  {f.informado?<Servidor {...{data,onde,mudar,r}}/>:<p>Destino: <strong>{f.destino}</strong>{f.local?'':', por HTTPS'}. Só este endereço é liberado para esta conexão.</p>}
  <Chave mac={mac}/></Form></Operacao>
}
// A lista do provedor pode passar de mil modelos: a busca é no servidor.
function Liberar({r,f,data,send}){
 const t=useContext(Tela),[m,escolhe]=useState(null),[nome,nomear]=useState(''),[uso,usar]=useState('texto'),achado=m||{},oferta=data.midia.filter(x=>x.cobra[r.provider]),faz=achado.faz||[],midia=oferta.length>0&&(faz.length?true:uso==='midia'),opcoes=oferta.filter(x=>!faz.length||faz.includes(x.id)),lista=f.lista&&r.catalogo
 const procurar=q=>chama(t.session,t.area,'modelos',{id:r.id,busca:q}).then(x=>x.itens.map(i=>({...i,nome:i.nome?`${i.id} · ${i.nome}`:i.id})))
 return <Operacao titulo="Liberar modelo" op="liberar" sobre={lista?`${r.catalogo.total} modelo(s) informados pelo provedor em ${r.catalogo.em}.`:'Este provedor não informou a lista. Escreva o nome como está na documentação dele.'}>
  <Form op="liberar" title="Liberar" nome="Liberar modelo" send={send} extra={{id:r.id}} prepara={({uso:_,...x},dados)=>({...x,trabalhos:dados.getAll('trabalhos'),...Object.fromEntries(['lido','risco','imagem'].filter(k=>k in x).map(k=>[k,true]))})} limpa depois={x=>avisar(x.texto)} key={(achado.id||'')+r.modelos.length}>
   {lista?<Campo rotulo="Modelo" obrigatorio ajuda="Digite parte do nome.">{liga=><><input type="hidden" name="modelo" value={achado.id||''} data-falta={!achado.id||undefined}/><Procura liga={liga} valor={achado.id||''} nome={nome} mudar={(id,o)=>{escolhe(o||null);nomear(o?.nome||'')}} procurar={procurar}/></>}</Campo>:<Field name="modelo" label="Modelo" maxLength={120}/>}
   {achado.desliga&&<p role="status">O provedor desliga este modelo em {dia(achado.desliga)}.</p>}
   {r.local&&achado.cabe&&<p role="status">{achado.cabe.texto}</p>}
   {r.local&&<><Field name="origem" label="Origem do modelo" maxLength={200} ajuda="Página de onde ele veio."/><Field name="licenca" label="Licença" maxLength={200} value={achado.licenca||''}/><Marca name="lido" label="Conferi a origem, e a licença permite este uso"/>{achado.cabe?.situacao==='não cabe'&&<Marca name="risco" label="Aceito o risco de o Mac travar"/>}</>}
   {oferta.length>0&&!faz.length&&<Field name="uso" label="Para que serve" options={[{id:'texto',name:'Texto'},{id:'midia',name:'Imagem, vídeo ou áudio'}]} value={uso} mudar={v=>v&&usar(v)}/>}
   {midia?<><Marcas key={'midia'+achado.id} name="trabalhos" label="Tipos de trabalho" options={opcoes.map(x=>x.id)} value={faz.length?opcoes.map(x=>x.id).slice(0,1):[]}/>
    {!r.simulado&&<><Field name="preco_peca" label={`Preço, em ${r.moeda}`} type="number" step="any" min="0" optional aVista ajuda={opcoes.map(x=>`${x.id}: ${x.cobra[r.provider]}`).join(' · ')+'. Sem preço, a peça não é gerada.'}/><Field name="fonte" label="De onde veio o preço" optional aVista maxLength={200} ajuda="Página e data. Por exemplo: página de preços, 29/12/2026."/></>}</>:<>
   <Marcas name="trabalhos" label="Tipos de trabalho" options={data.trabalhos} value={['Análise']}/>
   <Field name="contexto" label="Contexto, em tokens" type="number" min="1" optional value={achado.contexto||''} ajuda={r.local?'Use o contexto com que o programa abre o modelo. Texto maior pode ser cortado sem aviso.':'Quanto texto ele lê de uma vez. Token é um pedaço de palavra.'}/><Field name="saida" label="Saída, em tokens" type="number" min="1" optional value={achado.saida||''} ajuda="Quanto texto ele escreve de uma vez."/>
   {!r.local&&!r.simulado&&<><Field name="preco_entrada" label={`Preço de entrada, em ${r.moeda} por milhão de tokens`} type="number" step="any" min="0" optional aVista value={achado.preco?.moeda===r.moeda?achado.preco.entrada:''} ajuda="Sem preço, o custo é desconhecido e o teto não deixa agentes usarem."/><Field name="preco_saida" label={`Preço de saída, em ${r.moeda} por milhão de tokens`} type="number" step="any" min="0" optional aVista value={achado.preco?.moeda===r.moeda?achado.preco.saida:''}/><Field name="preco_cache" label="Preço da entrada em cache" type="number" step="any" min="0" optional ajuda="Vazio: conta como entrada comum."/><Field name="fonte" label="De onde veio o preço" optional aVista maxLength={200} ajuda="Página e data. Por exemplo: página de preços, 29/12/2026."/></>}
   {!r.local&&f.capacidades.imagem_entrada!==false&&<Marca name="imagem" label="Este modelo entende imagem"/>}
   </>}
  </Form></Operacao>
}
function Termos({r,send}){
 const v=r.fornecedor
 if(!v||v.estado==='Aprovado')return null
 return <Operacao titulo="Conferir termos do fornecedor" sobre={`${v.nome}: até a classe ${v.classe}. Uso para treino: ${v.treina}. Guarda: ${v.guarda}.`}>
  <p>Termos: {/^https:/.test(v.termos)?<a href={v.termos} target="_blank" rel="noreferrer noopener">{v.termos}</a>:v.termos}</p><p>{v.evidencia}</p>
  {v.excecao&&<p role="status">{v.excecao}</p>}
  {v.decide?<Form op="termos" title="Registrar decisão" send={send} extra={{id:r.id}} depois={x=>avisar(x.texto)}><Field name="result" label="Decisão" options={[{id:'aprovar',name:'Aprovar'},{id:'recusar',name:'Recusar'}]}/><Field name="note" label="O que você leu e concluiu" type="longo" minLength={3} maxLength={400}/></Form>:<p>{v.estado==='Em revisão'?'Quem cadastrou não aprova. Peça a outra pessoa com a função Produto.':`Situação: ${v.estado}. Reveja em Segurança e privacidade.`}</p>}
 </Operacao>
}
function guardada(r){
 const k=r.credencial
 return !r.destino?'Sem destino: nenhum pedido sai por esta conexão':[`Destino: ${r.onde}`,k?`${k.situacao}${k.final?` · termina em ${k.final}`:''} · cadastrada em ${k.em}${k.usada?` · usada em ${k.usada}`:''}`:'sem chave'].join(' · ')
}
// Pergunta a um modelo pelo mesmo caminho dos agentes. O texto aparece em partes, e Parar encerra o pedido no provedor.
function Bancada({r}){
 const t=useContext(Tela),lista=r.modelos.filter(m=>m.trabalho!=='Embeddings'),nomes=[...new Set(lista.map(m=>m.modelo))],[v,poe]=useState(null),corta=useRef(null),vivo=useRef(true),[modelo,escolhe]=useState(nomes[0]),[teto,limita]=useState(500)
 useEffect(()=>{vivo.current=true;return ()=>{vivo.current=false;corta.current?.abort()}},[])
 const tarifa=lista.find(m=>m.modelo===(modelo||nomes[0]))?.tarifa,maximo=tarifa&&(4000/3*tarifa[0]+Number(teto||0)*tarifa[1])/1e6
 async function pergunta(a){
  const fim=corta.current=new AbortController();let texto='',resultado=null;poe({correndo:true,texto})
  try{
   const res=await fetch('/api/bancada/'+t.session.project,{method:'POST',signal:fim.signal,headers:{'Content-Type':'application/json','X-Lab':'1','X-CSRF':t.session.csrf,...idle()},body:JSON.stringify({...a,id:r.id,chave:crypto.randomUUID()})})
   if(res.status===401)lost(t.session.csrf)
   if(!res.ok){const e=await res.json().catch(()=>({}));poe({falha:typeof e.detail==='string'?e.detail:'Confira os campos do teste.'});return false}
   let resto='';const letra=new TextDecoder()
   for await(const pedaco of res.body){resto+=letra.decode(pedaco,{stream:true});const partes=resto.split('\n\n');resto=partes.pop();for(const p of partes){if(!p.startsWith('data: '))continue;const x=JSON.parse(p.slice(6));if(x.parte){texto+=x.parte;poe({correndo:true,texto})}else resultado=x}}
   poe(resultado?{texto,...resultado,texto:resultado.texto||texto}:{texto,falha:'A resposta caiu antes do fim. Confira o gasto da conexão antes de repetir.'})
  }catch{poe({texto,falha:fim.signal.aborted?'Parado. O que já tinha sido usado entra no gasto como estimado.':'Sem resposta do servidor. Confira o gasto da conexão antes de repetir.'})}
  // O gasto mudou: sem reler, a próxima ação da pessoa seria recusada por versão antiga. Ao parar, o lançamento leva um instante.
  if(fim.signal.aborted)await new Promise(ok=>setTimeout(ok,1200))
  if(vivo.current)await t.send()
  return true
 }
 if(!nomes.length)return null
 return <Operacao titulo="Testar modelo" sobre={r.ponte?'Usa a sua assinatura e entra no limite dela.':r.simulado?'Resposta ensaiada, sem custo real.':r.local?'Sem cobrança, roda no seu Mac.':'Cada teste tem custo e entra no teto desta conexão.'}>
  <Form title="Enviar pergunta" nome="Testar modelo" fazer={pergunta} prepara={x=>({...x,teto:Number(x.teto),...(x.temperatura?{temperatura:Number(x.temperatura)}:{})})}>
   <Field name="modelo" label="Modelo" options={nomes} value={nomes[0]} mudar={escolhe}/><Field name="texto" label="Pergunta" type="longo" maxLength={4000}/>
   <Field name="teto" label="Teto de saída, em tokens" type="number" min="16" max="4000" value={500} mudar={limita}/><Field name="instrucao" label="Instrução" type="longo" maxLength={2000} optional ajuda="Como o modelo deve se comportar."/><Field name="esquema" label="Formato da resposta" type="longo" maxLength={1500} optional ajuda="Esquema JSON do tipo object. Se a resposta não seguir, volta ao modelo até duas vezes."/><Field name="temperatura" label="Temperatura" type="number" min="0" max="2" step="0.1" optional ajuda="Variação da resposta. Nem todo provedor aceita."/>
  </Form>
  {!r.local&&!r.simulado&&!r.ponte&&<p>{maximo?`Custo máximo por envio: cerca de ${r.moeda} ${numero(maximo)}. Repetição ou correção de formato conta como outro envio.`:'Custo desconhecido: informe o preço do modelo.'}</p>}
  {v&&<div className="bancada" aria-busy={!!v.correndo}><h4>Resposta</h4><p role="status">{v.correndo?'O modelo está respondendo.':v.falha?[v.falha,v.fazer].filter(Boolean).join(' '):`${v.simulado?'Simulado. ':''}Pronto em ${numero(v.segundos)} s.`}</p>
   {v.texto&&<pre tabIndex={0} aria-label="Texto da resposta">{v.texto}</pre>}{v.correndo&&<Botao type="button" onClick={()=>corta.current?.abort()}>Parar</Botao>}
   {v.fim&&<><p>Entrada: {numero(v.consumo.entrada)} tokens{v.consumo.cache>0&&`, ${numero(v.consumo.cache)} em cache`} · Saída: {numero(v.consumo.saida)} tokens{v.consumo.raciocinio>0&&`, ${numero(v.consumo.raciocinio)} de raciocínio`} · {v.consumo.medido?'medido pelo provedor':'estimado'}</p>{!r.local&&<p>Custo: {v.custo}{v.economia&&` · desconto do cache: ${v.economia}`}</p>}
    {v.tentativas>1&&<p>Respondeu na tentativa {v.tentativas}.</p>}{v.correcoes>0&&<p>Formato corrigido pelo modelo em {v.correcoes} volta(s).</p>}{v.parada==='teto'&&<p>A resposta parou no teto de saída.</p>}{v.parada==='conteudo'&&<p>O provedor recusou este conteúdo pelas regras dele.</p>}{v.avisos.map(a=><p key={a}>{a}</p>)}</>}</div>}
 </Operacao>
}
// O login fica no programa oficial, no Mac da pessoa. A tela só recebe o código de uso único mostrado no terminal.
function Ponte({p,send}){
 const T=p.termos
 return <Operacao titulo="Ponte pessoal com Claude Code" sobre={p.ligada?`Ligada à sua conta · ${p.versao}`:p.de_outra?'Em uso por outra pessoa.':p.aberta?'Aberta. Falta ligar à sua conta.':'Desligada.'}>
  <p>{T.pode}</p><p>{T.nao}</p><p>Fonte: <a href={T.pagina} target="_blank" rel="noreferrer noopener">{T.pagina}</a>, lida em {dia(T.em)}.</p>
  <ul><li>Custo: {p.custo}.</li><li>Leva só texto, um pedido por vez.</li><li>Dado Pessoal ou Sensível não passa por ela.</li><li>Fechou o terminal, a ponte acabou.</li></ul>
  {p.ligada?<><p role="status">{p.trabalhos?'Atende os testes e os trabalhos que você pedir na tela.':'Atende só os testes.'}</p><Ato op="ponte_desligar" args={{}} perigo confirma="A ponte deixa de atender você. O terminal mostra um código novo." depois={x=>avisar(x.texto)}>Desligar a ponte</Ato><Bancada r={{id:'ponte',ponte:true,modelos:[{modelo:'Claude Code',trabalho:'Análise'}]}}/></>
   :p.aberta&&!p.de_outra?<Form op="ponte_ligar" title="Ligar a ponte" send={send} prepara={x=>({codigo:x.codigo,aceite:'aceite' in x,trabalhos:'trabalhos' in x})} depois={x=>avisar(x.texto)}><Field name="codigo" label="Código mostrado no terminal" maxLength={12} autoComplete="off"/><Marca name="trabalhos" label="Usar também nos trabalhos de agente que eu pedir na tela"/><Marca name="aceite" label="Li os termos, e o uso é só meu"/></Form>
   :!p.de_outra&&<><p>1. Entre na sua conta pelo próprio Claude Code. 2. No terminal, na pasta do projeto, use <code>sh lab32 ponte-ia</code>. 3. Escolha <strong>Atualizar módulo</strong> e digite aqui o código que aparecer.</p></>}
  <p><strong>Codex com ChatGPT:</strong> {T.codex} <a href={T.codex_pagina} target="_blank" rel="noreferrer noopener">Termos da OpenAI</a></p>
 </Operacao>
}
export default function Connections({data,send,trial}){
 const viva=r=>r.status!=='Revogado'&&!r.pessoal
 return <section>
  <h2>Conexões e modelos</h2>
  <p>{trial?'Somente simulação: as respostas são ensaiadas, nenhum provedor é chamado e nada é cobrado.':`Quem responde agora: ${data.engine.name}. Uma conexão só envia pedido ao destino cadastrado nela, com fornecedor aprovado, teto definido e chave conferida.`}</p>
  {!trial&&data.saida&&<p role="status">{data.saida}</p>}
  <Operacao titulo="Cadastrar conexão" op="create" principal><Nova {...{data,send,trial}}/></Operacao>
  <Colecao de="records" nome={['conexão','conexões']} titulo="Conexões" ordem="recentes" filtros={{provider:'Provedor',situacao:'Situação'}} vazio={['Sem conexões','Cadastre a primeira para os modelos terem de onde responder.']}>{r=>{const f=data.fichas.find(x=>x.id===r.provider);return <Item key={r.id} titulo={r.titulo} selo={r.situacao==='Verificada'&&r.conferida?`Verificada em ${r.conferida}`:r.situacao} linhas={[r.simulado&&'Simulado: respostas ensaiadas',r.last,r.situacao!=='Verificada'&&r.fazer,...(r.pessoal?[]:[r.impede?`Agentes não usam: ${r.impede}`:r.modelos.length?'Pronta para agentes':'Agentes não usam: libere um modelo',!trial&&guardada(r),r.local?'Sem cobrança, roda no seu Mac':r.teto?`Gasto do mês: ${r.moeda} ${numero(r.gasto)} de ${numero(r.teto)} · ${r.chamadas} chamada(s)`:'Sem teto por mês',`Quem usa: ${r.alcance_texto} · válida até ${dia(r.expires)}`])].filter(Boolean)} acoes={viva(r)&&f&&<>
     <Ato op="conferir" args={{id:r.id}} confirma={r.simulado?undefined:`A plataforma pede a lista de modelos a ${r.onde}. O pedido não leva conteúdo seu.`} depois={x=>avisar([x.texto,x.fazer].filter(Boolean).join(' '))}>{r.local||r.simulado?'Conferir conexão':'Conferir chave'}</Ato>
     {r.credencial?.situacao==='Credencial guardada'&&<Ato op="revogar_chave" args={{id:r.id}} perigo confirma="O valor cifrado é apagado. A conexão fica sem chave até você cadastrar outra.">Revogar a chave</Ato>}
     <Ato op="revoke" args={{id:r.id}} perigo confirma={`${r.titulo} deixa de responder para esta fábrica.`}>Revogar</Ato></>}>
    {viva(r)&&f&&<>
     <ol className="passos-conexao" aria-label={`Passos de ${r.account}`}>{r.passos.map(p=><li key={p.nome} data-feito={p.feito}>{p.nome}: {p.feito?'feito':'falta'}</li>)}</ol>
     {r.modelos.length>0&&<ul className="modelos-conexao">{r.modelos.map(m=><li key={m.id}><strong>{m.modelo}</strong> · {m.trabalho} · contexto {numero(m.contexto)} · saída {numero(m.saida)}<br/>{r.local?'Sem cobrança, roda no seu Mac':`${m.preco}${m.fonte?` · ${m.fonte}, em ${dia(m.desde)}`:''}`}{m.licenca&&<><br/>{m.cabe} Licença: {m.licenca}.<br/>{m.capacidades.join(' · ')}</>}{m.aviso&&<p role="status">{m.aviso}</p>}
       <span className="acoes">{f.capacidades.texto!==false&&<Ato op="provar" args={{id:r.id,modelo:m.modelo}} confirma={r.simulado?undefined:r.local?'Até três pedidos curtos ao modelo deste Mac, sem cobrança. Mostra também o que ele sabe fazer.':`Um pedido curto, de até 64 tokens de saída. ${m.preco}. O gasto entra no teto desta conexão.`} depois={x=>avisar([x.texto,x.fazer].filter(Boolean).join(' '))}>Conferir resposta</Ato>}<Ato op="retirar" args={{id:r.id,perfil:m.id}} confirma={`${m.modelo} deixa de atender ${m.trabalho}. Agentes que dependem dele passam a esperar.`}>Retirar</Ato></span></li>)}</ul>}
     <Termos r={r} send={send}/>
     {!trial&&<Destino {...{r,f,data,send}}/>}
     <Liberar {...{r,f,data,send}}/>
     {f.capacidades.texto!==false&&<Bancada r={r}/>}
     <Operacao titulo="Teto, alcance e limites" op="ajustar"><Form op="ajustar" title="Salvar" nome="Teto, alcance e limites" send={send} extra={{id:r.id}} prepara={(x,dados)=>({...x,alcance:dados.getAll('alcance')})}>
      {!r.local&&<Field name="teto" label={`Teto por mês, em ${r.moeda}`} type="number" min="0.01" step="any" value={r.teto||''}/>}<Marcas name="alcance" label="Quem pode usar" options={data.alcances} value={r.alcance.map(a=>a.nivel+':'+a.alvo)} ajuda="Sem marcar nada, vale para toda a fábrica."/>
      {f.ajustes.map(a=><Field key={a.id} name={a.id} label={a.nome} type="number" min={a.de} max={a.ate} value={r.ajustes[a.id]} ajuda={`Padrão: ${a.valor}.`}/>)}</Form></Operacao>
     {trial&&<Operacao titulo="Provocar falha" op="ensaio"><Form op="ensaio" title="Aplicar" send={send} extra={{id:r.id}}><Field name="caso" label="Resposta ensaiada" options={data.casos} value={r.ensaio||'ok'}/></Form></Operacao>}
     {f.regras.length>0&&<details><summary>Dados e regras do provedor</summary><Ficha f={f}/></details>}</>}
   </Item>}}</Colecao>
  {data.ponte&&<Ponte p={data.ponte} send={send}/>}
  {data.pessoais.length>0&&<details><summary>Produtos com login pessoal</summary>{data.pessoais.map(p=><p key={p.nome}><strong>{p.nome}:</strong> {p.texto}</p>)}</details>}
 </section>
}
