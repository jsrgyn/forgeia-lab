// Cada peça em todos os estados, nos dois temas e em coluna estreita. Referência para montar tela nova.
import React,{useId,useState} from 'react'
import {AreaTexto,Botao,Caixa,Selecao} from './componentes/base.jsx'
import {Etiqueta} from './componentes/selo.jsx'
import {Aviso} from './componentes/aviso.jsx'
import {Avatar} from './componentes/avatar.jsx'
import {Cartao,CartaoTexto,CartaoTitulo} from './componentes/cartao.jsx'
import {Abas} from './componentes/abas.jsx'
import {Caminho} from './componentes/caminho.jsx'
import {Passos} from './componentes/paginacao.jsx'
import {Progresso} from './componentes/progresso.jsx'
import {EsqueletoLista} from './componentes/esqueleto.jsx'
import {EnvioArquivo} from './componentes/arquivo.jsx'
import {LinhaTempo} from './componentes/linhatempo.jsx'
import {Arvore} from './componentes/arvore.jsx'
import {MenuAcoes} from './componentes/menu.jsx'
import {Dica} from './componentes/dica.jsx'
import {Campo,Estado,Procura,Tabela} from './Pecas.jsx'
import {avisar} from './Dialogo.jsx'

const Grupo=({nome,children})=><section aria-label={nome} className="grid min-w-0 gap-3"><h4 className="m-0 text-base font-semibold">{nome}</h4>{children}</section>
const Fila=({children})=><div className="flex min-w-0 flex-wrap items-center gap-2">{children}</div>
const NOS=[{id:'f',nome:'Fábrica Aurora',filhos:[{id:'e',nome:'Escritório Central',filhos:[{id:'s',nome:'Setor de Qualidade',sobre:'Responsável: Iara Souza'}]},{id:'n',nome:'Escritório Norte'}]}]
function Amostra({titulo,tema,estreita}){
  const raiz=useId(),[aba,troca]=useState('a'),[pag,mudar]=useState(2),[quem,escolhe]=useState(''),[arq,pega]=useState('')
  return <section aria-label={titulo} data-amostra={titulo} className={tema+' grid min-w-0 content-start gap-6 rounded-xl border border-solid border-border bg-background p-4 text-title '+(estreita?'w-60 max-w-full':'')}><h3 className="m-0">{titulo}</h3>
    <Grupo nome="Botões"><Fila><Botao type="button" className="principal">Principal</Botao><Botao type="button">Comum</Botao><Botao type="button" className="perigo">Apagar rascunho</Botao><Botao type="button" tipo="discreto">Discreto</Botao><Botao type="button" className="ligacao">Ligação</Botao><Botao type="button" disabled>Parado</Botao><Botao type="button" aria-pressed>Ligado</Botao><Botao type="button" tamanho="curto">Curto</Botao></Fila></Grupo>
    <Grupo nome="Campos"><Campo rotulo="Texto" ajuda="A ajuda fica embaixo.">{l=><Caixa {...l} placeholder="Escreva aqui"/>}</Campo><Campo rotulo="Com erro" erro="Preencha este campo" obrigatorio>{l=><Caixa {...l}/>}</Campo><Campo rotulo="Só leitura">{l=><Caixa {...l} readOnly value="Não muda aqui"/>}</Campo><Campo rotulo="Parado">{l=><Caixa {...l} disabled value="Sem uso" readOnly/>}</Campo>
      <Campo rotulo="Escolha">{l=><Selecao {...l}><option>Uma opção</option><option>Uma opção com o nome bem mais comprido que a caixa</option></Selecao>}</Campo><Campo rotulo="Data">{l=><Caixa {...l} type="date"/>}</Campo><Campo rotulo="Texto longo">{l=><AreaTexto {...l} rows={3}/>}</Campo>
      <Campo rotulo="Escolha com busca">{l=><Procura liga={l} opcoes={['Iara Souza','Olavo Pires','Mina Sá']} valor={quem} mudar={escolhe}/>}</Campo><Campo rotulo="Envio de arquivo">{l=><EnvioArquivo {...l} nome={arq} escolher={f=>pega(f?.name||'')}/>}</Campo></Grupo>
    <Grupo nome="Marcação"><div className="marcas">{[['checkbox','Marcada',{defaultChecked:true}],['checkbox','Livre',{}],['checkbox','Parada',{disabled:true,defaultChecked:true}],['radio','Uma de cada vez',{name:raiz,defaultChecked:true}],['radio','A outra',{name:raiz}]].map(([type,n,p])=><label key={n}><Caixa type={type} {...p}/> {n}</label>)}</div></Grupo>
    <Grupo nome="Selos"><Fila>{['Ativo','Em andamento','Em revisão','Bloqueada','Suspenso'].map(s=><Etiqueta key={s} situacao={s}>{s}</Etiqueta>)}<Etiqueta>Sem situação</Etiqueta></Fila></Grupo>
    <Grupo nome="Avisos"><Aviso titulo="Informação">O texto explica o que acontece.</Aviso><Aviso tom="certo">Terminou sem erro.</Aviso><Aviso tom="aviso">O prazo termina hoje.</Aviso><Aviso tom="erro" titulo="Não foi enviado">Confira o destino e tente de novo.</Aviso></Grupo>
    <Grupo nome="Cartão"><Cartao><div className="flex items-start gap-3"><Avatar nome="Iara Souza" cor="Azul"/><div className="min-w-0"><CartaoTitulo como="h5">Título do cartão</CartaoTitulo><CartaoTexto>Um cartão reúne o essencial de um registro.</CartaoTexto></div></div></Cartao></Grupo>
    <Grupo nome="Caminho e abas"><Caminho itens={[{nome:'Início',para:'/'},{nome:'Sistema'},{nome:'Peças'}]}/><Abas rotulo={'Abas de '+titulo} prefixo={raiz+'aba'} painel={raiz+'p'} atual={aba} trocar={troca} itens={[{chave:'a',nome:'Dados'},{chave:'b',nome:'Vínculos'},{chave:'c',nome:'Testes'}]}/><div role="tabpanel" id={raiz+'p'} aria-labelledby={raiz+'aba'+aba}>Conteúdo da aba.</div></Grupo>
    <Grupo nome="Tabela e páginas"><Tabela titulo={'Tabela de '+titulo} colunas={['Nome','Peso']} linhas={[['Amostra 1',12],['Amostra 2',30]]}/><Passos pagina={pag} paginas={5} mudar={mudar}/></Grupo>
    <Grupo nome="Progresso e espera"><Progresso rotulo="Gasto do mês" valor={70} max={100} texto="R$ 70 de R$ 100" tom="aviso"/><EsqueletoLista linhas={1}/><Estado titulo="Nenhuma amostra" texto="Crie a primeira."/></Grupo>
    <Grupo nome="Menu e dica"><Fila><MenuAcoes rotulo={'Mais ações de '+titulo} itens={[{nome:'Duplicar',fazer:()=>avisar('Duplicar')},{nome:'Exportar',motivo:'Falta permissão.'},{nome:'Apagar',perigo:true,fazer:()=>avisar('Apagar')}]}/><Dica texto="A dica repete o que o botão faz, em mais palavras."><Botao type="button" tipo="discreto">Com dica</Botao></Dica></Fila></Grupo>
    <Grupo nome="Linha do tempo"><LinhaTempo rotulo={'Linha do tempo de '+titulo} itens={[{id:1,titulo:'Aprovado',quando:'hoje, 10:20 · por Iara'},{id:2,titulo:'Criado',texto:'Primeira versão.',quando:'ontem, 16:05 · por Olavo'}]}/></Grupo>
    <Grupo nome="Árvore"><Arvore rotulo={'Árvore de '+titulo} nos={NOS}/></Grupo></section>
}
export default ()=><><h2>Peças</h2><div className="grid gap-4 xl:grid-cols-2"><Amostra titulo="Claro" tema="tema-claro"/><Amostra titulo="Escuro" tema="tema-escuro"/></div><h2>Peças em coluna estreita</h2><div className="flex flex-wrap items-start gap-4"><Amostra titulo="Claro estreita" tema="tema-claro" estreita/><Amostra titulo="Escuro estreita" tema="tema-escuro" estreita/></div></>
