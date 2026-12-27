import {useCallback, useEffect, useState} from 'react'
import {useRota} from './rota'
import {Detalhe} from './telas/Detalhe'
import {Formulario} from './telas/Formulario'
import {Lista} from './telas/Lista'
import type {Muda, NovaMuda, Servico} from './tipos'

// Um estado só diz em que ponto a tela está. Assim “carregando” e “erro” nunca aparecem juntos.
type Estado = {fase: 'carregando'} | {fase: 'erro'} | {fase: 'pronto'; mudas: Muda[]}

export function App({servico}: {servico: Servico}) {
  const rota = useRota()
  const [estado, setEstado] = useState<Estado>({fase: 'carregando'})
  const [tentativa, setTentativa] = useState(0)

  useEffect(() => {
    let vale = true
    servico.listar().then(
      (mudas) => vale && setEstado({fase: 'pronto', mudas}),
      () => vale && setEstado({fase: 'erro'}),
    )
    // Resposta que chega depois de sair da tela não muda mais nada.
    return () => {
      vale = false
    }
  }, [servico, tentativa])

  const salvar = useCallback(
    async (nova: NovaMuda) => {
      const muda = await servico.salvar(nova)
      setEstado((e) => (e.fase === 'pronto' ? {...e, mudas: [...e.mudas, muda]} : e))
      location.hash = `#/muda/${muda.id}`
    },
    [servico],
  )

  return (
    <main>
      <h1>Viveiro de mudas</h1>
      {estado.fase === 'carregando' && <p role="status">Carregando as mudas…</p>}
      {estado.fase === 'erro' && (
        <div role="alert" className="aviso">
          <p>Não deu para carregar as mudas. Confira a conexão.</p>
          <button
            type="button"
            onClick={() => {
              setEstado({fase: 'carregando'})
              setTentativa((n) => n + 1)
            }}
          >
            Tentar de novo
          </button>
        </div>
      )}
      {estado.fase === 'pronto' && rota === 'nova' && <Formulario salvar={salvar} />}
      {estado.fase === 'pronto' && rota.startsWith('muda/') && (
        <Detalhe muda={estado.mudas.find((m) => m.id === rota.slice(5))} />
      )}
      {estado.fase === 'pronto' && rota !== 'nova' && !rota.startsWith('muda/') && <Lista mudas={estado.mudas} />}
    </main>
  )
}
