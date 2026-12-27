// Chamada a um módulo da API. Áreas com arquivos ou textos longos têm rota e limite próprios; as demais seguem limitadas a 8 KB.
import {post} from './api.js'
import {EVO} from './carga.js'

const PROPRIAS={'Conhecimento · RAG':'rag/','Documentos locais':'documents/','Biblioteca editorial':'editor/','Runtimes e formatos':'runtimes/'}
const LARGAS=['Biblioteca SQL','Personalidades e especializações','Biblioteca de arquivos','Skills',...EVO]
export const rotaApi=area=>PROPRIAS[area]||(LARGAS.includes(area)?'evo/':'admin/')
export const chama=(session,area,op='list',args={},expected=0)=>post(rotaApi(area)+session.project,{area,op,args,expected},session.csrf)
