// O que o perfil da pessoa permite no módulo aberto. Vem da mesma resposta que a API confere.
import {createContext} from 'react'
export const Permission=createContext({gravar:true,acoes:[],leituras:[]})
export const allowed=(can,op)=>!can||can.gravar||can.leituras?.includes(op)||(/^(export|download)/.test(op)&&can.acoes?.includes('Exportar'))
