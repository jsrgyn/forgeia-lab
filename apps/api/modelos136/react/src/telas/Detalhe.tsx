import type {Muda} from '../tipos'

export function Detalhe({muda}: {muda: Muda | undefined}) {
  return (
    <section aria-labelledby="titulo-detalhe">
      <h2 id="titulo-detalhe">{muda ? muda.nome : 'Muda não encontrada'}</h2>
      {muda ? (
        <dl>
          <dt>Quantidade</dt>
          <dd>{muda.quantidade}</dd>
          <dt>Situação</dt>
          <dd>{muda.situacao}</dd>
        </dl>
      ) : (
        <p>Ela pode ter sido retirada da lista.</p>
      )}
      <a className="botao" href="#/">
        Voltar para a lista
      </a>
    </section>
  )
}
