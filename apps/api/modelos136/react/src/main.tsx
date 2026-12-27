import {StrictMode} from 'react'
import {createRoot} from 'react-dom/client'
import {App} from './App'
import {servicoEmMemoria} from './servico'
import './estilo.css'

const raiz = document.getElementById('raiz')
if (!raiz) throw new Error('Falta o elemento #raiz')
createRoot(raiz).render(
  <StrictMode>
    <App servico={servicoEmMemoria()} />
  </StrictMode>,
)
