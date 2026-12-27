import {App} from './App'
import {servicoEmMemoria} from './servico'

const servico = servicoEmMemoria()

export function Raiz() {
  return <App servico={servico} />
}
