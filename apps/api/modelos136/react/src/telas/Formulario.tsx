import {useId, useState, type FormEvent} from 'react'
import type {NovaMuda} from '../tipos'

type Erros = {nome?: string; quantidade?: string; envio?: string}

export function Formulario({salvar}: {salvar: (nova: NovaMuda) => Promise<void>}) {
  const id = useId()
  const [nome, setNome] = useState('')
  const [quantidade, setQuantidade] = useState('')
  const [erros, setErros] = useState<Erros>({})
  const [enviando, setEnviando] = useState(false)

  async function envia(e: FormEvent) {
    e.preventDefault()
    const numero = Number(quantidade)
    const achados: Erros = {}
    if (nome.trim().length < 2) achados.nome = 'Escreva o nome com 2 letras ou mais.'
    if (!/^\d+$/.test(quantidade.trim()) || numero < 1) achados.quantidade = 'Use um número inteiro a partir de 1.'
    setErros(achados)
    if (achados.nome || achados.quantidade || enviando) return
    setEnviando(true)
    try {
      await salvar({nome: nome.trim(), quantidade: numero, situacao: 'Disponível'})
    } catch {
      setErros({envio: 'Não deu para salvar. O que você escreveu continua aqui.'})
      setEnviando(false)
    }
  }

  return (
    <section aria-labelledby={`${id}-titulo`}>
      <h2 id={`${id}-titulo`}>Cadastrar muda</h2>
      <form onSubmit={envia} noValidate>
        <label htmlFor={`${id}-nome`}>Nome</label>
        <input
          id={`${id}-nome`}
          value={nome}
          onChange={(e) => setNome(e.target.value)}
          aria-invalid={!!erros.nome}
          aria-describedby={erros.nome ? `${id}-erro-nome` : undefined}
        />
        {erros.nome && (
          <p id={`${id}-erro-nome`} role="alert" className="erro">
            {erros.nome}
          </p>
        )}
        <label htmlFor={`${id}-quantidade`}>Quantidade</label>
        <input
          id={`${id}-quantidade`}
          inputMode="numeric"
          value={quantidade}
          onChange={(e) => setQuantidade(e.target.value)}
          aria-invalid={!!erros.quantidade}
          aria-describedby={erros.quantidade ? `${id}-erro-quantidade` : undefined}
        />
        {erros.quantidade && (
          <p id={`${id}-erro-quantidade`} role="alert" className="erro">
            {erros.quantidade}
          </p>
        )}
        {erros.envio && (
          <p role="alert" className="erro">
            {erros.envio}
          </p>
        )}
        <button disabled={enviando}>{enviando ? 'Salvando…' : 'Salvar muda'}</button>
        <a className="botao claro" href="#/">
          Cancelar
        </a>
      </form>
    </section>
  )
}
